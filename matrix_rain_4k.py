# matrix_rain_4k.py
# Generates a 4K Matrix "digital rain" looping MP4 using MoviePy + Pillow.

#from moviepy.editor import VideoClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np, random, os
 
# -------- Settings --------
WIDTH, HEIGHT = 3840, 2160        # 4K UHD
FPS = 30
DURATION = 12                      # seconds; loop perfectly at this length
COLUMN_PX = 22                     # column width in pixels (tweak for density)
CHAR_HEIGHT = 22                   # match font size for square-ish cells
GLOW_STEPS = 3                     # simple bloom glow passes
SEED = 42                          # deterministic (helps seamless loop)
 
# Character set: digits + katakana + Latin
KATAKANA = [chr(c) for c in range(0x30A0, 0x30FF)]
ASCII = list("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ")
CHARS = KATAKANA + ASCII

random.seed(SEED); np.random.seed(SEED)

# Try a mono font (Menlo); fall back to default
def load_font(size):
    candidates = [
        "/System/Library/Fonts/Menlo.ttc",
        "/System/Library/Fonts/SFNSMono.ttf",
        "/Library/Fonts/Courier New.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass
    return ImageFont.load_default()

FONT = load_font(CHAR_HEIGHT)

# Layout: columns & streams
num_cols = WIDTH // COLUMN_PX
# Each column has a speed chosen so that after DURATION seconds it resets exactly -> perfect loop.
# We do that by making speed a divisor of HEIGHT (pixels per second) times a small integer ratio.
base_period = HEIGHT + 12 * CHAR_HEIGHT             # include trail
# Choose k so that (speed * DURATION) % base_period == 0 -> speed = (m * base_period) / DURATION
# Pick small m per column for variety
m_vals = np.random.randint(1, 5, size=num_cols)     # 1..4
speeds = (m_vals * base_period) / DURATION          # px/sec

# Each column also gets a random phase (start offset) aligned to base_period
phases = np.random.randint(0, base_period, size=num_cols)

# Pre-generate character streams per column for speed
rows = (HEIGHT // CHAR_HEIGHT) + 20                 # extra for off-screen tail
streams = []
for c in range(num_cols):
    # Make a vertical string of chars for this column
    col_chars = np.random.choice(CHARS, size=rows)
    streams.append(col_chars)

# Simple green gradient ramp (bright head, darker tail)
head_color = np.array([180, 255, 180], dtype=np.uint8)
tail_color = np.array([0, 110, 0], dtype=np.uint8)
trail_len = 18  # characters in the luminous trail

def lerp(a, b, t): return (a*(1-t) + b*t).astype(np.uint8)

# Glow: downscale-upscale blur-ish pass
def glow_pass(img, steps=GLOW_STEPS):
    for _ in range(steps):
        img = img.resize((img.width//2, img.height//2), resample=Image.BILINEAR)
        img = img.resize((img.width*2, img.height*2), resample=Image.BILINEAR)
    return img

def make_frame(t):
    # Create black background
    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)

    for col in range(num_cols):
        x = col * COLUMN_PX + (COLUMN_PX // 6)  # small left padding for aesthetics

        # Vertical offset of the head at time t (mod base_period keeps it looping)
        head_y = int((phases[col] + speeds[col] * t) % base_period) - trail_len * CHAR_HEIGHT

        # Draw trail from tail -> head so head overpaints brightest
        for i in range(trail_len):
            char_y = head_y - i * CHAR_HEIGHT
            if char_y < -CHAR_HEIGHT or char_y >= HEIGHT: 
                continue
            row_idx = ((char_y // CHAR_HEIGHT) + rows//2) % rows
            ch = streams[col][row_idx]

            # color fades from head_color to tail_color
            fade = i / trail_len
            color = tuple(lerp(head_color, tail_color, fade))
            draw.text((x, char_y), ch, font=FONT, fill=color)

        # Occasional background drizzle (dim chars) for depth
        if random.random() < 0.2:
            for _ in range(4):
                by = random.randrange(0, HEIGHT, CHAR_HEIGHT)
                br = ((by // CHAR_HEIGHT) + rows//2) % rows
                ch = streams[col][br]
                draw.text((x, by), ch, font=FONT, fill=(0, 70, 0))

    # Add a soft glow
    gl = glow_pass(img)
    # Screen blend: result = max(base, glow)
    img = Image.fromarray(np.maximum(np.asarray(img), np.asarray(gl)))

    return np.asarray(img)

#clip = VideoClip(make_frame, duration=DURATION)
# Using libx264 for compatibility; tweak bitrate if needed.
#clip.write_videofile(
    "matrix_rain_4k.mp4",
    fps=FPS,
    codec="libx264",
    bitrate="12M",
    audio=False,
    preset="medium",
    threads=4
#)





