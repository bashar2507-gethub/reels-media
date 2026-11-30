"""PoC-1: build one test Reel and run the Media Gate. Nothing is uploaded, scheduled or published.

    python scripts/run_poc1.py                          # offline: espeak-ng placeholder voice
    python scripts/run_poc1.py --tts elevenlabs --estimate-only   # characters and credits, no API call
    python scripts/run_poc1.py --tts elevenlabs         # needs ELEVENLABS_API_KEY (paid plan)

The voice is never sped up to hit a target length: the length follows natural narration,
and a Reel outside 25-30 s is reported as a warning.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
ROOT = Path(__file__).resolve().parent.parent

from app.audio_metrics import ARABIC_RATE_WPM, analyse  # noqa: E402
from app.caption_qa import check_caption_order  # noqa: E402
from app.config import CONTENT_DIR, ELEVENLABS_VOICE_ID, OUTPUT_DIR, SPEC  # noqa: E402
from app.images import scene_images  # noqa: E402
from app.subtitles import write_ass  # noqa: E402
from app.timeline import (build_timeline, build_timeline_from_narration, narration_text,  # noqa: E402
                          timeline_from_speech)
from app.tts import ElevenLabsTTS, EspeakTTS, TTSError, estimated_credits, speech_from_recording  # noqa: E402
from app.validation import validate_reel  # noqa: E402
from app.video_assembler import assemble, extract_cover  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--script", type=Path, default=CONTENT_DIR / "poc1.json")
    parser.add_argument("--out", type=Path, default=OUTPUT_DIR / "poc1")
    parser.add_argument("--tts", choices=["espeak", "elevenlabs"], default="espeak")
    # espeak-ng's -s value does not map to Arabic words: -s 150 measured 99 wpm and -s 236 measured 147 wpm
    # (narration pace), so 210 is interpolated to land near 135. Placeholder only.
    parser.add_argument("--wpm", type=int, default=210, help="espeak-ng -s value (placeholder voice only)")
    parser.add_argument("--voice-id", default=os.environ.get("ELEVENLABS_VOICE_ID", ELEVENLABS_VOICE_ID))
    parser.add_argument("--model", default=os.environ.get("ELEVENLABS_MODEL_ID", "eleven_v4"))
    parser.add_argument("--speed", type=float, default=0.95)
    parser.add_argument("--stability", type=float, default=0.45)
    parser.add_argument("--similarity", type=float, default=0.75)
    parser.add_argument("--style", type=float, default=0.0)
    parser.add_argument("--estimate-only", action="store_true", help="print characters and credits, call nothing")
    parser.add_argument("--narration", type=Path,
                        help="words JSON of a narration already generated (its 'audio' file sits next to it)")
    parser.add_argument("--sentence-gap", type=float, default=0.0, help="extra pause between sentences (s)")
    parser.add_argument("--scene-gap", type=float, default=0.0, help="extra pause between scenes (s)")
    parser.add_argument("--release", action="store_true",
                        help="publishing build: no on-screen test label (everything else identical)")
    parser.add_argument("--visuals", choices=["procedural", "auto", "ai"], default="procedural",
                        help="scene images: procedural only, AI with procedural fallback (auto), or AI only")
    args = parser.parse_args()

    script = json.loads(args.script.read_text(encoding="utf-8"))
    text = narration_text(script)
    if args.tts == "elevenlabs" and args.estimate_only:
        print(f"narration: {len(text)} characters, about {estimated_credits(text)} credits per take "
              f"({args.model}, voice {args.voice_id})")
        return 0

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    visuals, image_report = scene_images(script["scenes"], out / "visuals",
                                         token=os.environ.get("HF_TOKEN"), mode=args.visuals)
    gaps = {"sentence_gap": args.sentence_gap, "scene_gap": args.scene_gap}
    if "gaps" in script:  # per-Reel pauses added between sentences/scenes, e.g. 0 for a voice with natural pauses
        gaps = {"sentence_gap": float(script["gaps"].get("sentence", 0)), "scene_gap": float(script["gaps"].get("scene", 0))}
    if args.narration:
        meta = json.loads(args.narration.read_text(encoding="utf-8"))
        (out / "audio").mkdir(parents=True, exist_ok=True)
        speech = speech_from_recording(args.narration.parent / meta["audio"], meta["words"], out / "audio" / "narration.wav")
        timeline = timeline_from_speech(script, speech, out / "audio", **gaps)
        voice_label = f"ElevenLabs {meta.get('model_id')} · {meta.get('voice')} ({meta.get('voice_id')})"
        tag = "PoC-1 · خلفيات مؤقتة للاختبار"
    elif args.tts == "elevenlabs":
        try:
            tts = ElevenLabsTTS(args.voice_id, args.model, stability=args.stability, similarity_boost=args.similarity,
                                style=args.style, speed=args.speed)
            timeline = build_timeline_from_narration(script, tts, out / "audio", **gaps)
        except TTSError as err:
            print(f"STOPPED at text-to-speech: {err}")
            return 2
        voice_label, tag = f"ElevenLabs {args.model} · voice {args.voice_id}", "PoC-1 · خلفيات مؤقتة للاختبار"
    else:
        timeline = build_timeline(script, EspeakTTS("ar", args.wpm), out / "audio")
        voice_label, tag = "espeak-ng placeholder", "PoC-1 · خلفيات وصوت مؤقتان للاختبار"

    if args.release:
        tag = script.get("series_label")  # e.g. «خرافة أم حقيقة؟ · 3», small at the top; nothing when absent
    voice = analyse(timeline.voice_path, " ".join(s.say for s in timeline.sentences))
    ass_path = write_ass(timeline, out / "captions.ass", tag=tag)
    (out / "timeline.json").write_text(json.dumps(
        {"duration": timeline.duration, "timing": timeline.timing, "voice": voice_label, "voice_metrics": voice.as_dict(),
         "scenes": [asdict(s) for s in timeline.scenes]}, ensure_ascii=False, indent=2, default=str), encoding="utf-8")

    started = time.time()
    videos = {s["visual"]: {"file": ROOT / s["video_file"], **s.get("video_play", {})} for s in script["scenes"]
              if s.get("video_file") and (ROOT / s["video_file"]).is_file()}  # moving exercise scenes (2026-11-30)
    video = assemble(timeline, visuals, ass_path, out / f"{script['reel_id']}.mp4", videos=videos)
    cover_at = script.get("cover_at_seconds", 1.0)
    from app import intro
    intro_info = None
    if script.get("intro") == "marah" and intro.MARAH.exists():  # MARAH MOMENT opens the Reels she presents
        body = video.with_name(video.stem + "_body.mp4")
        video.replace(body)
        transition = script.get("intro_transition", "flash")
        intro.prepend(body, video, transition, path=intro.MARAH)  # her catchphrase starts the hook, so it goes first
        cover_at += intro.offset(intro.MARAH)
        intro_info = {"position": "start", "file": "assets/intro/marah_moment.mp4", "transition": transition}
    elif script.get("intro", True) and intro.INTRO.exists():   # THE BLANKET EFFECT on every Reel
        body = video.with_name(video.stem + "_body.mp4")
        video.replace(body)
        transition = script.get("intro_transition", "flash")
        # hook first is the default since the owner approved it on 2026-11-15; "start" puts the intro first
        if script.get("intro_position", "after_hook") == "after_hook" and len(timeline.sentences) > 1:
            at = intro.hook_end(timeline)  # hook question first, then the intro, then the rest
            intro.insert_after(body, video, at, transition)
            if cover_at >= at:
                cover_at += intro.offset()
            intro_info = {"position": "after_hook", "at_s": round(at, 3), "transition": transition}
        else:
            intro.prepend(body, video, transition)
            cover_at += intro.offset()
            intro_info = {"position": "start", "transition": transition}
    outro_info = None
    if script.get("outro", "marah") and intro.OUTRO.exists():  # owner, 2026-11-28: Marah's outro ends every Reel
        body = video.with_name(video.stem + "_main.mp4")
        video.replace(body)
        intro.append(body, video)
        outro_info = {"file": "assets/outro/marah_outro.mp4", "duration_s": round(intro.duration(intro.OUTRO), 2)}
    render_seconds = time.time() - started
    cover = extract_cover(video, cover_at, out / f"{script['reel_id']}_cover.jpg")

    spec = SPEC
    if script.get("target_s"):  # per-Reel duration range set by the owner, e.g. [45, 75]
        from dataclasses import replace
        spec = replace(SPEC, target_min_s=float(script["target_s"][0]), target_max_s=float(script["target_s"][1]))
    report = validate_reel(video, spec)
    qa = check_caption_order(ass_path, timeline)
    low, high = script.get("rate_wpm") or ARABIC_RATE_WPM  # per-Reel range when the owner picked a slower voice
    report["checks"] += [
        {"name": "captions_rtl_order", "passed": qa["passed"],
         "value": f"{qa['checked']} positions checked" + (f", {len(qa['failures'])} wrong" if qa["failures"] else ""),
         "limit": "highlight follows right-to-left reading", "source": "internal", "severity": "hard"},
        {"name": "speaking_rate", "passed": low <= voice.wpm_span <= high, "value": f"{voice.wpm_span:.0f} wpm",
         "limit": f"{low}-{high} Arabic words per minute", "source": "internal", "severity": "soft"},
    ]
    report["passed"] = report["passed"] and qa["passed"]
    report["warnings"] = [c["name"] for c in report["checks"] if c["severity"] == "soft" and not c["passed"]]
    report.update({"cover_at_seconds": round(cover_at, 2), "intro": intro_info, "outro": outro_info})
    report.update({"render_seconds": round(render_seconds, 1), "cover": str(cover), "voice": voice_label,
                   "voice_metrics": voice.as_dict(), "caption_failures": qa["failures"], "visuals": image_report})
    (out / "media_gate.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"video: {video}  ({timeline.duration:.2f} s, rendered in {render_seconds:.0f} s) | voice: {voice_label}")
    for c in report["checks"]:
        mark = "PASS" if c["passed"] else ("WARN" if c["severity"] == "soft" else "FAIL")
        print(f"  {mark:4} {c['name']:<22} {c['value']:<34} limit: {c['limit']} [{c['source']}]")
    print(f"visuals: {len(image_report['ai'])} AI, {len(image_report['fallback'])} procedural"
          + (f" (errors: {image_report['errors']})" if image_report["errors"] else ""))
    print("MEDIA GATE:", "PASSED" if report["passed"] else "FAILED", "| warnings:", report["warnings"] or "none")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
