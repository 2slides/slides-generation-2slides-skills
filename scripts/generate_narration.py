#!/usr/bin/env python3
"""
Generate AI voice narration for slides using the 2slides API
(POST /slides/generate-narration). Works on completed Nano Banana jobs
(create-like-this / create-pdf-slides). Always async: poll with get_job_status.py.

Parameters match https://2slides.com/api.md: jobId, mode (single|multi),
speakerName, voice, speaker1Name/speaker2Name, speaker1Voice/speaker2Voice,
contentMode (concise|standard), includeIntro.
"""

import os
import sys
import json
import argparse
from typing import Optional, Dict, Any

import requests

from api_constants import API_BASE_URL, NARRATION_VOICES, NARRATION_MODES, NARRATION_CONTENT_MODES


def get_api_key() -> str:
    """Get API key from environment variable."""
    api_key = os.environ.get("SLIDES_2SLIDES_API_KEY")
    if not api_key:
        raise ValueError(
            "API key not found. Set SLIDES_2SLIDES_API_KEY environment variable.\n"
            "Get your API key from: https://2slides.com/api"
        )
    return api_key


def _check_voice(voice: Optional[str], flag: str) -> None:
    if voice and voice not in NARRATION_VOICES:
        raise ValueError(f"Unknown voice for {flag}: '{voice}'. Use --list-voices to see all {len(NARRATION_VOICES)}.")


def generate_narration(
    job_id: str,
    mode: str = "single",
    voice: str = "Puck",
    speaker_name: Optional[str] = None,
    speaker1_name: Optional[str] = None,
    speaker2_name: Optional[str] = None,
    speaker1_voice: Optional[str] = None,
    speaker2_voice: Optional[str] = None,
    content_mode: str = "standard",
    include_intro: bool = True,
    api_key: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Start narration for a completed Nano Banana job.

    Single mode: one voice; speakerName enables the spoken intro (without it the
    API skips the intro). Multi mode: speaker1Name and speaker2Name are required.
    Cost: 210 credits per page (10 for text, 200 for audio).
    """
    if api_key is None:
        api_key = get_api_key()
    if mode not in NARRATION_MODES:
        raise ValueError(f"--mode must be one of {NARRATION_MODES}")
    if content_mode not in NARRATION_CONTENT_MODES:
        raise ValueError(f"--content-mode must be one of {NARRATION_CONTENT_MODES}")

    payload: Dict[str, Any] = {"jobId": job_id, "mode": mode, "contentMode": content_mode}
    if mode == "single":
        _check_voice(voice, "--voice")
        payload["voice"] = voice
        payload["includeIntro"] = include_intro
        if speaker_name:
            payload["speakerName"] = speaker_name
    else:
        if not speaker1_name or not speaker2_name:
            raise ValueError("Multi-speaker mode requires --speaker1-name and --speaker2-name")
        _check_voice(speaker1_voice, "--speaker1-voice")
        _check_voice(speaker2_voice, "--speaker2-voice")
        payload.update({"speaker1Name": speaker1_name, "speaker2Name": speaker2_name})
        if speaker1_voice:
            payload["speaker1Voice"] = speaker1_voice
        if speaker2_voice:
            payload["speaker2Voice"] = speaker2_voice

    print(f"Generating voice narration ({mode} speaker, {content_mode})...", file=sys.stderr)
    response = requests.post(
        f"{API_BASE_URL}/slides/generate-narration",
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=120,
    )
    try:
        result = response.json()
    except ValueError:
        result = {}

    if not response.ok or not result.get("success"):
        # e.g. {"error":"Job is not completed","code":"JOB_NOT_COMPLETED"}
        code = result.get("code")
        details = result.get("details")
        raise ValueError(
            f"API error ({response.status_code}): {result.get('error') or response.text[:300]}"
            f"{f' (code={code})' if code else ''}{f' details={details}' if details else ''}"
        )

    data = result.get("data") or {
        "jobId": result.get("jobId") or job_id,
        "status": result.get("status") or "pending",
        "message": result.get("message") or "Narration generation started",
    }
    print("✓ Narration generation started!", file=sys.stderr)
    print(f"  Job ID: {data.get('jobId')}", file=sys.stderr)
    print("Use get_job_status.py to check progress", file=sys.stderr)
    return data


def list_voices() -> None:
    print(f"Available voices ({len(NARRATION_VOICES)} total):")
    print("-" * 40)
    for i, voice in enumerate(NARRATION_VOICES, 1):
        print(f"{i:2d}. {voice}")
    print("-" * 40)
    print("\nDefaults: Puck (single / speaker 1), Aoede (speaker 2)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate AI voice narration for 2slides presentations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available voices
  %(prog)s --list-voices

  # Single speaker, default voice (Puck)
  %(prog)s --job-id "abc-123-def-456"

  # Single speaker with a spoken intro and a specific voice
  %(prog)s --job-id "abc-123-def-456" --speaker-name "Alice" --voice Aoede

  # No speaker intro, shorter script
  %(prog)s --job-id "abc-123-def-456" --no-intro --content-mode concise

  # Two speakers (names required)
  %(prog)s --job-id "abc-123-def-456" --multi-speaker \\
    --speaker1-name "Alice" --speaker2-name "Bob" --speaker1-voice Aoede --speaker2-voice Puck

Credit Cost: 210 credits per page (10 for text, 200 for audio)
        """,
    )
    parser.add_argument("--job-id", help="Job ID of a completed Nano Banana job (UUID)")
    parser.add_argument("--mode", choices=NARRATION_MODES, default="single", help="single or multi (default: single)")
    parser.add_argument("--multi-speaker", action="store_true", help="Shortcut for --mode multi")
    parser.add_argument("--speaker-name", help="Speaker name for the intro (single mode)")
    parser.add_argument("--voice", default="Puck", help="Voice (single mode, default: Puck)")
    parser.add_argument("--speaker1-name", help="Speaker 1 name (multi mode, required)")
    parser.add_argument("--speaker2-name", help="Speaker 2 name (multi mode, required)")
    parser.add_argument("--speaker1-voice", help="Speaker 1 voice (multi mode, default: Puck)")
    parser.add_argument("--speaker2-voice", help="Speaker 2 voice (multi mode, default: Aoede)")
    parser.add_argument("--content-mode", choices=NARRATION_CONTENT_MODES, default="standard",
                        help="concise or standard (default: standard)")
    parser.add_argument("--no-intro", action="store_true", help="Omit the speaker introduction (single mode)")
    parser.add_argument("--list-voices", action="store_true", help="List available voices and exit")
    args = parser.parse_args()

    if args.list_voices:
        list_voices()
        return
    if not args.job_id:
        print("Error: --job-id is required (or use --list-voices)", file=sys.stderr)
        sys.exit(1)

    try:
        result = generate_narration(
            job_id=args.job_id,
            mode="multi" if args.multi_speaker else args.mode,
            voice=args.voice,
            speaker_name=args.speaker_name,
            speaker1_name=args.speaker1_name,
            speaker2_name=args.speaker2_name,
            speaker1_voice=args.speaker1_voice,
            speaker2_voice=args.speaker2_voice,
            content_mode=args.content_mode,
            include_intro=not args.no_intro,
        )
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
