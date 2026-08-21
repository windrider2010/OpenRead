from __future__ import annotations

from types import SimpleNamespace

from app.services import tts_service
from app.services.tts_service import SynthesizedAudio


def test_kokoro_pipeline_uses_explicit_repo_and_zh_warmup(monkeypatch) -> None:
    tts_service._PIPELINES.clear()
    created: list[dict[str, object]] = []
    calls: list[tuple[str, str]] = []

    class FakePipeline:
        def __init__(self, *, lang_code: str, repo_id: str, device: str) -> None:
            created.append(
                {
                    "lang_code": lang_code,
                    "repo_id": repo_id,
                    "device": device,
                }
            )
            self.lang_code = lang_code

        def __call__(self, text: str, *, voice: str, speed: float):
            calls.append((self.lang_code, text))
            return [SimpleNamespace(audio=[0.0, 0.0])]

    monkeypatch.setitem(__import__("sys").modules, "kokoro", SimpleNamespace(KPipeline=FakePipeline))

    service = tts_service.KokoroTtsService(
        default_en_voice="af_heart",
        default_zh_voice="zf_xiaobei",
        device="cpu",
    )

    service.preload()

    assert created == [
        {"lang_code": "a", "repo_id": "hexgrad/Kokoro-82M", "device": "cpu"},
        {"lang_code": "z", "repo_id": "hexgrad/Kokoro-82M", "device": "cpu"},
    ]
    assert calls == [("a", "Hello."), ("z", "\u4f60\u597d\u3002")]


def test_synthesize_text_in_paragraphs_reports_progress_and_merges_audio() -> None:
    calls: list[str] = []
    progress_updates: list[tuple[int, int]] = []
    chunk_audio = tts_service._wave_bytes_from_chunks([[0.0, 0.0]], 24000)

    class FakeService:
        def synthesize_text(self, text: str, lang_hint: str | None = None) -> SynthesizedAudio:
            calls.append(text)
            return SynthesizedAudio(audio_bytes=chunk_audio, mime_type="audio/wav", sample_rate=24000)

    audio = tts_service.synthesize_text_in_paragraphs(
        FakeService(),
        "First paragraph.\n\nSecond paragraph.",
        progress_callback=lambda completed, total: progress_updates.append((completed, total)),
    )

    assert calls == ["First paragraph.", "Second paragraph."]
    assert progress_updates == [(0, 2), (1, 2), (2, 2)]
    assert len(audio.audio_bytes) > len(chunk_audio)


def test_kokoro_synthesizes_validated_raw_phonemes(monkeypatch) -> None:
    tts_service._PIPELINES.clear()
    calls: list[tuple[str, str, float]] = []
    phonemes = "ʃəmˈɑʃ"

    class FakePipeline:
        def __init__(self, *, lang_code: str, repo_id: str, device: str) -> None:
            self.model = SimpleNamespace(vocab={character: index for index, character in enumerate(phonemes)})

        def generate_from_tokens(self, value: str, *, voice: str, speed: float):
            calls.append((value, voice, speed))
            return [SimpleNamespace(audio=[0.0, 0.0])]

    monkeypatch.setitem(__import__("sys").modules, "kokoro", SimpleNamespace(KPipeline=FakePipeline))
    service = tts_service.KokoroTtsService(
        default_en_voice="af_heart",
        default_zh_voice="zf_xiaobei",
        device="cpu",
    )

    audio = service.synthesize_phonemes(phonemes, "a")

    assert calls == [(phonemes, "af_heart", 1.0)]
    assert audio.audio_bytes.startswith(b"RIFF")


def test_kokoro_routes_french_text_and_phonemes_to_french_voice(monkeypatch) -> None:
    tts_service._PIPELINES.clear()
    text_calls: list[tuple[str, str, str]] = []
    phoneme_calls: list[tuple[str, str, str]] = []
    phonemes = "\u0283a"

    class FakePipeline:
        def __init__(self, *, lang_code: str, repo_id: str, device: str) -> None:
            self.lang_code = lang_code
            self.model = SimpleNamespace(vocab={character: index for index, character in enumerate(phonemes)})

        def __call__(self, text: str, *, voice: str, speed: float):
            text_calls.append((self.lang_code, voice, text))
            return [SimpleNamespace(audio=[0.0, 0.0])]

        def generate_from_tokens(self, value: str, *, voice: str, speed: float):
            phoneme_calls.append((self.lang_code, voice, value))
            return [SimpleNamespace(audio=[0.0, 0.0])]

    monkeypatch.setitem(__import__("sys").modules, "kokoro", SimpleNamespace(KPipeline=FakePipeline))
    service = tts_service.KokoroTtsService(
        default_en_voice="af_heart",
        default_fr_voice="ff_siwis",
        default_zh_voice="zf_xiaobei",
        device="cpu",
    )

    service.synthesize_text("Le chat dort.", "fr")
    service.synthesize_phonemes(phonemes, "f")

    assert text_calls == [("f", "ff_siwis", "Le chat dort.")]
    assert phoneme_calls == [("f", "ff_siwis", phonemes)]


def test_kokoro_rejects_phonemes_missing_from_model_vocabulary(monkeypatch) -> None:
    tts_service._PIPELINES.clear()

    class FakePipeline:
        def __init__(self, *, lang_code: str, repo_id: str, device: str) -> None:
            self.model = SimpleNamespace(vocab={"b": 1})

    monkeypatch.setitem(__import__("sys").modules, "kokoro", SimpleNamespace(KPipeline=FakePipeline))
    service = tts_service.KokoroTtsService(
        default_en_voice="af_heart",
        default_zh_voice="zf_xiaobei",
        device="cpu",
    )

    try:
        service.synthesize_phonemes("bɹ", "a")
    except RuntimeError as exc:
        assert str(exc).startswith("UNSUPPORTED_PHONEME:")
    else:
        raise AssertionError("Unsupported phonemes must fail before Kokoro synthesis.")
