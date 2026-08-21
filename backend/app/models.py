from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

CompilerMode = Literal["gemma_vision", "ocr_assisted"]
CompilerProvider = Literal["google_genai", "cerebras"]
ReadJobStage = Literal["queued", "story_compile", "ocr", "tts", "completed", "failed"]
WordJobStage = Literal["queued", "word_detect", "tts", "completed", "failed"]
TtsSegmentKind = Literal["story", "text", "illustration", "word", "meaning", "example"]
WordSpeechKind = Literal[
    "ordinary_word",
    "uncommon_word",
    "proper_name",
    "onomatopoeia",
    "acronym",
    "letter_sequence",
    "nonverbal_expression",
]
KokoroPhonemeSet = Literal["kokoro-v1.0"]
KokoroLanguageCode = Literal["a", "f", "z"]


class OcrBlock(BaseModel):
    text: str
    confidence: float | None = None
    box: list[list[float]] = Field(default_factory=list)


class OcrResponse(BaseModel):
    request_id: str
    text: str
    blocks: list[OcrBlock]
    detected_scripts: list[str]


class ReadResponse(BaseModel):
    request_id: str
    text: str
    audio_url: str
    mime_type: str = "audio/wav"
    expires_at: str
    story: "StoryCompilation | None" = None


class ReadJobAcceptedResponse(BaseModel):
    request_id: str
    status: Literal["queued", "processing", "completed", "failed"]


class ReadAudioSegment(BaseModel):
    segment_index: int = Field(ge=0)
    segment_id: str
    text: str
    audio_url: str
    mime_type: str = "audio/wav"
    expires_at: str


class ReadJobStatusResponse(BaseModel):
    request_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    stage: ReadJobStage
    text: str | None = None
    audio_url: str | None = None
    mime_type: str | None = None
    expires_at: str | None = None
    paragraphs_total: int = 0
    paragraphs_completed: int = 0
    audio_segments: list[ReadAudioSegment] = Field(default_factory=list)
    error: str | None = None
    story: "StoryCompilation | None" = None
    timings: dict[str, float] = Field(default_factory=dict)


class WordJobAcceptedResponse(BaseModel):
    request_id: str
    status: Literal["queued", "processing", "completed", "failed"]


class WordExplorerDiagnostics(BaseModel):
    mode: Literal["gemma_vision"] = "gemma_vision"
    pointing_evidence: str
    layout_region: str | None = None
    warnings: list[str] = Field(default_factory=list)


class TtsSegment(BaseModel):
    segment_id: str
    text: str
    kind: TtsSegmentKind = "story"
    after_beat_id: str | None = None


class WordPronunciation(BaseModel):
    phoneme_set: KokoroPhonemeSet = "kokoro-v1.0"
    language_code: KokoroLanguageCode
    phonemes: str
    confidence: float = Field(ge=0, le=1)


class WordExplorerResult(BaseModel):
    selected_word: str
    normalized_word: str | None = None
    language: str | None = None
    part_of_speech: str | None = None
    pronunciation_hint: str | None = None
    speech_kind: WordSpeechKind
    pronunciation: WordPronunciation
    kid_explanation: str
    french_equivalent: str | None = None
    example_sentence: str | None = None
    english_translation: str | None = None
    grammatical_gender: str | None = None
    usage_note: str | None = None
    page_context: str | None = None
    spoken_script: str
    tts_segments: list[TtsSegment] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)
    diagnostics: WordExplorerDiagnostics


class WordJobStatusResponse(BaseModel):
    request_id: str
    status: Literal["queued", "processing", "completed", "failed"]
    stage: WordJobStage
    word: WordExplorerResult | None = None
    text: str | None = None
    audio_url: str | None = None
    mime_type: str | None = None
    expires_at: str | None = None
    paragraphs_total: int = 0
    paragraphs_completed: int = 0
    error: str | None = None
    timings: dict[str, float] = Field(default_factory=dict)


class StoryBeat(BaseModel):
    beat_id: str
    kind: Literal["text", "illustration"]
    narration: str
    source_text: str | None = None
    layout_region: str | None = None
    confidence: float = Field(ge=0, le=1)


class CaregiverCue(BaseModel):
    cue_id: str
    after_beat_id: str
    cue: str
    purpose: Literal["prediction", "emotion", "vocabulary", "engagement"]


class StoryDiagnostics(BaseModel):
    mode: CompilerMode
    layout_notes: str
    ocr_used: bool
    warnings: list[str] = Field(default_factory=list)


class StoryCompilation(BaseModel):
    title: str | None = None
    spoken_script: str
    tts_segments: list[TtsSegment] = Field(default_factory=list)
    beats: list[StoryBeat] = Field(default_factory=list)
    caregiver_cues: list[CaregiverCue] = Field(default_factory=list)
    diagnostics: StoryDiagnostics


class HealthResponse(BaseModel):
    status: Literal["ok"]
