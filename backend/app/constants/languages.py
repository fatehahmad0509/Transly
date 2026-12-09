"""
Allowed translation target languages.

Must stay in sync with TARGET_LANGUAGES in the frontend
(frontend/src/lib/types.ts). The value is interpolated into the Gemini
prompt, so it is validated against this fixed list instead of accepting
arbitrary client-supplied text (prompt injection / cost abuse).
"""

SUPPORTED_TARGET_LANGUAGES: tuple[str, ...] = (
    "Turkish",
    "English",
    "Azerbaijani",
    "German",
    "French",
    "Spanish",
    "Arabic",
    "Russian",
    "Japanese",
    "Chinese",
    "Italian",
    "Portuguese",
    "Dutch",
    "Korean",
    "Hindi",
    "Bengali",
    "Urdu",
    "Persian",
    "Ukrainian",
    "Polish",
    "Romanian",
    "Greek",
    "Hebrew",
    "Swedish",
    "Danish",
    "Finnish",
    "Norwegian",
    "Czech",
    "Indonesian",
    "Thai",
    "Kazakh",
    "Uzbek",
    "Turkmen",
    "Kyrgyz",
    "Vietnamese",
    "Malay",
    "Filipino",
    "Swahili",
    "Catalan",
    "Basque",
    "Galician",
    "Serbian",
    "Croatian",
    "Bosnian",
    "Slovak",
    "Slovenian",
    "Lithuanian",
    "Latvian",
    "Estonian",
    "Bulgarian",
    "Macedonian",
    "Albanian",
    "Armenian",
    "Georgian",
    "Nepali",
    "Sinhala",
    "Tamil",
    "Telugu",
    "Malayalam",
    "Kannada",
    "Mongolian",
    "Belarusian",
    "Irish",
    "Afrikaans",
    "Tatar",
)

_CANONICAL: dict[str, str] = {lang.lower(): lang for lang in SUPPORTED_TARGET_LANGUAGES}


def normalize_target_language(value: str) -> str | None:
    """Return the canonical spelling of a supported language, or None."""
    return _CANONICAL.get(value.strip().lower())
