"""Smooth Ken Burns motion for still images.

Frames are resampled with sub-pixel precision (PIL affine + bicubic), which avoids
the stepping that FFmpeg's zoompan shows on slow zooms.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image


def smoothstep(p: float) -> float:
    p = min(max(p, 0.0), 1.0)
    return p * p * (3.0 - 2.0 * p)


class StillMotion:
    def __init__(self, image_path: Path, out_w: int, out_h: int,
                 zoom: tuple[float, float] = (1.0, 1.08), pan: tuple[float, float] = (0.0, 0.0)) -> None:
        if min(zoom) < 1.0:
            raise ValueError("zoom must stay >= 1.0 so the frame is always covered")
        self.image = Image.open(image_path).convert("RGB")
        self.out_w, self.out_h = out_w, out_h
        self.zoom, self.pan = zoom, pan
        self.cover = max(out_w / self.image.width, out_h / self.image.height)

    def frame(self, progress: float) -> np.ndarray:
        p = smoothstep(progress)
        scale = self.cover * (self.zoom[0] + (self.zoom[1] - self.zoom[0]) * p)
        vis_w, vis_h = self.out_w / scale, self.out_h / scale
        slack_x = (self.image.width - vis_w) / 2
        slack_y = (self.image.height - vis_h) / 2
        cx = self.image.width / 2 + self.pan[0] * slack_x * (2 * p - 1)
        cy = self.image.height / 2 + self.pan[1] * slack_y * (2 * p - 1)
        x0, y0 = cx - vis_w / 2, cy - vis_h / 2
        data = (1 / scale, 0.0, x0, 0.0, 1 / scale, y0)
        out = self.image.transform((self.out_w, self.out_h), Image.Transform.AFFINE, data,
                                   resample=Image.Resampling.BICUBIC)
        return np.asarray(out, dtype=np.uint8)


def prepare_rep_loop(src: Path, out: Path, seconds: float, out_w: int, out_h: int, fps: int = 30,
                     speed: float = 2.0, back_speed: float = 1.25, trim: float | None = None) -> Path:
    """A moving exercise scene (owner, 2026-11-30): one AI clip from the start to the end of the movement,
    played forward at `speed`, then backward at the slower `back_speed` (the controlled return the scripts
    ask for, «ورجّع ببطء»): one repetition, repeated to cover `seconds`. `trim` keeps only the clip's first
    seconds (drops a hold at the end); a clip that already holds several repetitions uses speed 1 both ways.
    Scaled to cover the frame and centre-cropped. No audio. The narration is never touched."""
    fit = f"scale={out_w}:{out_h}:force_original_aspect_ratio=increase,crop={out_w}:{out_h},setsar=1"
    cut = f"trim=duration={trim},setpts=PTS-STARTPTS," if trim else ""
    graph = (f"[0:v]{cut}{fit},split[a][b];[a]setpts=PTS/{speed},fps={fps}[f];"
             f"[b]reverse,setpts=PTS/{back_speed},fps={fps}[r];[f][r]concat=n=2:v=1[c];"
             f"[c]loop=loop=-1:size=32767,trim=duration={seconds:.3f},setpts=PTS-STARTPTS[v]")
    tmp = out.with_name(out.stem + ".part.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", graph, "-map", "[v]", "-an",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(tmp)], check=True)
    tmp.replace(out)
    return out


class VideoMotion:
    """Frames of a prepared clip, read in order; `frame(progress)` maps 0..1 over the clip's length.
    Asking for an earlier time repeats the last frame read (frames are only ever requested in order)."""

    def __init__(self, clip: Path, out_w: int, out_h: int, fps: int = 30) -> None:
        self.out_w, self.out_h, self.fps = out_w, out_h, fps
        probe = subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
                                "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", str(clip)],
                               check=True, capture_output=True, text=True).stdout.strip()
        self.count = max(1, int(probe or 1))
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clip), "-f", "rawvideo", "-pix_fmt", "rgb24",
                                      "-s", f"{out_w}x{out_h}", "-"], stdout=subprocess.PIPE)
        self.index = -1
        self.last = np.zeros((out_h, out_w, 3), dtype=np.uint8)

    def frame(self, progress: float) -> np.ndarray:
        want = min(self.count - 1, max(0, int(min(max(progress, 0.0), 1.0) * (self.count - 1) + 0.5)))
        size = self.out_w * self.out_h * 3
        while self.index < want:
            raw = self.proc.stdout.read(size)
            if len(raw) < size:
                self.index = want
                break
            self.last = np.frombuffer(raw, dtype=np.uint8).reshape(self.out_h, self.out_w, 3)
            self.index += 1
        return self.last

    def close(self) -> None:
        if self.proc.poll() is None:
            self.proc.kill()
