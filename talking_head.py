"""
talking_head.py
===============
A pure-Python talking-head animation module for lecture videos.

Draws a cartoon lecturer avatar frame-by-frame using Pillow.
The avatar's mouth moves in sync with speech timing, eyes blink
periodically, and lecture text appears on a chalkboard beside them.

No external models, no AI, no downloads -- just Pillow drawing.

Components
----------
1. AvatarRenderer   -- draws the cartoon face with different expressions
2. ChalkboardLayout -- draws the background, text area, and avatar area
3. generate_frames  -- renders all frames for a given duration + FPS
"""

import math
import textwrap
import os
from PIL import Image, ImageDraw, ImageFont


# ---------------------------------------------------------------------------
#  CONFIG
# ---------------------------------------------------------------------------
AVATAR_SIZE = 280          # diameter of the avatar head
AVATAR_SKIN = (255, 218, 185)    # peach skin color
AVATAR_HAIR = (60, 40, 25)      # dark brown hair
EYE_COLOR = (45, 80, 140)       # blue eyes
MOUTH_COLOR = (180, 60, 50)     # red-ish mouth
LIP_COLOR = (200, 100, 90)

# Mouth animation: cycle through shapes for "talking"
# Each shape = (width_ratio, height_ratio) of the mouth ellipse
MOUTH_SHAPES = [
    (0.30, 0.08),   # closed / resting
    (0.28, 0.18),   # slightly open
    (0.32, 0.28),   # medium open
    (0.25, 0.35),   # wide open (for emphasis)
    (0.32, 0.22),   # medium
    (0.28, 0.12),   # closing
]

# Speaking rate: how fast to cycle through mouth shapes
MOUTH_CYCLE_SPEED = 6.0  # cycles per second (6 = natural speech feel)

# Blink timing
BLINK_INTERVAL = 3.5     # seconds between blinks
BLINK_DURATION = 0.15    # how long a blink lasts


# =========================================================================
#  1. AVATAR RENDERER
# =========================================================================
class AvatarRenderer:
    """
    Draws a cartoon lecturer face onto a Pillow Image.

    The avatar has:
    - Circular head with skin color
    - Hair (top portion darker)
    - Eyes with pupils (can blink)
    - Eyebrows
    - Nose
    - Mouth (multiple shapes for speech animation)
    - Shirt collar at the bottom
    """

    def __init__(self, center_x: int, center_y: int, size: int = AVATAR_SIZE):
        self.cx = center_x
        self.cy = center_y
        self.size = size
        self.r = size // 2  # head radius

    def draw(
        self,
        draw: ImageDraw.ImageDraw,
        mouth_shape_idx: int = 0,
        is_blinking: bool = False,
    ) -> None:
        """Draw the complete avatar at the current state."""
        self._draw_body(draw)
        self._draw_head(draw)
        self._draw_hair(draw)
        self._draw_eyes(draw, is_blinking)
        self._draw_eyebrows(draw)
        self._draw_nose(draw)
        self._draw_mouth(draw, mouth_shape_idx)

    def _draw_body(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw shirt/body below the head."""
        body_top = self.cy + self.r - 15
        body_w = int(self.r * 1.6)
        # Shirt
        draw.rounded_rectangle(
            [self.cx - body_w, body_top, self.cx + body_w, body_top + 120],
            radius=20,
            fill=(50, 90, 160),  # blue shirt
        )
        # Collar
        collar_points = [
            (self.cx - 30, body_top),
            (self.cx, body_top + 35),
            (self.cx + 30, body_top),
        ]
        draw.polygon(collar_points, fill=(40, 75, 140))
        # Tie
        tie_points = [
            (self.cx - 8, body_top + 10),
            (self.cx + 8, body_top + 10),
            (self.cx + 5, body_top + 70),
            (self.cx - 5, body_top + 70),
        ]
        draw.polygon(tie_points, fill=(160, 50, 50))

    def _draw_head(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw the head circle."""
        draw.ellipse(
            [self.cx - self.r, self.cy - self.r,
             self.cx + self.r, self.cy + self.r],
            fill=AVATAR_SKIN,
            outline=(220, 190, 160),
            width=2,
        )

    def _draw_hair(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw hair on top of the head."""
        # Main hair cap
        hair_r = self.r + 8
        draw.pieslice(
            [self.cx - hair_r, self.cy - hair_r - 15,
             self.cx + hair_r, self.cy + hair_r - 15],
            start=200, end=340,
            fill=AVATAR_HAIR,
        )
        # Side hair
        side_w = 18
        draw.rectangle(
            [self.cx - self.r - 5, self.cy - 30,
             self.cx - self.r + side_w, self.cy + 30],
            fill=AVATAR_HAIR,
        )
        draw.rectangle(
            [self.cx + self.r - side_w + 5, self.cy - 30,
             self.cx + self.r + 5, self.cy + 30],
            fill=AVATAR_HAIR,
        )

    def _draw_eyes(self, draw: ImageDraw.ImageDraw, is_blinking: bool) -> None:
        """Draw eyes (or closed eyes if blinking)."""
        eye_y = self.cy - 25
        left_x = self.cx - 50
        right_x = self.cx + 50
        eye_w = 22
        eye_h = 25

        if is_blinking:
            # Closed eyes = horizontal lines
            draw.line(
                [(left_x - eye_w, eye_y), (left_x + eye_w, eye_y)],
                fill=(80, 50, 30), width=3,
            )
            draw.line(
                [(right_x - eye_w, eye_y), (right_x + eye_w, eye_y)],
                fill=(80, 50, 30), width=3,
            )
        else:
            # Eye whites
            for ex in [left_x, right_x]:
                draw.ellipse(
                    [ex - eye_w, eye_y - eye_h, ex + eye_w, eye_y + eye_h],
                    fill=(255, 255, 255),
                    outline=(100, 70, 50), width=2,
                )
                # Iris
                iris_r = 12
                draw.ellipse(
                    [ex - iris_r, eye_y - iris_r, ex + iris_r, eye_y + iris_r],
                    fill=EYE_COLOR,
                )
                # Pupil
                pupil_r = 5
                draw.ellipse(
                    [ex - pupil_r, eye_y - pupil_r, ex + pupil_r, eye_y + pupil_r],
                    fill=(10, 10, 10),
                )
                # Light reflection
                draw.ellipse(
                    [ex - 8, eye_y - 8, ex - 3, eye_y - 3],
                    fill=(255, 255, 255),
                )

    def _draw_eyebrows(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw eyebrows above eyes."""
        brow_y = self.cy - 58
        # Left eyebrow
        draw.arc(
            [self.cx - 80, brow_y - 10, self.cx - 25, brow_y + 15],
            start=200, end=340,
            fill=AVATAR_HAIR, width=4,
        )
        # Right eyebrow
        draw.arc(
            [self.cx + 25, brow_y - 10, self.cx + 80, brow_y + 15],
            start=200, end=340,
            fill=AVATAR_HAIR, width=4,
        )

    def _draw_nose(self, draw: ImageDraw.ImageDraw) -> None:
        """Draw a simple nose."""
        nose_y = self.cy + 10
        draw.arc(
            [self.cx - 12, nose_y - 5, self.cx + 12, nose_y + 15],
            start=30, end=150,
            fill=(200, 170, 140), width=3,
        )

    def _draw_mouth(self, draw: ImageDraw.ImageDraw, shape_idx: int) -> None:
        """Draw mouth with the given shape (for animation)."""
        mouth_y = self.cy + 55
        w_ratio, h_ratio = MOUTH_SHAPES[shape_idx % len(MOUTH_SHAPES)]
        mouth_w = int(self.size * w_ratio)
        mouth_h = int(self.size * h_ratio)

        if mouth_h < 15:
            # Closed / resting mouth = just a line with slight curve
            draw.arc(
                [self.cx - mouth_w, mouth_y - 8,
                 self.cx + mouth_w, mouth_y + 12],
                start=10, end=170,
                fill=MOUTH_COLOR, width=3,
            )
        else:
            # Open mouth = ellipse
            draw.ellipse(
                [self.cx - mouth_w, mouth_y - mouth_h // 2,
                 self.cx + mouth_w, mouth_y + mouth_h // 2],
                fill=(120, 30, 30),      # inside mouth (dark)
                outline=MOUTH_COLOR,
                width=2,
            )
            # Teeth (top)
            teeth_h = min(mouth_h // 3, 12)
            draw.rectangle(
                [self.cx - mouth_w + 8, mouth_y - mouth_h // 2 + 2,
                 self.cx + mouth_w - 8, mouth_y - mouth_h // 2 + teeth_h],
                fill=(255, 255, 250),
            )
            # Tongue hint (for wide open)
            if h_ratio > 0.25:
                tongue_r = mouth_w // 2
                draw.ellipse(
                    [self.cx - tongue_r, mouth_y,
                     self.cx + tongue_r, mouth_y + mouth_h // 2 - 3],
                    fill=(210, 100, 100),
                )


# =========================================================================
#  2. CHALKBOARD LAYOUT
# =========================================================================
def draw_chalkboard_frame(
    width: int,
    height: int,
    script: str,
    avatar_renderer: AvatarRenderer,
    mouth_idx: int = 0,
    is_blinking: bool = False,
    progress: float = 0.0,
    slide_images: list = None,
    slide_timings: list = None,
    current_time: float = 0.0,
) -> Image.Image:
    """
    Render one complete frame:
      - When slide_images are provided: full-screen PPT slide with
        a small avatar overlay in the bottom-right corner.
        Slides switch based on slide_timings (synced with narration).
      - Otherwise: classic chalkboard + avatar layout.

    Args:
        width, height: frame dimensions
        script: lecture text to show on chalkboard (fallback)
        avatar_renderer: the AvatarRenderer instance
        mouth_idx: which mouth shape to use (for animation)
        is_blinking: whether eyes should be closed
        progress: 0.0-1.0 how far through the lecture
        slide_images: list of PIL Images (one per slide) from the PPT
        slide_timings: list of (start_sec, end_sec) per slide for sync
        current_time: current playback time in seconds

    Returns: PIL Image
    """

    if slide_images and len(slide_images) > 0:
        # ── Pick the correct slide based on timing sync ──
        if slide_timings and len(slide_timings) == len(slide_images):
            slide_idx = len(slide_images) - 1  # default to last
            for i, (start, end) in enumerate(slide_timings):
                if current_time < end:
                    slide_idx = i
                    break
        else:
            # Fallback: linear progress
            slide_idx = min(
                int(progress * len(slide_images)),
                len(slide_images) - 1,
            )

        # ── Full-screen PPT slide as background ──
        slide_img = slide_images[slide_idx].resize((width, height), Image.LANCZOS)
        img = slide_img.convert("RGB")
        draw = ImageDraw.Draw(img)

        # ── Slide counter (bottom-left) ──
        try:
            small_font = ImageFont.truetype("arial.ttf", 14)
        except OSError:
            small_font = ImageFont.load_default()
        indicator = f"Slide {slide_idx + 1} / {len(slide_images)}"
        draw.text((14, height - 26), indicator,
                  fill=(120, 130, 150), font=small_font)

        # ── Progress bar (bottom) ──
        bar_h = 4
        bar_y = height - 6
        draw.rectangle([0, bar_y, width, bar_y + bar_h], fill=(220, 225, 230))
        draw.rectangle([0, bar_y, int(width * progress), bar_y + bar_h],
                       fill=(0, 160, 70))

        return img

    # ══════════════════════════════════════════════════════════════════
    #  FALLBACK: chalkboard layout (no PPT slides)
    # ══════════════════════════════════════════════════════════════════
    img = Image.new("RGB", (width, height), color=(34, 85, 34))
    draw = ImageDraw.Draw(img)
    divider_x = int(width * 0.58)

    border = 14
    draw.rectangle(
        [border, border, width - border, height - border],
        outline=(160, 130, 90), width=5,
    )
    draw.line(
        [(divider_x, border + 10), (divider_x, height - border - 10)],
        fill=(120, 100, 70), width=2,
    )

    try:
        title_font = ImageFont.truetype("arial.ttf", 32)
        body_font = ImageFont.truetype("arial.ttf", 18)
        small_font = ImageFont.truetype("arial.ttf", 14)
    except OSError:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        small_font = ImageFont.load_default()

    draw.text(
        (40, 30), "Mini RAG -- Lecture",
        fill=(255, 255, 255), font=title_font,
    )
    draw.line([(40, 70), (divider_x - 30, 70)], fill=(200, 200, 200), width=2)

    text_to_show = script[:int(len(script) * min(progress + 0.15, 1.0))]
    text_to_show = text_to_show[:600]
    wrapped = textwrap.fill(text_to_show, width=48)
    draw.text((40, 85), wrapped, fill=(230, 230, 200), font=body_font)

    bar_y = height - 40
    bar_w = divider_x - 80
    draw.rectangle([40, bar_y, 40 + bar_w, bar_y + 8], fill=(60, 60, 60))
    draw.rectangle(
        [40, bar_y, 40 + int(bar_w * progress), bar_y + 8],
        fill=(100, 200, 100),
    )
    draw.text(
        (40 + bar_w + 10, bar_y - 4),
        f"{int(progress * 100)}%", fill=(180, 180, 140), font=small_font,
    )
    draw.text(
        (40, height - 25), "Generated by Mini RAG Prototype",
        fill=(140, 140, 110), font=small_font,
    )

    # Avatar (right side)
    avatar_renderer.draw(draw, mouth_shape_idx=mouth_idx, is_blinking=is_blinking)

    # Speaking indicator
    if mouth_idx > 0:
        indicator_y = avatar_renderer.cy + avatar_renderer.r + 80
        for i in range(3):
            dot_alpha = (mouth_idx + i) % len(MOUTH_SHAPES)
            dot_r = 3 + dot_alpha
            dot_x = avatar_renderer.cx - 15 + i * 15
            gray = 150 + dot_alpha * 15
            draw.ellipse(
                [dot_x - dot_r, indicator_y - dot_r,
                 dot_x + dot_r, indicator_y + dot_r],
                fill=(gray, gray, gray),
            )

    return img


# =========================================================================
#  3. FRAME GENERATOR
# =========================================================================
def generate_frames(
    width: int,
    height: int,
    script: str,
    duration: float,
    fps: int = 24,
    output_dir: str = "output",
    slide_images: list = None,
    slide_timings: list = None,
) -> list[str]:
    """
    Generate all video frames for the talking-head lecture.

    Args:
        width, height: frame dimensions
        script: lecture text
        duration: total audio duration in seconds
        fps: frames per second
        output_dir: where to save frame images
        slide_images: optional list of PIL Images (PPT slides) for background
        slide_timings: optional list of (start_sec, end_sec) per slide for sync

    Returns: list of frame file paths (in order)
    """
    total_frames = int(duration * fps)
    if total_frames < 1:
        total_frames = 1

    # --- Avatar placement ---
    if slide_images and len(slide_images) > 0:
        # PPT mode: small avatar in bottom-right panel
        avatar_size = 150
        avatar_x = width - 135
        avatar_y = height - 180
        avatar = AvatarRenderer(avatar_x, avatar_y, size=avatar_size)
        print(f"      [TalkingHead] Full-screen PPT mode with synced slides")
    else:
        # Classic mode: larger avatar on right side
        avatar_x = int(width * 0.78)
        avatar_y = int(height * 0.38)
        avatar = AvatarRenderer(avatar_x, avatar_y, size=AVATAR_SIZE)

    frames_dir = os.path.join(output_dir, "_frames")
    os.makedirs(frames_dir, exist_ok=True)

    frame_paths: list[str] = []
    print(f"      [TalkingHead] Rendering {total_frames} frames at {fps} FPS ...")

    for frame_num in range(total_frames):
        t = frame_num / fps   # current time in seconds
        progress = t / duration if duration > 0 else 0.0

        # --- Mouth animation ---
        mouth_phase = t * MOUTH_CYCLE_SPEED
        variation = math.sin(t * 8.0) * 0.5 + 0.5
        mouth_idx = int(mouth_phase + variation) % len(MOUTH_SHAPES)

        # --- Blink animation ---
        is_blinking = False
        time_since_blink = t % BLINK_INTERVAL
        if time_since_blink < BLINK_DURATION:
            is_blinking = True

        # --- Render frame ---
        frame = draw_chalkboard_frame(
            width, height, script,
            avatar,
            mouth_idx=mouth_idx,
            is_blinking=is_blinking,
            progress=progress,
            slide_images=slide_images,
            slide_timings=slide_timings,
            current_time=t,
        )

        # Save frame
        fname = f"frame_{frame_num:05d}.png"
        fpath = os.path.join(frames_dir, fname)
        frame.save(fpath)
        frame_paths.append(fpath)

        # Progress logging every 2 seconds
        if frame_num % (fps * 2) == 0:
            print(f"      [TalkingHead] Frame {frame_num}/{total_frames} "
                  f"({progress * 100:.0f}%)")

    print(f"      [TalkingHead] All {total_frames} frames rendered.")
    return frame_paths


def cleanup_frames(output_dir: str = "output") -> None:
    """Remove temporary frame files after video creation."""
    frames_dir = os.path.join(output_dir, "_frames")
    if os.path.isdir(frames_dir):
        for f in os.listdir(frames_dir):
            try:
                os.remove(os.path.join(frames_dir, f))
            except OSError:
                pass
        try:
            os.rmdir(frames_dir)
        except OSError:
            pass
