"""
Translation schemas, including the exact contract used for model responses.
"""

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

from app.models.translation import MediaTypeEnum
from app.schemas.common import PaginationMeta


class TranslationItem(BaseModel):
    source_language: str
    original: str
    translated: str


class AIErrorDetail(BaseModel):
    code: str
    message: str


class TranslationResult(BaseModel):
    """
    Shape returned by the vision service and stored verbatim as
    `response_json` on the Translation model.
    """

    success: bool
    detected_languages: list[str] = Field(default_factory=list)
    target_language: str
    translations: list[TranslationItem] = Field(default_factory=list)
    error: AIErrorDetail | None = None


class TranslationHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    media_type: MediaTypeEnum
    detected_languages: list[str]
    target_language: str
    response_json: dict
    created_at: datetime


class PaginatedTranslationHistory(BaseModel):
    items: list[TranslationHistoryItem]
    pagination: PaginationMeta
