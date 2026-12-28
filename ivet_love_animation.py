"""A Little World For Ivet.

Run:      python ivet_little_world.py      (needs: pip install pygame)
Controls: click / SPACE  open the letter, then send hearts
          click garden   plant a rose
          click puff     blow a dandelion
          click heart    read the poem
          R              read the letter again
          M              music on / off
          ESC            close
"""

import math
import os
import random
import struct
import wave

import pygame

pygame.mixer.pre_init(44100, -16, 1, 1024)
pygame.init()

# ---------------- WINDOW ----------------
WIDTH, HEIGHT = 1100, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("A Little World For Ivet")
clock = pygame.time.Clock()
FPS = 60

# ---------------- COLOURS ----------------
WHITE = (255, 245, 250)
PINK = (255, 105, 180)
ROSE = (255, 75, 140)
LIGHT_PINK = (255, 190, 220)
LAVENDER = (200, 170, 255)
GOLD = (255, 220, 160)
CREAM = (255, 240, 228)
INK = (70, 35, 60)

# ---------------- FONTS ----------------
title_font = pygame.font.SysFont("georgia", 46, italic=True)
love_font = pygame.font.Font(None, 205)    # built in, so it looks the same everywhere
message_font = pygame.font.SysFont("georgia", 30, italic=True)
small_font = pygame.font.SysFont("georgia", 21, italic=True)

# Short notes that pop up when she clicks. Add your own inside jokes here!
LOVE_NOTES = [
    "I love you", "you're my sunshine", "my favourite person",
    "your smile = my home", "cutie", "I choose you, always",
    "sending a hug", "you + me", "my happy place",
    "a rose for you", "forever yours",
]

# The messages that take turns under the big "I love you"
MESSAGES = [
    "You make my world brighter every day.",
    "Every moment is more beautiful with you.",
    "You are my favourite part of every day.",
    "If I had one wish, it would be more time with you.",
    "Every flower here bloomed just for you.",
    "In a garden of a thousand roses, I'd still pick you.",
    "I love you, Ivet. Today, tomorrow, always.",
]


# The poem that appears when she taps the beating heart
POEM = [
    "Ivet,",
    "",
    "If every thought of you became a rose,",
    "I'd run out of earth to plant them in.",
    "The moon would ask me who I'm smiling at,",
    "and I would say your name, and say again:",
    "",
    "you are the soft part of my longest day,",
    "the light I leave on, and the way back home.",
    "",
    "I love you.",
]


# ---------------- MUSIC (a soft music box) ----------------
def create_music(filename):
    rate = 44100
    beat = 0.45
    melody = [
        523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.00, 698.46,
        523.25, 659.25, 783.99, 1046.50, 880.00, 783.99, 659.25, 523.25,
    ]
    total = int(rate * beat * len(melody))
    mix = [0.0] * total

    for n, note in enumerate(melody):
        start = int(n * beat * rate)
        for i in range(int(rate * 1.4)):           # each note rings on
            t = i / rate
            env = min(1, t * 200) * math.exp(-3.2 * t)
            s = (math.sin(2 * math.pi * note * t) * 0.16
                 + math.sin(2 * math.pi * note * 2 * t) * 0.04
                 + math.sin(2 * math.pi * note * 0.25 * t) * 0.06)
            mix[(start + i) % total] += s * env    # wraps: seamless loop

    with wave.open(filename, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(rate)
        f.writeframes(b"".join(
            struct.pack("<h", int(32767 * max(-1, min(1, s)))) for s in mix))


# Put your copy of the song next to this file, named dandelions.mp3
# (or .ogg / .wav). Without it, the music box tune plays instead.
HERE = os.path.dirname(os.path.abspath(__file__))


def start_music():
    songs = [os.path.join(HERE, "dandelions" + ext) for ext in (".mp3", ".ogg", ".wav")]
    for song in songs + [os.path.join(HERE, "ivet_music_box.wav")]:
        try:
            if song.endswith("ivet_music_box.wav") and not os.path.exists(song):
                create_music(song)
            if not os.path.exists(song):
                continue
            pygame.mixer.music.load(song)
            pygame.mixer.music.set_volume(0.5)
            pygame.mixer.music.play(-1)
            print("Playing:", os.path.basename(song))
            return True
        except (pygame.error, OSError) as error:
            print("Could not play", os.path.basename(song), "-", error)
    return False


music_on = start_music()


# ---------------- PRE-DRAWN PICTURES ----------------
def heart_points(cx, cy, size, count=60):
    pts = []
    for i in range(count):
        t = i * 2 * math.pi / count
        hx = 16 * math.sin(t) ** 3
        hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
              - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + hx * size / 16, cy - hy * size / 16))
    return pts


heart_cache = {}


def draw_heart(x, y, size, color, alpha=255, surface=None):
    size = max(2, int(size))
    key = (size, color)
    if key not in heart_cache:
        side = size * 2 + 6
        big = pygame.Surface((side * 4, side * 4), pygame.SRCALPHA)
        big.fill((*color, 0))
        pygame.draw.polygon(big, color, heart_points(side * 2, side * 2, size * 4))
        heart_cache[key] = pygame.transform.smoothscale(big, (side, side))
    img = heart_cache[key]
    img.set_alpha(alpha)
    (surface or screen).blit(img, img.get_rect(center=(int(x), int(y))))


def make_glow(radius, color):
    glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
    for r in range(radius, 0, -4):
        pygame.draw.circle(glow, (*color, int(70 * (1 - r / radius) ** 1.5)),
                           (radius, radius), r)
    return glow


def blit_center(img, x, y):
    screen.blit(img, img.get_rect(center=(int(x), int(y))))


purple_glow = make_glow(330, (140, 60, 200))
pink_glow = make_glow(360, (220, 60, 140))
moon_glow = make_glow(130, (255, 225, 170))
firefly_glow = make_glow(14, (255, 230, 140))

background = pygame.Surface((WIDTH, HEIGHT))
for y in range(HEIGHT):
    r = y / HEIGHT
    pygame.draw.line(background, (int(14 + r * 50), int(8 + r * 14),
                                  int(40 + r * 55)), (0, y), (WIDTH, y))


def draw_text(text, font, color, x, y, alpha=255):
    alpha = max(0, min(255, int(alpha)))
    shadow = font.render(text, True, (20, 5, 30))
    shadow.set_alpha(alpha // 2)
    blit_center(shadow, x + 2, y + 3)
    img = font.render(text, True, color)
    img.set_alpha(alpha)
    blit_center(img, x, y)


# ---------------- SKY ----------------
stars = [[random.randint(0, WIDTH), random.randint(0, 540),
          random.random() * 6, random.choice([1, 1, 2])] for _ in range(150)]
fireflies = [[random.randint(0, WIDTH), random.randint(420, 660),
              random.random() * 6] for _ in range(18)]
floaters = [[random.randint(0, WIDTH), random.randint(0, HEIGHT),
             random.uniform(0.3, 1.0), random.randint(5, 13),
             random.random() * 6] for _ in range(12)]
shooting = []


def draw_sky(t):
    screen.blit(background, (0, 0))
    blit_center(purple_glow, 170, 170)
    blit_center(pink_glow, 930, 520)

    for x, y, phase, size in stars:
        b = int(150 + 105 * abs(math.sin(t * 1.5 + phase)))
        pygame.draw.circle(screen, (b, b, b), (x, y), size)

    if random.random() < 0.006:
        shooting.append([random.randint(0, 800), random.randint(0, 200), 60])
    for s in shooting[:]:
        pygame.draw.line(screen, WHITE, (s[0], s[1]),
                         (s[0] - s[2], s[1] - s[2] * 0.4), 2)
        s[0] += 11
        s[1] += 4.4
        s[2] -= 1
        if s[2] <= 0:
            shooting.remove(s)

    # sleepy moon
    mx, my = 1040, 62
    blit_center(moon_glow, mx, my)
    pygame.draw.circle(screen, (255, 235, 190), (mx, my), 48)
    for side in (-1, 1):
        pygame.draw.arc(screen, INK, (mx + side * 18 - 9, my - 12, 18, 14),
                        math.pi, 2 * math.pi, 3)
        pygame.draw.ellipse(screen, (255, 170, 170),
                            (mx + side * 28 - 7, my + 6, 14, 8))
    pygame.draw.arc(screen, INK, (mx - 9, my + 4, 18, 16),
                    math.pi, 2 * math.pi, 3)

    for h in floaters:
        draw_heart(h[0] + math.sin(t + h[4]) * 14, h[1], h[3], PINK, 110)
        h[1] -= h[2]
        if h[1] < -20:
            h[0], h[1] = random.randint(0, WIDTH), HEIGHT + 20


def make_lantern(w, h):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h):
        k = y / h
        half = w / 2 * (0.7 + 0.3 * math.sin(min(1, k * 1.5) * math.pi / 2)
                        - 0.25 * max(0, k - 0.6))
        pygame.draw.line(s, (255, int(140 + 90 * k), int(90 + 50 * k), 225),
                         (w / 2 - half, y), (w / 2 + half, y))
    pygame.draw.ellipse(s, (255, 250, 200), (w * 0.28, h * 0.72, w * 0.44, h * 0.22))
    return s


lantern_glow = make_glow(46, (255, 160, 80))
lantern_art = [make_lantern(w, int(w * 1.3)) for w in (14, 20, 28)]
lanterns = [[x, random.uniform(0, HEIGHT), random.uniform(0.2, 0.5), i % 3]
            for i, x in enumerate((60, 130, 215, 320, 780, 885, 975, 1050))]


def draw_lanterns(t):
    for n in lanterns:
        x = n[0] + math.sin(t * 0.6 + n[0]) * 14
        blit_center(lantern_glow, x, n[1])
        blit_center(lantern_art[n[3]], x, n[1])
        n[1] -= n[2]
        if n[1] < -50:
            n[1] = HEIGHT + 50


def draw_ground(t):
    pygame.draw.ellipse(screen, (52, 30, 82), (-300, 610, 1000, 260))
    pygame.draw.ellipse(screen, (66, 36, 92), (400, 625, 1100, 250))
    for x, y, phase in fireflies:
        fx = x + math.sin(t * 0.7 + phase) * 30
        fy = y + math.cos(t * 0.9 + phase * 2) * 18
        blit_center(firefly_glow, fx, fy)
        pygame.draw.circle(screen, (255, 240, 170), (int(fx), int(fy)), 2)


# ---------------- THE GARDEN ----------------
LEAF, STEM = (70, 150, 100), (55, 115, 85)


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def make_flower(kind, color):
    s = pygame.Surface((80, 80), pygame.SRCALPHA)
    c = 40

    def ring(n, dist, radius, col, turn=0.0):
        for i in range(n):
            a = turn + i * math.tau / n
            pygame.draw.circle(s, col, (int(c + math.cos(a) * dist),
                                        int(c + math.sin(a) * dist)), radius)

    if kind == "rose":
        for side in (-1, 1):                                  # leaves
            pygame.draw.ellipse(s, LEAF, (c + side * 24 - 15, c + 10, 30, 16))
        ring(6, 19, 15, shade(color, 0.75))
        ring(5, 12, 14, color, 0.6)
        pygame.draw.circle(s, shade(color, 0.85), (c, c), 17)
        for i, r in enumerate((17, 12, 8, 4)):                # swirl of petals
            start = i * 2.1
            pygame.draw.arc(s, shade(color, 1.35), (c - r, c - r, r * 2, r * 2),
                            start, start + 4.2, 2)
    elif kind == "tulip":
        pygame.draw.ellipse(s, color, (c - 18, c - 14, 36, 40))
        for dx in (-18, 0, 18):
            pygame.draw.polygon(s, shade(color, 1.15 if dx == 0 else 1),
                                [(c + dx - 9, c + 4), (c + dx, c - 28),
                                 (c + dx + 9, c + 4)])
    elif kind == "daisy":
        ring(10, 20, 9, color)
        pygame.draw.circle(s, (255, 205, 80), (c, c), 13)
    else:                                                     # blossom
        ring(5, 15, 14, color, -math.pi / 2)
        ring(5, 6, 4, shade(color, 0.8))
        pygame.draw.circle(s, GOLD, (c, c), 6)
    return s


ROSE_COLORS = [(215, 30, 80), (245, 80, 130), (255, 150, 185), (255, 225, 232)]
flower_art = [make_flower("rose", c) for c in ROSE_COLORS]
ROSE_KINDS = len(flower_art)
flower_art += [make_flower("tulip", (255, 120, 150)), make_flower("tulip", (190, 140, 255)),
               make_flower("daisy", (255, 248, 240)), make_flower("blossom", (255, 185, 215)),
               make_flower("blossom", (170, 185, 255))]

scaled_cache = {}


def draw_bloom(art, x, y, size):
    size = int(size)
    if size < 4:
        return
    if (art, size) not in scaled_cache:
        scaled_cache[art, size] = pygame.transform.smoothscale(flower_art[art], (size, size))
    blit_center(scaled_cache[art, size], x, y)


def new_flower(x, base, height, size, art, delay):
    return {"x": x, "base": base, "h": height, "size": size, "art": art,
            "delay": delay, "phase": random.random() * 6}


def make_row(count, base, heights, sizes, rose_chance, lo=0, hi=WIDTH):
    row = []
    for i in range(count):
        x = lo + (i + random.random()) * (hi - lo) / count
        if random.random() < rose_chance:
            art = random.randrange(ROSE_KINDS)
        else:
            art = random.randrange(ROSE_KINDS, len(flower_art))
        row.append(new_flower(x, base + random.randint(-8, 8), random.randint(*heights),
                              random.randint(*sizes), art, random.uniform(0, 3)))
    return row


back_row = make_row(48, 655, (20, 70), (22, 34), 0.4)
front_row = (make_row(16, 710, (40, 135), (44, 66), 0.75, 0, 370)
             + make_row(16, 710, (40, 135), (44, 66), 0.75, 730, WIDTH)
             + make_row(16, 712, (8, 26), (26, 38), 0.5, 370, 730))
planted = []

# rose arch over the two friends: (x, y, flower, size, delay)
arch = []
for i in range(39):
    a = math.pi * i / 38
    arch.append((550 - math.cos(a) * 185 + random.randint(-5, 5),
                 655 - math.sin(a) * 235 + random.randint(-5, 5),
                 random.randrange(ROSE_KINDS), random.randint(30, 46),
                 1.5 + min(i, 38 - i) * 0.22))


def grow(age, delay):
    g = max(0, min(1, (age - delay) / 1.8))
    return 1 - (1 - g) ** 3


def draw_flowers(row, t, age):
    for f in row:
        g = grow(age, f["delay"])
        if g <= 0:
            continue
        sway = math.sin(t * 1.3 + f["phase"]) * 5
        x, base = f["x"], f["base"]
        top = (x + sway * g, base - f["h"] * g)
        pygame.draw.lines(screen, STEM, False,
                          [(x, base), (x + sway * 0.3, base - f["h"] * g * 0.5), top], 3)
        pygame.draw.ellipse(screen, LEAF, (x + sway * 0.3, base - f["h"] * g * 0.5 - 4,
                                           14 * g, 8 * g))
        draw_bloom(f["art"], top[0], top[1], f["size"] * g)


def draw_arch(t, age):
    for i, (x, y, art, size, delay) in enumerate(arch):
        g = grow(age, delay)
        if g > 0:
            draw_bloom(art, x, y, size * g * (1 + 0.04 * math.sin(t * 2 + i)))


def plant_rose(x, y, t):
    base = max(y + 50, 600)
    planted.append(new_flower(x, base, base - max(y, 540), random.randint(46, 60),
                              random.randrange(ROSE_KINDS), t))
    del planted[:-40]


# falling rose petals
petal_art = []
for col in ROSE_COLORS[:3]:
    p = pygame.Surface((16, 11), pygame.SRCALPHA)
    pygame.draw.ellipse(p, col, p.get_rect())
    pygame.draw.arc(p, shade(col, 1.3), (2, 2, 12, 7), 0.3, 2.8, 1)
    petal_art.append(p)
petals = [[random.randint(0, WIDTH), random.randint(-HEIGHT, 0),
           random.uniform(0.7, 1.7), random.random() * 6, random.choice(petal_art)]
          for _ in range(22)]


def draw_petals(t):
    for p in petals:
        p[0] += math.sin(t * 1.4 + p[3]) * 0.9
        p[1] += p[2]
        blit_center(pygame.transform.rotate(p[4], math.sin(t * 2 + p[3]) * 60), p[0], p[1])
        if p[1] > HEIGHT + 10:
            p[0], p[1] = random.randint(0, WIDTH), -10


# ---------------- DANDELIONS ----------------
def make_seed():
    s = pygame.Surface((22, 30), pygame.SRCALPHA)
    for k in range(-4, 5):
        a = -math.pi / 2 + k * 0.33
        end = (11 + math.cos(a) * 10, 12 + math.sin(a) * 10)
        pygame.draw.aaline(s, (255, 250, 240), (11, 12), end)
    pygame.draw.aaline(s, (230, 215, 190), (11, 12), (11, 27))
    pygame.draw.circle(s, (190, 150, 110), (11, 27), 2)
    return s


def make_puff():
    s = pygame.Surface((76, 76), pygame.SRCALPHA)
    rng = random.Random(7)
    for i in range(70):
        a = i * 2.4
        d = 33 * math.sqrt((i + 1) / 70)
        x, y = 38 + math.cos(a) * d, 38 + math.sin(a) * d
        pygame.draw.aaline(s, (210, 200, 225), (38, 38), (x, y))
        pygame.draw.circle(s, WHITE, (int(x), int(y)), rng.choice([2, 2, 3]))
    pygame.draw.circle(s, (210, 180, 130), (38, 38), 5)
    return s


seed_art = make_seed()
puff_art = make_puff()
dandelions = [(45, 140), (150, 175), (285, 150), (815, 160), (950, 180), (1055, 135)]
seeds = []


def blow_seeds(x, y, count):
    for _ in range(count):
        seeds.append([x + random.uniform(-25, 25), y + random.uniform(-25, 25),
                      random.uniform(0.2, 1.1), random.uniform(-1.3, -0.3),
                      random.random() * 6])
    del seeds[:-120]


def draw_dandelions(t, age):
    g = grow(age, 2)
    if g <= 0:
        return
    for i, (x, h) in enumerate(dandelions):
        sway = math.sin(t * 1.1 + i) * 7
        top = (x + sway, HEIGHT - h * g)
        pygame.draw.line(screen, (120, 170, 120), (x, HEIGHT), top, 3)
        blit_center(pygame.transform.smoothscale(puff_art, (int(76 * g) + 1,) * 2), *top)
        if g > 0.95 and random.random() < 0.012:
            blow_seeds(top[0], top[1], 1)


def draw_seeds(t):
    for p in seeds[:]:
        p[0] += p[2] + math.sin(t * 1.7 + p[4]) * 0.5
        p[1] += p[3] + math.cos(t * 2 + p[4]) * 0.3
        blit_center(seed_art, p[0], p[1])
        if p[1] < -30 or p[0] > WIDTH + 30:
            seeds.remove(p)


# ---------------- BUNNY AND BEAR ----------------
K = 3                       # draw big, then shrink, for smooth edges
buddy_cache = {}


def make_buddy(kind, face):
    s = pygame.Surface((130 * K, 210 * K), pygame.SRCALPHA)
    fur = (255, 244, 248) if kind == "bunny" else (205, 150, 120)
    inner = (255, 170, 200) if kind == "bunny" else (240, 200, 175)
    s.fill((*fur, 0))
    cx, cy = 65, 115

    def box(x, y, w, h):
        return ((cx + x) * K, (cy + y) * K, w * K, h * K)

    def oval(col, x, y, w, h):
        pygame.draw.ellipse(s, col, box(x, y, w, h))

    def dot(col, x, y, r):
        oval(col, x - r, y - r, r * 2, r * 2)

    def arc(x, y, w, h, a, b, width=3):
        pygame.draw.arc(s, INK, box(x, y, w, h), a, b, width * K)

    for side in (-1, 1):
        if kind == "bunny":
            oval(fur, side * 20 - 13, -108, 26, 76)
            oval(inner, side * 20 - 6, -98, 12, 54)
        else:
            dot(fur, side * 33, -42, 18)
            dot(inner, side * 33, -42, 9)

    oval(fur, -36, 18, 72, 68)                                   # body
    oval(inner, -20, 38, 40, 40)                                 # tummy
    for side in (-1, 1):
        oval(fur, side * 24 - 18, 70, 36, 22)                    # feet
    oval(fur, -48, -50, 96, 84)                                  # head

    for side in (-1, 1):
        ex, ey = side * 19, -12
        if face == "happy":
            arc(ex - 8, ey - 5, 16, 14, 0, math.pi)
        elif face == "blink":
            pygame.draw.line(s, INK, ((cx + ex - 6) * K, (cy + ey) * K),
                             ((cx + ex + 6) * K, (cy + ey) * K), 3 * K)
        else:
            dot(INK, ex, ey, 8)
            dot(WHITE, ex + 3, ey - 3, 3)
            dot(WHITE, ex - 2, ey + 3, 1)
        oval((255, 145, 175), side * 31 - 11, 0, 22, 12)         # blush
        arc((side - 1) * 5, 1, 11, 10, math.pi, 2 * math.pi, 2)  # mouth
    dot(ROSE, 0, 1, 4)                                           # nose

    if kind == "bunny":                                          # flower crown
        for n, col in enumerate((LAVENDER, PINK, (255, 250, 240), ROSE, GOLD)):
            x, y = -30 + n * 15, -45 + abs(n - 2) * 3
            for q in range(5):
                a = q * math.tau / 5
                dot(col, x + math.cos(a) * 5, y + math.sin(a) * 5, 5)
            dot((255, 205, 80), x, y, 3)
    else:                                                        # bow tie
        for side in (-1, 1):
            pygame.draw.polygon(s, ROSE, [((cx + x) * K, (cy + y) * K) for x, y in
                                          ((0, 35), (side * 22, 25), (side * 22, 46))])
        dot((215, 30, 90), 0, 35, 6)
    return pygame.transform.smoothscale(s, (130, 210))


def draw_buddy(x, y, kind, t, happy):
    y += math.sin(t * 3 + (0 if kind == "bunny" else 1.6)) * 4
    face = "happy" if happy else "blink" if (t % 4) < 0.15 else "open"
    if (kind, face) not in buddy_cache:
        buddy_cache[kind, face] = make_buddy(kind, face)
    screen.blit(buddy_cache[kind, face], (int(x) - 65, int(y) - 115))


# ---------------- HEARTS THAT SPELL "I LOVE YOU" ----------------
def make_targets(text, cy):
    img = love_font.render(text, True, WHITE)
    mask = pygame.mask.from_surface(img)
    left = WIDTH // 2 - img.get_width() // 2
    top = cy - img.get_height() // 2
    return [(left + x, top + y)
            for y in range(0, img.get_height(), 7)
            for x in range(0, img.get_width(), 7)
            if mask.get_at((x, y))]


targets = make_targets("I  LOVE  YOU", 185)
dots = []


def reset_dots():
    dots.clear()
    for tx, ty in targets:
        a = random.random() * math.tau
        dots.append([WIDTH / 2 + math.cos(a) * 800, HEIGHT / 2 + math.sin(a) * 800,
                     tx, ty, random.uniform(0, 1.6),
                     random.choice([ROSE, PINK, LIGHT_PINK])])


word_glow = pygame.transform.smoothscale(make_glow(200, (255, 70, 150)), (1100, 300))


def draw_word_hearts(age):
    word_glow.set_alpha(int(255 * max(0, min(1, (age - 1.5) / 2))))
    blit_center(word_glow, WIDTH // 2, 185)
    for d in dots:
        if age < d[4]:
            continue
        d[0] += (d[2] - d[0]) * 0.05
        d[1] += (d[3] - d[1]) * 0.05
        beat = 1 if math.sin(age * 4 - d[2] * 0.012) > 0.9 else 0
        draw_heart(d[0], d[1], 4 + beat, d[5])
    if age > 3:
        for i in range(7):
            phase = age * 0.8 + i * 0.37
            tx, ty = targets[(int(phase) * 131 + i * 97) % len(targets)]
            r = math.sin(phase % 1 * math.pi) * 9
            pygame.draw.line(screen, WHITE, (tx - r, ty), (tx + r, ty), 2)
            pygame.draw.line(screen, WHITE, (tx, ty - r), (tx, ty + r), 2)


# ---------------- THE LOVE LETTER ----------------
def draw_envelope(t):
    cx, cy = WIDTH // 2, 350 + math.sin(t * 2) * 10
    rect = pygame.Rect(0, 0, 340, 220)
    rect.center = (cx, int(cy))
    blit_center(pink_glow, cx, cy)
    pygame.draw.rect(screen, CREAM, rect, border_radius=14)
    for corner in (rect.bottomleft, rect.bottomright):
        pygame.draw.line(screen, (230, 190, 190), corner, (cx, rect.centery), 3)
    pygame.draw.polygon(screen, (255, 222, 218),
                        [rect.topleft, rect.topright, (cx, rect.centery + 15)])
    pygame.draw.lines(screen, (230, 170, 180), False,
                      [rect.topleft, (cx, rect.centery + 15), rect.topright], 3)
    draw_heart(cx, rect.centery + 14, 30 + 3 * math.sin(t * 5), ROSE)

    draw_text("Ivet, you've got a letter...", title_font, WHITE, cx, 150)
    draw_text("tap to open it", message_font, LIGHT_PINK, cx, 540,
              150 + 105 * math.sin(t * 3))


# ---------------- THE POEM ----------------
def draw_poem(fade):
    card = pygame.Surface((600, 520), pygame.SRCALPHA)
    box = card.get_rect()
    pygame.draw.rect(card, CREAM, box, border_radius=26)
    pygame.draw.rect(card, PINK, box.inflate(-18, -18), 2, border_radius=20)
    y = 62
    for line in POEM:
        if line:
            text = message_font.render(line, True, INK)
            card.blit(text, text.get_rect(center=(300, y)))
        y += 38 if line else 18
    for x, cy in ((34, 34), (566, 34), (34, 486), (566, 486)):
        card.blit(flower_art[0], flower_art[0].get_rect(center=(x, cy)))
    draw_heart(300, 476, 16, ROSE, surface=card)
    card.set_alpha(int(255 * max(0, min(1, fade))))
    blit_center(card, WIDTH // 2, HEIGHT // 2)


# ---------------- CLICK SURPRISES ----------------
bursts, notes = [], []


def send_love(x, y):
    for _ in range(22):
        a, v = random.random() * math.tau, random.uniform(2, 7)
        bursts.append([x, y, math.cos(a) * v, math.sin(a) * v - 2, 255,
                       random.randint(5, 12), random.choice([ROSE, PINK, GOLD, LAVENDER])])
    half = small_font.size(max(LOVE_NOTES, key=len))[0] // 2 + 10
    notes.append([max(half, min(WIDTH - half, x)), max(40, y - 20), 255,
                  random.choice(LOVE_NOTES)])


def draw_bursts():
    for p in bursts[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[3] += 0.15
        p[4] -= 4
        if p[4] <= 0:
            bursts.remove(p)
        else:
            draw_heart(p[0], p[1], p[5], p[6], p[4])
    for n in notes[:]:
        n[1] -= 1
        n[2] -= 2.5
        if n[2] <= 0:
            notes.remove(n)
        else:
            draw_text(n[3], small_font, GOLD, n[0], n[1], n[2])


# ---------------- MAIN LOOP ----------------
def main():
    global music_on
    opened_at = None
    poem_at = None
    start = pygame.time.get_ticks()
    running = True

    while running:
        clock.tick(FPS)
        t = (pygame.time.get_ticks() - start) / 1000

        for event in pygame.event.get():
            tap = None
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                tap = event.pos
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    tap = (random.randint(200, 900), random.randint(250, 500))
                elif event.key == pygame.K_r:
                    opened_at = None
                    poem_at = None
                    planted.clear()
                    seeds.clear()
                elif event.key == pygame.K_m:
                    music_on = not music_on
                    if music_on:
                        pygame.mixer.music.unpause()
                    else:
                        pygame.mixer.music.pause()
            if tap:
                if opened_at is None:
                    opened_at = t
                    reset_dots()
                    send_love(WIDTH // 2, 350)
                elif poem_at is not None:            # any tap closes the poem
                    poem_at = None
                elif t - opened_at > 7 and math.dist(tap, (WIDTH // 2, 525)) < 55:
                    poem_at = t
                else:
                    send_love(*tap)
                    for x, h in dandelions:          # make a wish!
                        if math.dist(tap, (x, HEIGHT - h)) < 45:
                            blow_seeds(x, HEIGHT - h, 30)
                    if tap[1] > 500 and not any(
                            math.dist(tap, (x, HEIGHT - h)) < 45 for x, h in dandelions):
                        plant_rose(tap[0], tap[1], t)

        draw_sky(t)

        if opened_at is None:
            draw_ground(t)
            draw_envelope(t)
        else:
            age = t - opened_at
            draw_lanterns(t)
            draw_word_hearts(age)
            draw_ground(t)
            draw_flowers(back_row, t, age)
            draw_arch(t, age)

            # the two friends hop towards each other
            walk = min(1, max(0, (age - 1) / 6))
            walk = walk * walk * (3 - 2 * walk)
            together = walk >= 1
            hop = 0 if together else abs(math.sin(age * 7)) * 18 * (0 < walk)
            draw_buddy(110 + 365 * walk, 565 - hop, "bunny", t, together)
            draw_buddy(990 - 365 * walk, 565 - hop, "bear", t, together)

            if together:
                beat = 34 + 5 * max(0, math.sin(t * 5))
                draw_heart(WIDTH // 2, 525 + math.sin(t * 2) * 6, beat, ROSE)

            draw_flowers(front_row, t, age)
            draw_flowers(planted, t, t)
            draw_dandelions(t, age)
            draw_seeds(t)
            draw_petals(t)

            if age > 3:
                draw_text("my dearest IVET", title_font, GOLD,
                          WIDTH // 2, 300, (age - 3) * 120)
            if age > 6:
                slot = (age - 6) % 4.5
                msg = MESSAGES[int((age - 6) // 4.5) % len(MESSAGES)]
                wide = message_font.size(msg)[0] + 60
                ribbon = pygame.Surface((wide, 50), pygame.SRCALPHA)
                pygame.draw.rect(ribbon, (60, 20, 70, 160), ribbon.get_rect(),
                                 border_radius=25)
                ribbon.set_alpha(int(max(0, min(255, min(slot, 4.5 - slot) * 320))))
                blit_center(ribbon, WIDTH // 2, 380)
                draw_text(msg, message_font, WHITE, WIDTH // 2, 380,
                          min(slot, 4.5 - slot) * 320)
            if age > 8:
                pygame.draw.rect(screen, (45, 20, 62), (370, 668, 360, 28), border_radius=14)
                draw_text(("tap our heart for a poem" if int(t / 4) % 2 == 0
                           else "click the garden to plant a rose"), small_font,
                          WHITE, WIDTH // 2, 682, 190)

        draw_bursts()
        if poem_at is not None:
            draw_poem((t - poem_at) * 2)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()