from __future__ import annotations

import pytest

from app.models import WordExplorerResult
from app.services.speech_preparation import PronunciationValidationError, prepare_word_speech


def _word_result(
    *,
    selected_word: str,
    normalized_word: str,
    speech_kind: str,
    phonemes: str,
    confidence: float = 0.98,
) -> WordExplorerResult:
    return WordExplorerResult(
        selected_word=selected_word,
        normalized_word=normalized_word,
        language="English",
        part_of_speech="noun",
        pronunciation_hint=None,
        speech_kind=speech_kind,
        pronunciation={
            "phoneme_set": "kokoro-v1.0",
            "language_code": "a",
            "phonemes": phonemes,
            "confidence": confidence,
        },
        kid_explanation="A child-friendly meaning.",
        example_sentence=f"The word {normalized_word} appears in this sentence.",
        page_context=None,
        spoken_script=f"{selected_word}. A child-friendly meaning.",
        confidence=0.95,
        diagnostics={
            "mode": "gemma_vision",
            "pointing_evidence": "The word crosses the center.",
            "layout_region": "center",
            "warnings": [],
        },
    )


@pytest.mark.parametrize(
    ("selected_word", "normalized_word", "speech_kind", "phonemes"),
    [
        ("GELT", "gelt", "uncommon_word", "ɡˈɛlt"),
        ("SHAMMASH", "shammash", "uncommon_word", "ʃəmˈɑʃ"),
        ("Brrmmm", "brrmmm", "onomatopoeia", "bɹˈʌm"),
        ("Wheeeee", "wheeeee", "onomatopoeia", "wˈii"),
    ],
)
def test_prepare_word_speech_keeps_display_text_and_uses_model_phonemes(
    selected_word: str,
    normalized_word: str,
    speech_kind: str,
    phonemes: str,
) -> None:
    result = _word_result(
        selected_word=selected_word,
        normalized_word=normalized_word,
        speech_kind=speech_kind,
        phonemes=phonemes,
    )

    segments = prepare_word_speech(result, minimum_confidence=0.8)

    assert segments[0].display_text == selected_word
    assert segments[0].text is None
    assert segments[0].phonemes == phonemes
    assert segments[0].language_code == "a"
    assert segments[1].text == "A child-friendly meaning."


def test_prepare_word_speech_rejects_low_confidence_without_substitution() -> None:
    result = _word_result(
        selected_word="SHAMMASH",
        normalized_word="shammash",
        speech_kind="uncommon_word",
        phonemes="ʃəmˈɑʃ",
        confidence=0.4,
    )

    with pytest.raises(PronunciationValidationError, match="PRONUNCIATION_UNCERTAIN"):
        prepare_word_speech(result, minimum_confidence=0.8)


def test_prepare_word_speech_rejects_model_markup() -> None:
    result = _word_result(
        selected_word="SHAMMASH",
        normalized_word="shammash",
        speech_kind="uncommon_word",
        phonemes="[SHAMMASH](/ʃəmˈɑʃ/)",
    )

    with pytest.raises(PronunciationValidationError, match="UNSUPPORTED_PHONEME"):
        prepare_word_speech(result, minimum_confidence=0.8)


def test_prepare_word_speech_rejects_unexpected_letter_name_sequence() -> None:
    result = _word_result(
        selected_word="SHAMMASH",
        normalized_word="shammash",
        speech_kind="uncommon_word",
        phonemes="ˌɛsˌAʧˌAˌɛmˌɛmˌAˌɛsˈAʧ",
    )

    with pytest.raises(PronunciationValidationError, match="UNEXPECTED_LETTER_SPELLING"):
        prepare_word_speech(result, minimum_confidence=0.8)


def test_prepare_french_word_speech_routes_each_spoken_part_by_language() -> None:
    result = WordExplorerResult(
        selected_word="chat",
        normalized_word="chat",
        language="French",
        part_of_speech="noun",
        pronunciation_hint="sha",
        speech_kind="ordinary_word",
        pronunciation={
            "phoneme_set": "kokoro-v1.0",
            "language_code": "f",
            "phonemes": "ʃa",
            "confidence": 0.98,
        },
        kid_explanation="A cat, a small animal often kept as a pet.",
        french_equivalent="Un petit félin domestique.",
        example_sentence="Le chat dort sur le canapé.",
        english_translation="The cat is sleeping on the couch.",
        grammatical_gender="masculine",
        usage_note="Use le chat for the general noun.",
        page_context=None,
        spoken_script="placeholder",
        confidence=0.95,
        diagnostics={
            "mode": "gemma_vision",
            "pointing_evidence": "The word crosses the center.",
            "layout_region": "center",
            "warnings": [],
        },
    )

    segments = prepare_word_speech(result, minimum_confidence=0.8)

    assert [(segment.segment_id, segment.language_code) for segment in segments] == [
        ("word", "f"),
        ("meaning", "a"),
        ("french-equivalent", "f"),
        ("example", "f"),
    ]
    assert all(segment.display_text != result.english_translation for segment in segments)


def test_prepare_word_speech_allows_intentional_acronym_letter_names() -> None:
    result = _word_result(
        selected_word="ABC",
        normalized_word="ABC",
        speech_kind="acronym",
        phonemes="ˈA bˈi sˈi",
    )

    segments = prepare_word_speech(result, minimum_confidence=0.8)

    assert segments[0].phonemes == "ˈA bˈi sˈi"
