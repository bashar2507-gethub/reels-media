import subprocess

import numpy as np

from app.motion import VideoMotion, prepare_rep_loop


def _clip(path, seconds=1.0):
    # a white bar that moves left to right: a stand-in for one movement
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=90x160:r=30:d={seconds}",
                    "-f", "lavfi", "-i", "color=white:s=10x40:r=30",
                    "-filter_complex", "[0][1]overlay=x='t*40':y=60:shortest=1", "-pix_fmt", "yuv420p", str(path)],
                   check=True)


def test_rep_loop_covers_scene_and_returns(tmp_path):
    src = tmp_path / "move.mp4"
    _clip(src, 2.0)
    loop = prepare_rep_loop(src, tmp_path / "loop.mp4", 3.0, 54, 96, speed=2.0, back_speed=2.0)
    m = VideoMotion(loop, 54, 96)
    assert 85 <= m.count <= 92          # 3 s at 30 fps
    first = m.frame(0.0).copy()
    mid = m.frame(1 / 3).copy()         # 1.0 s: end of the push (2 s clip at double speed)
    rep_end = m.frame(2 / 3).copy()     # 2.0 s: back at the start (forward 1 s + backward 1 s)
    m.close()
    assert first.shape == (96, 54, 3)
    assert np.abs(mid.astype(int) - first).mean() > np.abs(rep_end.astype(int) - first).mean()


def test_frames_only_move_forward(tmp_path):
    src = tmp_path / "move.mp4"
    _clip(src, 1.0)
    m = VideoMotion(prepare_rep_loop(src, tmp_path / "loop.mp4", 1.0, 54, 96), 54, 96)
    a = m.frame(0.5).copy()
    assert np.array_equal(m.frame(0.2), a)   # an earlier time keeps the last frame
    m.close()
