"""Pin that the built skills of every target teach the MTHDS standard's audio pipes, natives and model categories."""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_DIRS = ["mthds", "mthds-dev", "mthds-codex"]


def _read(target: str, relative: str) -> str:
    return (REPO_ROOT / target / "skills" / relative).read_text(encoding="utf-8")


@pytest.mark.parametrize("target", TARGET_DIRS)
class TestAudioPipes:
    def test_reference_teaches_both_pipes(self, target: str) -> None:
        body = _read(target, "shared/mthds-reference.md")
        assert "\n### PipeTranscribe — turn a recording into text\n" in body
        assert "\n### PipeSpeechGen — speak a text\n" in body
        assert 'type        = "PipeTranscribe"' in body
        assert 'type            = "PipeSpeechGen"' in body
        assert "`speakers = true` requires a `Transcript` output" in body
        assert '# output_filename = "{{ meeting_title }} - summary"' in body
        assert "`output_filename` is plain Jinja2, where the `$` and `@` shorthands are not expanded" in body
        assert "guard an optional input it reads with `{% if note %}{{ note }}{% endif %}`" in body
        assert "It does not apply to `output_filename` (PipeSpeechGen), which takes raw Jinja2 only." in body

    def test_reference_teaches_the_natives(self, target: str) -> None:
        body = _read(target, "shared/mthds-reference.md")
        for native in ("Audio", "Transcript", "TranscriptSegment"):
            assert f"\n| `{native}` | " in body

    def test_reference_teaches_the_model_categories(self, target: str) -> None:
        body = _read(target, "shared/mthds-reference.md")
        assert "`transcription` for a `PipeTranscribe` and `speech_gen` for a `PipeSpeechGen`" in body
        assert "**So do a `PipeTranscribe` and a `PipeSpeechGen`**" in body

    def test_reference_refuses_audio_in_a_template(self, target: str) -> None:
        body = _read(target, "shared/mthds-reference.md")
        assert "no model listens to audio through a template" in body

    def test_native_content_types_give_the_fields(self, target: str) -> None:
        body = _read(target, "shared/native-content-types.md")
        assert "\n### Audio — `AudioContent`\n" in body
        assert "\n### Transcript — `TranscriptContent`\n" in body
        assert '"concept": "native.Audio"' in body

    def test_design_and_edit_skills_carry_both_pipes(self, target: str) -> None:
        design = _read(target, "mthds-design/SKILL.md")
        edit = _read(target, "mthds-edit/SKILL.md")
        for body in (design, edit):
            assert "PipeTranscribe" in body
            assert "PipeSpeechGen" in body
            assert "mthds-reference.md#pipetranscribe--turn-a-recording-into-text" in body
            assert "mthds-reference.md#pipespeechgen--speak-a-text" in body

    def test_inputs_skill_maps_recordings_to_audio(self, target: str) -> None:
        body = _read(target, "mthds-inputs/SKILL.md")
        for row in (
            "| `.mp3` | MP3 audio | `native.Audio` (mime: `audio/mpeg`) |",
            "| `.wav` | WAV audio | `native.Audio` (mime: `audio/wav`) |",
            "| `.m4a` | MPEG-4 audio, as phones record it | `native.Audio` (mime: `audio/mp4`) |",
            "| `.ogg`, `.oga`, `.opus` | Ogg audio (Vorbis or Opus) | `native.Audio` (mime: `audio/ogg`) |",
            "| `.flac` | FLAC audio | `native.Audio` (mime: `audio/flac`) |",
            "| `.webm`, `.weba` | WebM audio, as browsers record it | `native.Audio` (mime: `audio/webm`) |",
            "| `.3gp` | 3GPP audio, as older phones record it | `native.Audio` (mime: `audio/3gpp`) |",
            "| `.3g2` | 3GPP2 audio, as older phones record it | `native.Audio` (mime: `audio/3gpp2`) |",
        ):
            assert row in body
        assert "| `native.Audio` | `url`, `mime_type?`, `title?`, `duration_seconds?` |" in body
        assert '"concept": "native.Audio"' in body
        assert "\n### Audio\n" in body
        assert "**A URL takes the concept of the input it fills, not the shape of its address.**" in body
        assert "An `Audio` input has no local generation method" in body
