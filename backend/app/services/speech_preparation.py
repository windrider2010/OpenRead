from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from app.models import KokoroLanguageCode, WordExplorerResult

_MAX_WORD_PHONEME_CHARS = 128
_MARKUP_CHARACTERS = frozenset("[]()/\\")
_PUNCTUATION_CHARACTERS = frozenset(".,!?;:\"'“”‘’—…，。！？；：")
_LETTER_SPELLING_STRESS_THRESHOLD = 3


class PronunciationValidationError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        super().__init__(f"{code}: {message}")


@dataclass(frozen=True, slots=True)
class PreparedSpeechSegment:
    segment_id: str
    display_text: str
    text: str | None = None
    phonemes: str | None = None
    language_code: KokoroLanguageCode | None = None


def prepare_word_speech(
    result: WordExplorerResult,
    *,
    minimum_confidence: float,
) -> list[PreparedSpeechSegment]:
    pronunciation = result.pronunciation
    if pronunciation.confidence < minimum_confidence:
        raise PronunciationValidationError(
            "PRONUNCIATION_UNCERTAIN",
            (
                f"Model pronunciation confidence {pronunciation.confidence:.3f} is below "
                f"the required {minimum_confidence:.3f}."
            ),
        )

    phonemes = _validate_model_phonemes(
        pronunciation.phonemes,
        speech_kind=result.speech_kind,
    )
    is_french = pronunciation.language_code == "f"
    segments = [
        PreparedSpeechSegment(
            segment_id="word",
            display_text=result.selected_word,
            phonemes=phonemes,
            language_code=pronunciation.language_code,
        ),
        PreparedSpeechSegment(
            segment_id="meaning",
            display_text=result.kid_explanation,
            text=result.kid_explanation,
            language_code="a" if is_french else None,
        ),
    ]
    french_equivalent = (result.french_equivalent or "").strip()
    if french_equivalent:
        segments.append(
            PreparedSpeechSegment(
                segment_id="french-equivalent",
                display_text=french_equivalent,
                text=french_equivalent,
                language_code="f",
            )
        )
    example_sentence = (result.example_sentence or "").strip()
    if example_sentence:
        segments.append(
            PreparedSpeechSegment(
                segment_id="example",
                display_text=example_sentence,
                text=example_sentence,
                language_code="f" if is_french else None,
            )
        )
    return segments


def pronunciation_diagnostics(
    result: WordExplorerResult,
    *,
    validation_status: Literal["valid", "failed"],
    validation_error: str | None = None,
) -> dict[str, object]:
    pronunciation = result.pronunciation
    return {
        "selected_word": result.selected_word,
        "normalized_word": result.normalized_word,
        "speech_kind": result.speech_kind,
        "phoneme_set": pronunciation.phoneme_set,
        "language_code": pronunciation.language_code,
        "model_phonemes": pronunciation.phonemes,
        "pronunciation_confidence": pronunciation.confidence,
        "validation_status": validation_status,
        "validation_error": validation_error,
    }


def _validate_model_phonemes(phonemes: str, *, speech_kind: str) -> str:
    cleaned = phonemes.strip()
    if not cleaned:
        raise PronunciationValidationError("PRONUNCIATION_MISSING", "Gemma returned no phonemes.")
    if len(cleaned) > _MAX_WORD_PHONEME_CHARS:
        raise PronunciationValidationError(
            "PRONUNCIATION_TOO_LONG",
            f"Word pronunciation exceeds {_MAX_WORD_PHONEME_CHARS} characters.",
        )
    if any(character in _MARKUP_CHARACTERS for character in cleaned):
        raise PronunciationValidationError(
            "UNSUPPORTED_PHONEME",
            "Pronunciation contains markup characters.",
        )
    if any(character in _PUNCTUATION_CHARACTERS for character in cleaned):
        raise PronunciationValidationError(
            "UNSUPPORTED_PHONEME",
            "Pronunciation contains punctuation.",
        )
    if any(character.isspace() and character != " " for character in cleaned):
        raise PronunciationValidationError(
            "UNSUPPORTED_PHONEME",
            "Pronunciation contains control whitespace.",
        )
    if any(ord(character) < 32 for character in cleaned):
        raise PronunciationValidationError(
            "UNSUPPORTED_PHONEME",
            "Pronunciation contains control characters.",
        )
    if speech_kind not in {"acronym", "letter_sequence"}:
        stress_count = cleaned.count("ˈ") + cleaned.count("ˌ")
        if stress_count >= _LETTER_SPELLING_STRESS_THRESHOLD:
            raise PronunciationValidationError(
                "UNEXPECTED_LETTER_SPELLING",
                "Non-letter word pronunciation resembles a sequence of spoken letter names.",
            )
    return cleaned
