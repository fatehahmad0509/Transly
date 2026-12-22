import json

import httpx
import pytest

from app.exceptions.custom_exceptions import AIServiceException
from app.constants.languages import SUPPORTED_TARGET_LANGUAGES
from app.services.groq_service import _TARGET_HINTS, GroqService, _extract_json, build_prompt

_OK = {
    "success": True,
    "detected_languages": ["English"],
    "target_language": "Turkish",
    "translations": [{"source_language": "English", "original": "Exit", "translated": "Cikis"}],
    "error": None,
}


def _service(handler):
    svc = GroqService()
    svc._client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return svc


def test_extract_json_strips_think_block_and_fences():
    raw = "<think>hmm</think>\n```json\n" + json.dumps(_OK) + "\n```"
    assert _extract_json(raw)["success"] is True


@pytest.mark.asyncio
async def test_translate_image_sends_image_and_parses_reply():
    seen = {}

    def handler(request):
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200, json={"choices": [{"message": {"content": json.dumps(_OK)}}]}
        )

    result = await _service(handler).translate_image(b"jpegbytes", "image/jpeg", "Turkish")
    assert result.translations[0].translated == "Cikis"
    parts = seen["body"]["messages"][0]["content"]
    assert parts[1]["image_url"]["url"].startswith("data:image/jpeg;base64,")


@pytest.mark.asyncio
async def test_api_error_and_bad_json_raise_service_exception():
    svc = _service(lambda r: httpx.Response(500, json={}))
    with pytest.raises(AIServiceException):
        await svc.translate_image(b"x", "image/jpeg", "Turkish")

    svc = _service(
        lambda r: httpx.Response(200, json={"choices": [{"message": {"content": "not json"}}]})
    )
    with pytest.raises(AIServiceException):
        await svc.translate_image(b"x", "image/jpeg", "Turkish")


def test_prompt_pins_close_target_language():
    # Regression: Turkish -> Azerbaijani came back as Turkish because the
    # prompt never told the model that close languages still differ.
    prompt = build_prompt("Azerbaijani")
    assert "MUST be written in Azerbaijani" in prompt
    assert "Never copy the original text" in prompt
    assert "ə" in prompt and "Target language details" in prompt


def test_prompt_without_hint_has_no_leftover_placeholders():
    prompt = build_prompt("French")
    assert "Target language details" not in prompt
    assert "{target_hint}" not in prompt and "{target_language}" not in prompt
    assert '"target_language": "French"' in prompt


def test_target_hints_only_cover_supported_languages():
    assert set(_TARGET_HINTS) <= set(SUPPORTED_TARGET_LANGUAGES)
