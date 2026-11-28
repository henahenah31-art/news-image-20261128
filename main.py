# The World Today: 28 November 2026
# A pure-stdlib program that draws one 1024x1024 PNG summing up the
# world's news of Saturday 28 November 2026: 8 main stories plus
# 30 more in brief, with a markets strip at the bottom.
# Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
# No network, no randomness, no timestamps: every run writes the
# same bytes. Only the Python standard library is used.

import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (251, 248, 241)
INK = (17, 17, 17)
NAVY = (11, 31, 58)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
TEAL = (0, 110, 110)
GOLD = (176, 124, 0)
GREY = (90, 90, 90)
LIGHT = (238, 234, 226)
RULE = (200, 194, 182)

# 5x7 bitmap font, drawn from scratch for this entry.
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def rect(self, x, y, w, h, color):
        r, g, b = color
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes((r, g, b)) * (x1 - x0)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.px[base:base + len(row)] = row

    def text_width(self, text, scale):
        return len(text) * 6 * scale

    def text(self, x, y, text, scale, color):
        text = text.upper()
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 6 * scale
                continue
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale

    def text_centered(self, y, text, scale, color):
        w = self.text_width(text, scale)
        self.text((self.w - w) // 2, y, text, scale, color)

    def wrap(self, text, max_width, scale):
        words = text.upper().split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if self.text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        base = y * stride
        raw += canvas.px[base:base + stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


MAINS = [
    ("KUNAR - AFGHANISTAN", "SCHOOL BLAST KILLS 10 CHILDREN",
     "Explosion at a mining depot beside a school in Asadabad kills 10, "
     "most of them students, and wounds about 110. Officials blame "
     "carelessness at the depot.",
     RED),
    ("UKRAINE - DRONE WAR", "RUSSIA CLAIMS 1,246 DRONES DOWNED",
     "Moscow says it shot down a record 1,246 Ukrainian drones overnight. "
     "Kyiv offers a Black Sea ceasefire; nine civilians are killed "
     "in Ukraine.",
     NAVY),
    ("TAIPEI - TAIWAN", "TAIWAN VOTES AS CHINA SENDS JETS",
     "Opposition KMT holds Taipei and New Taipei in local elections; the "
     "ruling DPP nearly doubles its seats. China flies 33 warplanes "
     "nearby.",
     TEAL),
    ("MADRID - SPAIN", "SPAIN VOTES SUNDAY, RIGHT AHEAD",
     "Snap general election on Sunday as polls put the conservative PP "
     "and far-right Vox near a majority after eight years of Sanchez.",
     GOLD),
    ("MELBOURNE - AUSTRALIA", "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Liberal Jess Wilson is set to become Victoria's first woman elected "
     "premier as the Coalition ends 12 years of Labor rule in a landslide.",
     RED),
    ("GULF OF OMAN - IRAN", "US DISABLES SHIP IN IRAN BLOCKADE",
     "US forces disable the Palau-flagged Pacific Archer after warnings. "
     "Iran says it downed a drone over Hormuz; the US denies a strike "
     "on its carrier.",
     NAVY),
    ("GAZA CITY - GAZA", "ISRAELI STRIKE KILLS TWO MSF GUARDS",
     "Two Medecins Sans Frontieres guards die outside a Gaza City clinic. "
     "Israel says they were Hamas members; MSF rejects the claim.",
     TEAL),
    ("MYANMAR - CIVIL WAR", "WEDDING VENUE AIRSTRIKE KILLS 20",
     "An airstrike hits a wedding in a conflict area of Myanmar, killing "
     "about 20 people including children, witnesses and a rights "
     "group say.",
     GOLD),
]

BRIEFS = [
    "HOUTHIS, SAUDIS TRADE ATTACKS: RIYADH MISSILE DOWNED, SANAA HIT",
    "ITALY: IRANIAN DRONE KILLED TWO ITALIANS IN KUWAIT ATTACK",
    "ZELENSKY CALLS TRUMP-PUTIN FRIENDSHIP 'STRANGE'",
    "EU LEADERS FAIL TO AGREE 2028-2034 BUDGET; UKRAINE AID STUCK",
    "GERMANY PASSES RECORD 556 BN EURO BUDGET FOR 2027",
    "UK ENERGY BILLS TO RISE 26% IN JANUARY ON GAS SURGE",
    "NORSE ATLANTIC FILES FOR BANKRUPTCY AS FUEL COSTS SOAR",
    "WALL ST REBOUNDS: S AND P +1.6%; BLACK FRIDAY ONLINE $13.1 BN",
    "BRENT CRUDE NEAR $91 AS HOUTHI ATTACKS TIGHTEN SUPPLY",
    "BAGHDAD MOVES TO CONTROL KURDISH OIL AND BORDERS",
    "UGANDA STARTS AFRICA'S FIRST MRNA EBOLA VACCINE TRIAL",
    "WHO: MEASLES PROGRESS STALLED; US LOSES ELIMINATION STATUS",
    "KENYA CULT LEADER GUILTY OVER 123 MORE FOLLOWERS' DEATHS",
    "UN WARNS HUNGER WILL DEEPEN IN 16 COUNTRIES",
    "STUDENT PROTESTS TURN VIOLENT IN TIRANA, ALBANIA",
    "CANADA TOP COURT UPHOLDS QUEBEC RELIGIOUS SYMBOLS BAN",
    "DENISOVAN REMAINS FOUND IN SOUTHERN CHINA",
    "US STORMS CUT POWER TO 700,000; MACY PARADE HELD SATURDAY",
    "UK PENSIONS DEPARTMENT CONFIRMS CYBER-ATTACK",
    "N. KOREAN HACKERS LAUNDER $6.3 BN CRYPTO HAUL, US SAYS",
    "LULA PICKS BANKER TRABUCO AS BRAZIL FINANCE MINISTER",
    "EL NINO RAINS FLOOD PERU AND ECUADOR; 34 DEAD",
    "HAMAS SAYS CHIEF'S SON SURVIVED ISRAELI STRIKE",
    "US AIR FORCE CLOUD PLATFORM REPORTEDLY HACKED",
    "MALININ SETS MEN'S SHORT PROGRAM WORLD RECORD 114.81",
    "EVENT HORIZON TELESCOPE IMAGES BLACK HOLE JET IN DETAIL",
    "NASA ESCAPADE PROBES PHOTOGRAPH EARTH EN ROUTE TO MARS",
    "ESTONIA TO CLOSE ALL RUSSIA BORDER CROSSINGS DEC 1",
    "INDIA REVIVES BILL ON SEATS AND WOMEN'S QUOTA",
    "VENEZUELA TO REPEAL LAW BARRING OPPOSITION FROM OFFICE",
]


def draw():
    c = Canvas(W, H, PAPER)

    # Header band.
    c.rect(0, 0, W, 80, NAVY)
    c.rect(0, 80, W, 4, GOLD)
    c.text(24, 18, "THE WORLD TODAY", 4, WHITE)
    date = "SATURDAY 28 NOVEMBER 2026"
    c.text(W - 24 - c.text_width(date, 2), 26, date, 2, (255, 214, 130))
    c.text(24, 56, "38 STORIES FROM AROUND THE WORLD - ONE IMAGE", 1, (200, 210, 225))

    # Eight main stories: 2 columns x 4 rows.
    card_w = 496
    card_h = 116
    gap = 12
    x0 = 12
    y0 = 96
    for i, (tag, head, body, accent) in enumerate(MAINS):
        col = i % 2
        row = i // 2
        x = x0 + col * (card_w + gap)
        y = y0 + row * (card_h + gap)
        c.rect(x, y, card_w, card_h, WHITE)
        c.rect(x, y, card_w, 2, accent)
        c.rect(x, y, 6, card_h, accent)
        c.text(x + 18, y + 12, tag, 1, accent)
        head_lines = c.wrap(head, card_w - 36, 2)
        hy = y + 30
        for line in head_lines[:2]:
            c.text(x + 18, hy, line, 2, INK)
            hy += 17
        body_lines = c.wrap(body, card_w - 36, 1)
        by = y + 68
        for line in body_lines[:4]:
            c.text(x + 18, by, line, 1, (60, 60, 60))
            by += 11

    # In-brief section.
    by0 = 96 + 4 * card_h + 3 * gap + 8
    c.rect(12, by0, 1000, 2, RULE)
    c.text(12, by0 + 12, "IN BRIEF - 30 MORE STORIES", 2, NAVY)
    c.text(W - 12 - c.text_width("28 NOVEMBER 2026", 1), by0 + 16,
           "28 NOVEMBER 2026", 1, GREY)
    rows_y = by0 + 44
    col_w = 496
    for i, brief in enumerate(BRIEFS):
        col = i // 15
        row = i % 15
        x = 12 + col * (col_w + 8)
        y = rows_y + row * 21
        c.rect(x, y + 2, 5, 5, RED)
        c.text(x + 12, y, brief, 1, INK)

    # Footer band: markets + sources.
    fy = rows_y + 15 * 21 + 10
    c.rect(0, fy, W, H - fy, NAVY)
    markets = ("MARKETS 28 NOV: S AND P 500 7,297 +1.6%  -  NASDAQ 24,130 +2.3%  -  "
               "NIKKEI 58,711 +2.1%  -  BRENT $90.84 -4.0%  -  GOLD $3,669 +3.8%")
    c.text_centered(fy + 14, markets, 1, WHITE)
    c.text_centered(fy + 34,
                    "SOURCES: BBC, REUTERS, AP, THE GUARDIAN, AL JAZEERA, FRANCE 24 - "
                    "ALL EVENTS 28 NOVEMBER 2026",
                    1, (200, 210, 225))
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    canvas = draw()
    data = png_bytes(canvas)
    with open(out_path, "wb") as f:
        f.write(data)
    sys.stdout.write("wrote %s (%d bytes, %dx%d)\n"
                     % (out_path, len(data), W, H))


if __name__ == "__main__":
    main()
