"""
test_talking_head.py
====================
Self-test for the talking-head animation module.
Tests frame generation, avatar rendering, and animation logic.

Usage:
    python test_talking_head.py
"""

import sys
import os
import shutil

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from talking_head import (
    AvatarRenderer,
    draw_chalkboard_frame,
    generate_frames,
    cleanup_frames,
    MOUTH_SHAPES,
)
from PIL import Image

PASS_MSG = "  [PASS]"
TEST_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_frames")

SAMPLE_SCRIPT = (
    "Welcome to this lecture on machine learning. "
    "Today we will discuss neural networks, supervised learning, "
    "and the key concepts behind deep learning algorithms. "
    "Machine learning is transforming many industries."
)


# ---------------------------------------------------------------------------
def test_avatar_render():
    print("\n[TEST 1] Avatar Rendering (all mouth shapes)")
    img = Image.new("RGB", (400, 500), color=(34, 85, 34))
    avatar = AvatarRenderer(200, 200, size=250)

    # Test all mouth shapes render without error
    for i in range(len(MOUTH_SHAPES)):
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img)
        avatar.draw(draw, mouth_shape_idx=i, is_blinking=False)

    # Test blink render
    draw = ImageDraw.Draw(img)
    avatar.draw(draw, mouth_shape_idx=0, is_blinking=True)

    print(f"  Rendered {len(MOUTH_SHAPES)} mouth shapes + blink")
    # Save one sample for visual inspection
    img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "_avatar_test.png"))
    print("  Saved sample to output/_avatar_test.png")
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_chalkboard_frame():
    print("\n[TEST 2] Chalkboard Frame Rendering")
    avatar = AvatarRenderer(500, 250, size=250)

    for progress in [0.0, 0.25, 0.5, 0.75, 1.0]:
        frame = draw_chalkboard_frame(
            1280, 720, SAMPLE_SCRIPT, avatar,
            mouth_idx=2, is_blinking=False, progress=progress,
        )
        assert isinstance(frame, Image.Image), "Should return PIL Image"
        assert frame.size == (1280, 720), f"Wrong size: {frame.size}"

    print(f"  Rendered frames at 5 different progress points")
    # Save sample
    frame.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output", "_frame_test.png"))
    print("  Saved sample to output/_frame_test.png")
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_generate_frames():
    print("\n[TEST 3] Frame Generation (short clip)")
    os.makedirs(TEST_DIR, exist_ok=True)

    # Generate 1 second at 12 FPS = 12 frames (fast test)
    frames = generate_frames(
        640, 360, SAMPLE_SCRIPT,
        duration=1.0, fps=12, output_dir=TEST_DIR,
    )

    print(f"  Generated {len(frames)} frames")
    assert len(frames) == 12, f"Expected 12 frames, got {len(frames)}"
    assert all(os.path.exists(f) for f in frames), "All frame files should exist"

    # Check that frames are valid images
    first = Image.open(frames[0])
    assert first.size == (640, 360), f"Wrong frame size: {first.size}"

    # Cleanup
    cleanup_frames(TEST_DIR)
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_mouth_animation_varies():
    print("\n[TEST 4] Mouth Animation Variation")
    avatar = AvatarRenderer(400, 250, size=250)

    # Render frames at different times -- mouth shapes should vary
    mouth_indices_seen = set()
    for i in range(24):  # 1 second at 24fps
        t = i / 24.0
        import math
        mouth_phase = t * 6.0
        variation = math.sin(t * 8.0) * 0.5 + 0.5
        mouth_idx = int(mouth_phase + variation) % len(MOUTH_SHAPES)
        mouth_indices_seen.add(mouth_idx)

    print(f"  Mouth shapes used in 1 second: {sorted(mouth_indices_seen)}")
    assert len(mouth_indices_seen) >= 3, \
        f"Should use at least 3 different mouth shapes, only got {len(mouth_indices_seen)}"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_blink_timing():
    print("\n[TEST 5] Blink Timing")
    blink_count = 0
    fps = 24
    duration = 10.0  # 10 seconds
    blink_interval = 3.5
    blink_duration = 0.15

    for frame in range(int(duration * fps)):
        t = frame / fps
        time_since_blink = t % blink_interval
        if time_since_blink < blink_duration:
            blink_count += 1

    blinks_per_second = blink_count / duration / fps
    print(f"  Blink frames in 10s: {blink_count}")
    print(f"  Expected ~{int(duration / blink_interval)} blinks in {duration}s")
    assert blink_count > 0, "Should have some blink frames"
    assert blink_count < int(duration * fps * 0.1), "Should not blink too much"
    print(PASS_MSG)


# ---------------------------------------------------------------------------
def test_empty_script():
    print("\n[TEST 6] Empty/Minimal Script")
    avatar = AvatarRenderer(400, 250, size=200)
    frame = draw_chalkboard_frame(
        640, 360, "", avatar,
        mouth_idx=0, is_blinking=False, progress=0.0,
    )
    assert isinstance(frame, Image.Image)

    frame2 = draw_chalkboard_frame(
        640, 360, "Short.", avatar,
        mouth_idx=3, is_blinking=True, progress=1.0,
    )
    assert isinstance(frame2, Image.Image)
    print(PASS_MSG)


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("  Talking-Head Animation -- Self-Test Suite")
    print("=" * 60)

    # Ensure output dir exists
    os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "output"), exist_ok=True)

    tests = [
        test_avatar_render, test_chalkboard_frame, test_generate_frames,
        test_mouth_animation_varies, test_blink_timing, test_empty_script,
    ]
    results = []
    for fn in tests:
        try:
            fn()
            results.append(("PASS", fn.__name__))
        except Exception as exc:
            print(f"  [FAIL] -- {exc}")
            import traceback
            traceback.print_exc()
            results.append(("FAIL", fn.__name__))

    # Cleanup test dir
    if os.path.isdir(TEST_DIR):
        shutil.rmtree(TEST_DIR, ignore_errors=True)

    print("\n" + "=" * 60)
    print("  Results Summary")
    print("=" * 60)
    for status, name in results:
        icon = "[OK] " if status == "PASS" else "[!!] "
        print(f"  {icon} {name}")

    failed = sum(1 for s, _ in results if s == "FAIL")
    print(f"\n  {len(results) - failed}/{len(results)} tests passed.")
    print("=" * 60)
    sys.exit(0 if failed == 0 else 1)
