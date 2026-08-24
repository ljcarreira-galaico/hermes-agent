"""Regression coverage for configured ElevenLabs voice settings."""

import sys
from types import ModuleType
from unittest.mock import MagicMock, patch


def test_elevenlabs_forwards_configured_voice_settings(tmp_path, monkeypatch):
    from tools import tts_tool

    class FakeVoiceSettings:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    fake_elevenlabs = ModuleType("elevenlabs")
    setattr(fake_elevenlabs, "VoiceSettings", FakeVoiceSettings)
    monkeypatch.setitem(sys.modules, "elevenlabs", fake_elevenlabs)

    client = MagicMock()
    client.text_to_speech.convert.return_value = iter([b"audio"])
    client_constructor = MagicMock(return_value=client)
    config = {
        "elevenlabs": {
            "stability": 0.28,
            "similarity_boost": 0.78,
            "style": 0.82,
            "use_speaker_boost": True,
            "speed": 1.07,
            "unsupported": "ignored",
        }
    }

    with (
        patch.object(tts_tool, "_resolve_provider_key", return_value="test-key"),
        patch.object(tts_tool, "_import_elevenlabs", return_value=client_constructor),
    ):
        tts_tool._generate_elevenlabs("hello", str(tmp_path / "out.mp3"), config)

    settings = client.text_to_speech.convert.call_args.kwargs["voice_settings"]
    assert settings.kwargs == {
        "stability": 0.28,
        "similarity_boost": 0.78,
        "style": 0.82,
        "use_speaker_boost": True,
        "speed": 1.07,
    }
