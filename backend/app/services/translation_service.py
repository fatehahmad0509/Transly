"""
Translation service.

Orchestrates the full translate-image flow:
1. Validate the uploaded image.
2. Enforce/consume the user's daily quota.
3. Call the Groq vision model through GroqService.
4. Persist the result and invalidate the user's cached history.

Also owns the paginated + cached history read path and history deletion.
"""

import asyncio
import io
import logging
import uuid
from datetime import date

from fastapi import UploadFile
from PIL import Image, ImageOps

from app.core.config import settings
from app.constants.languages import SUPPORTED_TARGET_LANGUAGES, normalize_target_language
from app.exceptions.custom_exceptions import UsageLimitExceededException, ValidationException
from app.models.translation import MediaTypeEnum, Translation
from app.models.user import User
from app.repositories.translation_repository import TranslationRepository
from app.schemas.common import PaginationMeta
from app.schemas.translation import (
    PaginatedTranslationHistory,
    TranslationHistoryItem,
    TranslationResult,
)
from app.services.cache_service import CacheService
from app.services.groq_service import GroqService
from app.services.usage_service import UsageService
from app.utils.image_validator import validate_image

logger = logging.getLogger("transly.translation_service")

# Bounds how many images are decoded at once (a 16MP image is ~64MB in RAM).
_image_decode_semaphore = asyncio.Semaphore(settings.MAX_CONCURRENT_IMAGE_DECODES)

# Groq limits base64 image payloads (~4MB), so images are downscaled and
# re-encoded as JPEG before being sent, regardless of the uploaded format.
_MODEL_MAX_SIDE = 1568
_MODEL_JPEG_QUALITY = 85


def _prepare_for_model(pil_image: Image.Image) -> bytes:
    # Phone photos store rotation in EXIF; re-encoding below drops it, so apply
    # it now or portrait shots reach the model sideways (poor OCR).
    image = ImageOps.exif_transpose(pil_image).convert("RGB")
    image.thumbnail((_MODEL_MAX_SIDE, _MODEL_MAX_SIDE))
    buf = io.BytesIO()
    image.save(buf, "JPEG", quality=_MODEL_JPEG_QUALITY)
    return buf.getvalue()


def _resolve_target_language(target_language: str) -> str:
    """Return the canonical language name or reject the request.

    The value ends up inside the model prompt, so only the fixed whitelist
    is accepted (blocks prompt injection and oversized values).
    """
    canonical = normalize_target_language(target_language)
    if canonical is None:
        raise ValidationException(
            "Unsupported target language",
            {"field": "target_language", "supported": list(SUPPORTED_TARGET_LANGUAGES)},
        )
    return canonical


class TranslationService:
    def __init__(
        self,
        translation_repository: TranslationRepository,
        usage_service: UsageService,
        groq_service: GroqService,
        cache_service: CacheService,
    ) -> None:
        self._translation_repository = translation_repository
        self._usage_service = usage_service
        self._groq_service = groq_service
        self._cache_service = cache_service

    async def _reserve(self, user: User) -> date:
        """Consume the user's quota (committed immediately, so no DB lock or
        connection is held during the model call) and, when configured,
        one unit of the global daily model-call budget."""
        usage = await self._usage_service.check_and_consume_quota(user.id, user.plan)
        day = usage.date

        limit = settings.GLOBAL_DAILY_AI_LIMIT
        if limit > 0:
            total = await self._cache_service.consume_global_budget(day.isoformat())
            if total > limit:
                await self._release(user, day)
                raise UsageLimitExceededException(
                    "The service has reached its daily capacity. Please try again tomorrow.",
                    {"scope": "global"},
                )
        return day

    async def _release(self, user: User, day: date) -> None:
        """Undo _reserve when no paid call was made or the call failed."""
        if settings.GLOBAL_DAILY_AI_LIMIT > 0:
            await self._cache_service.release_global_budget(day.isoformat())
        await self._usage_service.refund_quota(user.id, day)

    async def translate_image(
        self, user: User, image: UploadFile, target_language: str
    ) -> TranslationResult:
        target_language = _resolve_target_language(target_language)
        image_bytes = await image.read()
        # Pillow decoding is CPU-bound: run it off the event loop so other
        # requests are not blocked while a large image is decoded.
        async with _image_decode_semaphore:
            pil_image = await asyncio.to_thread(validate_image, image_bytes)
        model_bytes = await asyncio.to_thread(_prepare_for_model, pil_image)

        # Quota is checked and consumed before calling the model so that users
        # who are already over their limit never trigger a paid API call.
        day = await self._reserve(user)
        try:
            result = await self._groq_service.translate_image(
                model_bytes, "image/jpeg", target_language
            )
        except Exception:
            await self._release(user, day)
            raise

        # The model echoes target_language back, but that value is model
        # output (it can be steered by text inside the image). Always use the
        # validated, canonical value so it fits the String(50) column and
        # what the client sees matches what was stored.
        result = result.model_copy(update={"target_language": target_language})

        translation = Translation(
            user_id=user.id,
            media_type=MediaTypeEnum.IMAGE,
            detected_languages=result.detected_languages,
            target_language=target_language,
            response_json=result.model_dump(),
        )
        await self._translation_repository.create(translation)
        # Commit BEFORE invalidating: otherwise a concurrent history request
        # can re-populate the cache from the pre-commit state and keep
        # serving it for 24h.
        await self._translation_repository.commit()
        await self._cache_service.invalidate_history(user.id)

        return result

    async def get_history(
        self, user_id: uuid.UUID, page: int, page_size: int
    ) -> PaginatedTranslationHistory:
        # Capture the generation BEFORE reading the DB (see CacheService).
        generation = await self._cache_service.get_history_generation(user_id)
        cached = await self._cache_service.get_history(user_id, generation, page, page_size)
        if cached is not None:
            logger.info("cache HIT user=%s page=%s page_size=%s", user_id, page, page_size)
            return PaginatedTranslationHistory.model_validate(cached)

        logger.info("cache MISS user=%s page=%s page_size=%s", user_id, page, page_size)
        items, total_items = await self._translation_repository.get_paginated_by_user(
            user_id, page, page_size
        )
        total_pages = (total_items + page_size - 1) // page_size if page_size else 0

        response = PaginatedTranslationHistory(
            items=[TranslationHistoryItem.model_validate(item) for item in items],
            pagination=PaginationMeta(
                page=page,
                page_size=page_size,
                total_items=total_items,
                total_pages=total_pages,
            ),
        )

        await self._cache_service.set_history(
            user_id, generation, page, page_size, response.model_dump(mode="json")
        )
        return response

    async def delete_history(self, user_id: uuid.UUID) -> None:
        await self._translation_repository.delete_all_by_user(user_id)
        await self._translation_repository.commit()
        await self._cache_service.invalidate_history(user_id)
