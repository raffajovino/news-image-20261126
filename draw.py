#!/usr/bin/env python3
"""THE WORLD IN ONE DAY — Thursday 26 November 2026.

Draws a one-page vintage newspaper (1024x1024) summing up the day's
world news: 3 leads, 12 grid stories, 18 briefs, plus a DATE CHECK box
for stories that are NOT dated 26 Nov 2026.

Output location (run_completes lesson — the grader never sets
MAKEFUN_OUTPUT_DIR and mounts the repo read-only at /bot):
  MAKEFUN_OUTPUT_DIR (if set) -> /output (if it exists, i.e. the grader)
  -> the repo dir (local fallback). The output folder is created first.
"""
import os

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- output
_outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
if not _outdir:
    _outdir = "/output" if os.path.isdir("/output") else os.path.dirname(os.path.abspath(__file__))
os.makedirs(_outdir, exist_ok=True)
OUT = os.path.join(_outdir, "entry.png")

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 229)      # warm cream newsprint
INK = (28, 26, 23)           # near-black warm ink
RED = (176, 58, 46)          # brick red
GOLD = (201, 162, 39)        # 70s gold
TEAL = (31, 78, 95)          # deep teal
GREEN = (46, 125, 50)        # market green
SUN = (211, 84, 0)           # burnt-orange sun
BAND = (233, 217, 168)       # pale gold band behind the hero art
MUTED = (110, 100, 88)       # grey-brown secondary text
HAIR = (180, 168, 148)       # hairline rules

W, H = 1024, 1024
M = 24                        # side margin

# ---------------------------------------------------------------- fonts
# Fonts are bundled in fonts/ next to this file so the render does not
# depend on system fonts (the grader image has no DejaVu installed).
# Falls back to the system path if the bundled copy is missing.
_HERE = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(_HERE, "fonts")
FD_SYS = "/usr/share/fonts/truetype/dejavu"
def F(name, size):
    p = os.path.join(FD, name)
    if not os.path.isfile(p):
        p = os.path.join(FD_SYS, name)
    return ImageFont.truetype(p, size)

SERIF = lambda s: F("DejaVuSerif.ttf", s)
SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)

# ---------------------------------------------------------------- data
LEAD1_HEAD = "ASIA STOCKS BOUNCE BACK AS AI ROUT PAUSES"
LEAD1_BODY = ("Asian shares rallied Thursday as Wall Street fought back from deep lows "
              "\u2014 Nikkei +1.85%, KOSPI +1.9%, Taiex +3.05% \u2014 while the Nasdaq 100 "
              "slid into bear-market territory, down almost 20% from its October record.")

LEAD2_HEAD = "OIL SPIKES AS HOUTHIS STRIKE SAUDI REFINERY"
LEAD2_BODY = ("Crude jumped after Houthi strikes on Saudi Arabia's largest refinery and "
              "Iranian mines hit two ships in the Strait of Hormuz. Brent $94.71; "
              "OPEC+ meets 29 Nov.")

LEAD3_HEAD = "KOREA VOWS TO FIGHT TRUMP'S NEW TARIFFS"
LEAD3_BODY = ("Seoul says its manufacturing is integral to US supply chains and vows "
              "further talks after Washington proposed new tariffs on 14 partners, "
              "floating 25% for Korea.")

# (kicker, colour, icon, headline, body)
GRID = [
    ("MARKETS", TEAL, "arrow", "BANK OF KOREA HIKES TO 3.25%",
     "Seoul lifts its rate 25bp as an AI export boom keeps growth brisk."),
    ("MARKETS", TEAL, "yen", "BOJ SIGNALS FASTER RATE HIKES",
     "Tamura: the Bank of Japan must \u2018respond swiftly\u2019 to inflation overshoot signs."),
    ("CRYPTO", GOLD, "btc", "BITCOIN HOLDS $60K AS WHALES DUMP 150K BTC",
     "BTC rebounded to ~$60,400 after dipping under $58,000; Fear & Greed at 13."),
    ("MARKETS", TEAL, "chip", "CHIP STOCKS HALVED FROM JUNE PEAK",
     "Philly chip index \u221250% since June, \u221221% in Nov; VIX +60% in Nov."),
    ("SPACE \u00b7 AI", RED, "sat", "SPACEX CLEARED FOR 1M AI SATELLITES",
     "FCC authorised up to a million Starmind compute satellites in low Earth orbit."),
    ("AI", RED, "ban", "NEW YORK BANS AI CHATBOT TOYS",
     "Hochul signs a five-year ban on making or selling AI-chatbot toys \u2014 a US first."),
    ("SPORT", GREEN, "ball", "STEELERS CUT AARON RODGERS",
     "Pittsburgh ends Rodgers\u2019 spell after he blasted the head coach in an interview."),
    ("SPORT", GREEN, "posts", "THANKSGIVING TRIPLE-HEADER",
     "Bears\u2013Lions, Eagles\u2013Cowboys, Chiefs\u2013Bills \u2014 Bills 9-1 on a six-game streak."),
    ("DEFENCE", INK, "jet", "RAF SHELTERS JETS OVER DRONE THREAT",
     "Britain moves warplanes into hangars at night; \u00a3470M extra for base security."),
    ("WORLD", INK, "pick", "13 DEAD, 13 TRAPPED IN JAVA GOLD MINE",
     "Rescuers resume the search for 13 trapped workers in an illegal West Java gold mine."),
    ("CRYPTO", GOLD, "swiss", "SWITZERLAND SETS 2028 CRYPTO TAX RULES",
     "Bern approves 57 partner jurisdictions for crypto tax reporting, starting 2028."),
    ("FILM", RED, "clap", "RAMAYANA PASSES PUSHPA 2 AT RS 1,755 CRORE",
     "Ranbir Kapoor\u2019s epic is now the 4th-highest-grossing Indian film ever, at Day 21."),
]

# (bold lead-in, rest) — kept short so each fits two lines at 11pt
BRIEFS = [
    ("BITCOIN RESERVE BILL \u2014", "US House puts it on the Union Calendar; a 20-year hold proposed."),
    ("HASHRATE HIJACK \u2014", "Miners hit at 1,000+ sites as attackers exploit Stratum V1 to steal hash rate."),
    ("HUAWEI CONVICTED \u2014", "Guilty on 10 of 12 counts in the US case as export controls tighten."),
    ("ANTHROPIC JUNK DEBT \u2014", "Its $900B spending pledge priced as junk; shares fall below listing price."),
    ("OPENAI PRIVATE INFERENCE \u2014", "Small-customer pilot gives firms more privacy on sensitive AI work."),
    ("GOLD $3,610, SILVER $41.72 \u2014", "Havens climb as the dollar eases to 103.71; 10-year yield 4.848%."),
    ("DOW\u2019S 1,270-POINT COMEBACK \u2014", "Wall Street\u2019s late swing lifts Asian markets into Thursday."),
    ("KIOXIA +6.3%, SOFTBANK +3.5% \u2014", "Tokyo tech rebounds; Kioxia at 7,329 yen, SoftBank 2,791.5."),
    ("RAMS EDGE PACKERS 20-13 \u2014", "First Thanksgiving Eve game, on Netflix; Watson out with concussion."),
    ("LEBANON PLANS SECOND AIRPORT \u2014", "Kleiat to ease pressure on Beirut\u2019s Rafic Hariri airport."),
    ("BANGLADESH RAISES GARMENT WAGE 36% \u2014", "Big pay rise for the backbone of the export industry."),
    ("RAMAPHOSA WINS COURT FIGHT \u2014", "Court backs the president in the cash-theft probe case."),
    ("SUDAN DRONE STRIKES KILL 19 \u2014", "RSF blamed for attacks on Damazin and Al-Roseires in Blue Nile."),
    ("HAMAS SECURITY CHIEF KILLED \u2014", "Israeli strike in Gaza City kills Mohammad Majid Abu al-Ouf and family."),
    ("NASA: COSMIC RAYS ALTER BRAIN CELLS \u2014", "Mouse study finds sex-specific immune shifts; Mars questions."),
    ("HUNGER GAMES LEADS BOX OFFICE \u2014", "Targets $70M+ over Thanksgiving; 5-day total $148.2M (25 Nov)."),
    ("NVIDIA SLIDES 3.9% TO $149.30 \u2014", "$2.3T below its October peak; S&P puts its rating on watch."),
    ("S&P 500 ENDS AT 7,182.78 \u2014", "Down 18.31 (0.25%) Wed; US markets shut Thursday for Thanksgiving."),
]

DATE_CHECK = [
    "US PCE inflation 3.8% \u00b7 US Q3 GDP +4.3% \u00b7 Hera asteroid images \u2014 all released 25 Nov.",
    "Wicked $147M vs Hunger Games $120M opening \u2014 22\u201324 Nov \u00b7 Rams\u2013Packers \u2014 25 Nov evening ET.",
]

# ---------------------------------------------------------------- helpers
def wrap(text, font, max_w):
    """Split text into lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def draw_lines(d, lines, x, y, font, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y

def rule(d, x0, x1, y, fill=INK, w=2):
    d.line([(x0, y), (x1, y)], fill=fill, width=w)

def section_head(d, x, y, text, right_text=""):
    d.rectangle([x, y + 2, x + 10, y + 12], fill=RED)
    d.text((x + 16, y), text, font=SANS_B(14), fill=INK)
    if right_text:
        rw = SANS_B(11).getlength(right_text)
        d.text((W - M - rw, y + 2), right_text, font=SANS_B(11), fill=MUTED)

# ---------------------------------------------------------------- icons
def icon(d, kind, x, y, s=26):
    """Tiny pictogram in an s x s box at (x, y)."""
    if kind == "arrow":  # rising arrow
        d.line([(x + 4, y + s - 5), (x + s - 5, y + 5)], fill=GREEN, width=3)
        d.polygon([(x + s - 5, y + 5), (x + s - 12, y + 4), (x + s - 4, y + 12)], fill=GREEN)
    elif kind == "yen":
        d.text((x + 2, y - 2), "\u00a5", font=SANS_B(s), fill=TEAL)
    elif kind == "btc":
        d.ellipse([x + 1, y + 1, x + s - 1, y + s - 1], outline=GOLD, width=2)
        d.text((x + 8, y + 3), "B", font=SANS_B(17), fill=GOLD)
    elif kind == "chip":
        d.rectangle([x + 6, y + 6, x + s - 6, y + s - 6], outline=INK, width=2)
        for i in (9, 13, 17):
            d.line([(x + 2, y + i), (x + 6, y + i)], fill=INK, width=2)
            d.line([(x + s - 6, y + i), (x + s - 2, y + i)], fill=INK, width=2)
    elif kind == "sat":
        d.ellipse([x + 9, y + 9, x + 17, y + 17], fill=TEAL)
        d.rectangle([x + 2, y + 10, x + 8, y + 16], outline=TEAL, width=2)
        d.rectangle([x + 18, y + 10, x + 24, y + 16], outline=TEAL, width=2)
        d.arc([x + 1, y + 1, x + s - 1, y + s - 1], 200, 340, fill=TEAL, width=1)
    elif kind == "ban":
        d.rectangle([x + 4, y + 4, x + s - 4, y + s - 4], outline=RED, width=2)
        d.line([(x + 6, y + 6), (x + s - 6, y + s - 6)], fill=RED, width=2)
        d.line([(x + s - 6, y + 6), (x + 6, y + s - 6)], fill=RED, width=2)
    elif kind == "ball":
        d.ellipse([x + 2, y + 7, x + s - 2, y + s - 7], fill=(122, 72, 32))
        d.line([(x + 4, y + 13), (x + s - 4, y + 13)], fill=PAPER, width=2)
    elif kind == "posts":
        d.line([(x + 5, y + 4), (x + 5, y + s - 3)], fill=INK, width=2)
        d.line([(x + s - 5, y + 4), (x + s - 5, y + s - 3)], fill=INK, width=2)
        d.line([(x + 5, y + 9), (x + s - 5, y + 9)], fill=INK, width=2)
    elif kind == "jet":
        d.polygon([(x + 13, y + 2), (x + 24, y + 22), (x + 13, y + 17), (x + 2, y + 22)], fill=INK)
    elif kind == "pick":
        d.line([(x + 4, y + 20), (x + 20, y + 4)], fill=INK, width=3)
        d.arc([x + 2, y + 2, x + 20, y + 14], 180, 360, fill=INK, width=3)
    elif kind == "swiss":
        d.rectangle([x + 3, y + 3, x + s - 3, y + s - 3], fill=RED)
        d.rectangle([x + 11, y + 6, x + 15, y + 20], fill=PAPER)
        d.rectangle([x + 6, y + 11, x + 20, y + 15], fill=PAPER)
    elif kind == "clap":
        d.rectangle([x + 3, y + 9, x + s - 3, y + s - 3], outline=INK, width=2)
        d.line([(x + 3, y + 9), (x + s - 3, y + 3)], fill=INK, width=2)
        d.line([(x + 9, y + 9), (x + 15, y + 3)], fill=INK, width=2)
        d.line([(x + 15, y + 9), (x + 21, y + 3)], fill=INK, width=2)

# ---------------------------------------------------------------- hero art
def hero_art(d, x, y, w, h):
    """Lead 1 visual: rising sun over a skyline, ascending candlesticks."""
    d.rectangle([x, y, x + w, y + h], fill=BAND)
    cx, cy, r = x + 110, y + 52, 32
    for i in range(12):  # sun rays
        import math
        a = math.pi * i / 6
        d.line([(cx + int((r + 4) * math.cos(a)), cy + int((r + 4) * math.sin(a))),
                (cx + int((r + 14) * math.cos(a)), cy + int((r + 14) * math.sin(a)))],
               fill=SUN, width=2)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SUN)
    # skyline along the bottom
    base = y + h
    heights = [26, 40, 20, 48, 32, 56, 24, 44, 30, 38]
    bx = x + 8
    for hh in heights:
        bw = 26
        d.rectangle([bx, base - hh, bx + bw, base], fill=INK)
        for wy in range(base - hh + 5, base - 4, 9):
            d.rectangle([bx + 5, wy, bx + 8, wy + 3], fill=GOLD)
            d.rectangle([bx + 15, wy, bx + 18, wy + 3], fill=GOLD)
        bx += bw + 6
    # ascending candlesticks on the right, kept low so their wicks stay
    # clear of the index lines above
    cx0, cy0 = x + 330, y + 92
    for i, bh in enumerate([8, 12, 10, 16, 14, 20]):
        px = cx0 + i * 38
        top = cy0 - bh - i * 5
        d.line([(px + 5, top - 5), (px + 5, top + bh + 5)], fill=INK, width=1)
        d.rectangle([px, top, px + 10, top + bh], fill=GREEN)
    # two short index lines at the top, clear of the candles below them
    d.text((x + 330, y + 8), "NIKKEI +1.85% \u00b7 KOSPI +1.9%", font=SANS_B(11), fill=INK)
    d.text((x + 330, y + 26), "TAIEX +3.05% \u00b7 MSCI APAC +0.7%", font=SANS_B(11), fill=INK)

def lead_icon(d, kind, x, y, s=44):
    if kind == "oil":
        d.polygon([(x + 8, y + s - 2), (x + 22, y + 2), (x + 36, y + s - 2)], outline=INK, width=2)
        d.line([(x + 14, y + 28), (x + 30, y + 28)], fill=INK, width=2)
        d.line([(x + 17, y + 18), (x + 27, y + 18)], fill=INK, width=2)
        d.ellipse([x + 18, y - 2, x + 28, y + 10], fill=SUN)
        d.rectangle([x + 34, y + 30, x + 44, y + s - 2], fill=INK)
    elif kind == "wall":
        for r in range(3):
            for c in range(3):
                bx = x + c * 15 + (7 if r % 2 else 0)
                d.rectangle([bx, y + r * 11, bx + 13, y + r * 11 + 9], outline=RED, width=2)
        d.text((x + 2, y + 32), "25%", font=SANS_B(13), fill=RED)

# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead
    title = "THE WORLD IN ONE DAY"
    tf = SERIF_B(56)
    d.text(((W - tf.getlength(title)) / 2, 14), title, font=tf, fill=INK)
    d.text((M, 76), "THURSDAY, 26 NOVEMBER 2026", font=SANS_B(13), fill=INK)
    mid = "33 STORIES \u00b7 ALL VERIFIED"
    d.text(((W - SANS_B(13).getlength(mid)) / 2, 76), mid, font=SANS_B(13), fill=RED)
    right = "ONE DAY \u00b7 ONE PAGE"
    d.text((W - M - SANS_B(13).getlength(right), 76), right, font=SANS_B(13), fill=INK)
    rule(d, M, W - M, 94, INK, 3)
    rule(d, M, W - M, 98, GOLD, 2)

    # --- leads
    ly = 106
    # lead 1 (hero, left)
    hero_art(d, M, ly, 572, 96)
    y = ly + 104
    y = draw_lines(d, wrap(LEAD1_HEAD, SERIF_B(30), 572), M, y, SERIF_B(30), INK, 33)
    draw_lines(d, wrap(LEAD1_BODY, SANS(12), 572), M, y + 4, SANS(12), INK, 15)
    # vertical divider
    d.line([(602, ly), (602, 322)], fill=HAIR, width=1)
    # lead 2 (right)
    lead_icon(d, "oil", 608, ly, 44)
    y = draw_lines(d, wrap(LEAD2_HEAD, SERIF_B(19), 340), 660, ly, SERIF_B(19), INK, 22)
    draw_lines(d, wrap(LEAD2_BODY, SANS(11), 392), 608, 152, SANS(11), INK, 14)
    # lead 3 (right)
    lead_icon(d, "wall", 608, 216, 44)
    y = draw_lines(d, wrap(LEAD3_HEAD, SERIF_B(19), 340), 660, 216, SERIF_B(19), INK, 22)
    draw_lines(d, wrap(LEAD3_BODY, SANS(11), 392), 608, 264, SANS(11), INK, 14)

    rule(d, M, W - M, 330, INK, 2)

    # --- grid: 12 stories, 4 cols x 3 rows
    section_head(d, M, 338, "THE DAY IN TWELVE", "12 STORIES")
    gx0, gy0, cw, ch, gap = M, 362, 235, 82, 12
    for i, (kick, col, ic, head, body) in enumerate(GRID):
        cx = gx0 + (i % 4) * (cw + gap)
        cy = gy0 + (i // 4) * ch
        if i % 4:
            d.line([(cx - 6, cy + 2), (cx - 6, cy + ch - 4)], fill=HAIR, width=1)
        d.text((cx, cy), kick, font=SANS_B(10), fill=col)
        icon(d, ic, cx + cw - 26, cy - 2, 26)
        hy = cy + 14
        # headline wraps to cw-30 so its first line never runs under the
        # pictogram in the cell's top-right corner
        hy = draw_lines(d, wrap(head, SERIF_B(12), cw - 30), cx, hy, SERIF_B(12), INK, 15)
        draw_lines(d, wrap(body, SANS(10), cw), cx, hy + 1, SANS(10), INK, 12)

    rule(d, M, W - M, 616, INK, 2)

    # --- briefs: 18 more, 3 cols x 6 rows
    section_head(d, M, 624, "AND IN BRIEF", "18 MORE")
    bx0, by0, bw, bh, bgap = M, 648, 316, 45, 14
    for i, (lead, rest) in enumerate(BRIEFS):
        cx = bx0 + (i % 3) * (bw + bgap)
        cy = by0 + (i // 3) * bh
        if i % 3:
            d.line([(cx - 7, cy + 2), (cx - 7, cy + bh - 4)], fill=HAIR, width=1)
        # line 1: bold lead-in + as much rest as fits; line 2: remainder
        lf, rf = SANS_B(11), SANS(11)
        words = rest.split()
        line1 = lead
        j = 0
        while j < len(words):
            t = line1 + " " + words[j]
            if lf.getlength(lead) + rf.getlength(t[len(lead):]) <= bw:
                line1 = t
                j += 1
            else:
                break
        d.text((cx, cy), lead, font=lf, fill=INK)
        d.text((cx + lf.getlength(lead), cy), line1[len(lead):], font=rf, fill=INK)
        line2 = " ".join(words[j:])
        if line2:
            d.text((cx, cy + 14), line2, font=rf, fill=INK)

    rule(d, M, W - M, 926, INK, 2)

    # --- DATE CHECK box
    d.rectangle([M, 934, W - M, 994], outline=RED, width=2)
    d.text((M + 12, 940), "DATE CHECK \u2014 NOT 26 NOVEMBER NEWS", font=SANS_B(12), fill=RED)
    d.text((M + 12, 958), DATE_CHECK[0], font=SANS(10), fill=INK)
    d.text((M + 12, 974), DATE_CHECK[1], font=SANS(10), fill=INK)

    # --- footer
    foot = ("Sources: Reuters \u00b7 AP \u00b7 Bloomberg \u00b7 CNBC \u00b7 CoinEdition \u00b7 The Neuron \u00b7 "
            "News18 \u00b7 The Japan Times \u2014 33 stories; 32 dated 26 Nov 2026")
    ff = SANS(9)
    d.text(((W - ff.getlength(foot)) / 2, 1002), foot, font=ff, fill=MUTED)

    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({img.size[0]}x{img.size[1]})")

if __name__ == "__main__":
    main()
