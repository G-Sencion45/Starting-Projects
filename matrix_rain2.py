import pygame, random, sys

# ----------------- Tunables -----------------
WIDTH, HEIGHT = 1920, 1080
FONT_NAME     = "Consolas"
FONT_SIZE     = 20
COL_SPACING   = 15              # horizontal spacing between columns (px)
SPEED         = 0.5            # fall speed in "rows" per frame (lower = slower)
TRAIL_LENGTH  = 45              # how many characters long each column looks
RESET_CHANCE  = 0.02            # random reset chance while on-screen
FPS           = 60
# --------------------------------------------

pygame.init()
pygame.display.set_caption("Matrix Rain")
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock  = pygame.time.Clock()

font = pygame.font.SysFont(FONT_NAME, FONT_SIZE)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)

# Set up columns and their vertical positions (floats for smooth speed)
columns = WIDTH // COL_SPACING
drops   = [random.uniform(-HEIGHT // FONT_SIZE, 0) for _ in range(columns)]  # start above screen

# Precompute a simple fade from head to tail
def faded_green(step, total):
    # step = 0 is head (bright), total-1 is far tail (dark)
    # clamp so it never gets completely black
    brightness = max(50, int(255 * (1.0 - step / max(1, total))))
    return (0, brightness, 0)

running = True
while running:
    dt = clock.tick(FPS)  # keep a stable frame rate

    # --- events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # --- update ---
    # fill background with slight transparency for a motion trail effect
    # (draw a translucent rect over the whole screen)
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 40))  # 0..255 alpha (higher = stronger fade)
    screen.blit(overlay, (0, 0))

    col_w = COL_SPACING
    row_h = FONT_SIZE

    for i in range(columns):
        # advance the head of the column
        drops[i] += SPEED

        # if the head goes off screen or randomly, reset above the top
        if (drops[i] * row_h > HEIGHT) or (random.random() < RESET_CHANCE):
            drops[i] = random.uniform(-TRAIL_LENGTH, 0)

        # draw head + trail
        head_row = int(drops[i])
        for j in range(TRAIL_LENGTH):
            y = (head_row - j) * row_h
            if y < -row_h or y >= HEIGHT:
                continue

            # brighter color for the head; fade down the tail
            color = GREEN if j == 0 else faded_green(j, TRAIL_LENGTH)

            # random printable ASCII character
            ch = chr(random.randint(33, 126))
            glyph = font.render(ch, True, color)
            screen.blit(glyph, (i * col_w, y))

    pygame.display.flip()

pygame.quit()
sys.exit()



