#!/usr/bin/env python3
"""Draw entry.png for news-image-20261204.

One 1024x1024 picture for Friday 4 December 2026: masthead naming the
day, a hero panel on Russia's third straight day of strikes on Ukraine
(as Rubio says Moscow is not serious about peace), then 44 more sourced
stories in seven region panels plus a world-and-markets panel. PIL only,
deterministic: no randomness, no timestamps.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 24

BG = (13, 18, 36)
PANEL = (22, 30, 58)
EDGE = (44, 57, 104)
CREAM = (246, 240, 225)
CREAM_INK = (27, 33, 56)
CREAM_SUB = (96, 92, 74)
BODY = (233, 237, 247)
SUB = (154, 167, 199)
DIM = (107, 119, 153)
HERO_BG = (62, 34, 84)
HERO_EDGE = (126, 92, 160)
HERO_INK = (251, 240, 226)
HERO_SUB = (224, 206, 238)
HERO_KICK = (240, 198, 130)

ACCENT = {
    "MIDDLE EAST": (217, 142, 43),
    "EUROPE": (74, 127, 212),
    "NORTH AMERICA": (201, 79, 79),
    "ASIA": (199, 91, 143),
    "AFRICA": (139, 111, 199),
    "SOUTH AMERICA": (63, 169, 124),
    "OCEANIA": (47, 163, 184),
    "WORLD & MARKETS": (124, 141, 176),
}

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def _greedy(draw, words, fnt, max_w, max_lines):
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            if len(lines) == max_lines:
                break
    if len(lines) < max_lines and cur:
        lines.append(cur)
    return lines


def wrap(draw, text, fnt, max_w, max_lines=2):
    words = text.split()
    lines = _greedy(draw, words, fnt, max_w, max_lines)
    # Balanced two-line wrap: when the last line is a short dangler,
    # re-wrap against a narrower target so both lines carry similar
    # width instead of one full line plus a lone word.
    if len(lines) == 2 and " ".join(lines) == text:
        first_w = draw.textlength(lines[0], font=fnt)
        last_w = draw.textlength(lines[1], font=fnt)
        if last_w < 0.45 * first_w:
            total_w = first_w + last_w
            alt = _greedy(draw, words, fnt, total_w * 0.55, max_lines)
            if len(alt) == 2 and " ".join(alt) == text:
                lines = alt
    if len(lines) == max_lines:
        joined = " ".join(lines)
        if joined != text:
            last = lines[-1]
            while last and draw.textlength(last + "…", font=fnt) > max_w:
                last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            lines[-1] = last + "…"
    return lines


def draw_story(draw, x, y, w, headline, source, fnt, tag_fnt, bullet_rgb):
    draw.rectangle([x, y + 5, x + 6, y + 11], fill=bullet_rgb)
    text_x = x + 14
    text_w = w - 14
    lines = wrap(draw, headline, fnt, text_w, max_lines=2)
    if len(lines) > 1:
        print(f"wrap: {headline!r}", flush=True)
    tag = " · " + source if source else ""
    if tag:
        # Never silently drop the source tag: trim the last line with
        # an ellipsis until the tag fits after it.
        tag_w = draw.textlength(tag, font=tag_fnt)
        last = lines[-1]
        while last and draw.textlength(last, font=fnt) + tag_w > text_w:
            last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
            if last:
                lines[-1] = last + "…"
                last = lines[-1]
        if not last:
            lines[-1] = "…"
    line_h = 15
    for i, line in enumerate(lines):
        draw.text((text_x, y + i * line_h), line, font=fnt, fill=BODY)
    if tag:
        last_w = draw.textlength(lines[-1], font=fnt)
        draw.text((text_x + last_w, y + (len(lines) - 1) * line_h + 1),
                  tag, font=tag_fnt, fill=DIM)
    return y + len(lines) * line_h + 2


def draw_kyiv(draw, x0, y0, x1, y1):
    """Flat illustration: Kyiv skyline under a night sky, interceptors rising."""
    for i in range(y0, y1):
        t = (i - y0) / max(1, (y1 - y0))
        r = int(38 + (16 - 38) * t)
        g = int(30 + (20 - 30) * t)
        b = int(70 + (38 - 70) * t)
        draw.line([(x0, i), (x1, i)], fill=(r, g, b))
    # Moon.
    draw.ellipse([x1 - 52, y0 + 10, x1 - 28, y0 + 34], fill=(238, 232, 204))
    # Incoming streaks.
    for sx, sy in [(x0 + 40, y0 + 18), (x0 + 120, y0 + 10), (x0 + 200, y0 + 24)]:
        draw.line([(sx, sy), (sx + 52, sy + 44)], fill=(240, 170, 80), width=3)
        draw.ellipse([sx + 48, sy + 40, sx + 58, sy + 50], fill=(252, 226, 140))
    # Interceptor trails from the ground.
    ground = y1 - 18
    for ix in (x0 + 70, x0 + 170):
        draw.line([(ix, ground), (ix + 30, y0 + 52)], fill=(150, 200, 240), width=2)
        draw.ellipse([ix + 26, y0 + 44, ix + 36, y0 + 54], fill=(200, 230, 252))
    # Skyline: blocks, a dome, a spire.
    draw.rectangle([x0, ground, x1, y1], fill=(10, 12, 22))
    blocks = [(x0 + 8, 44), (x0 + 52, 62), (x0 + 96, 38), (x0 + 150, 70),
              (x0 + 205, 50), (x0 + 250, 64)]
    for bx, bh in blocks:
        draw.rectangle([bx, ground - bh, bx + 36, ground], fill=(18, 20, 34))
        for wy in range(ground - bh + 8, ground - 6, 12):
            for wx in (bx + 7, bx + 20):
                draw.rectangle([wx, wy, wx + 6, wy + 7], fill=(240, 200, 110))
    # Golden dome.
    dx = x0 + 118
    draw.rectangle([dx, ground - 52, dx + 26, ground], fill=(18, 20, 34))
    draw.pieslice([dx - 4, ground - 74, dx + 30, ground - 40], 180, 360,
                  fill=(222, 172, 60))
    draw.line([(dx + 13, ground - 74), (dx + 13, ground - 86)],
              fill=(222, 172, 60), width=2)
    # Smoke over one block.
    for cx, cy, cr in [(x0 + 70, ground - 78, 10), (x0 + 62, ground - 92, 13),
                       (x0 + 76, ground - 104, 9)]:
        draw.ellipse([cx - cr, cy - cr, cx + cr, cy + cr], fill=(70, 66, 78))


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_title = font(SERIF, 40)
    f_sub = font(SANS_B, 15)
    f_kick = font(SANS_B, 13)
    f_hero = font(SERIF, 28)
    f_hero_body = font(SANS, 15)
    f_region = font(SANS_B, 15)
    f_story = font(SANS, 13)
    f_tag = font(SANS, 11)
    f_foot = font(SANS, 12)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([MARGIN, 20, W - MARGIN, 100], fill=CREAM)
    title = "FRIDAY 4 DECEMBER 2026"
    tw = d.textlength(title, font=f_title)
    d.text(((W - tw) / 2, 30), title, font=f_title, fill=CREAM_INK)
    sub = "THE WORLD IN ONE DAY — 45 STORIES FROM 7 REGIONS"
    sw = d.textlength(sub, font=f_sub)
    d.text(((W - sw) / 2, 76), sub, font=f_sub, fill=CREAM_SUB)
    # Thin accent rule under the subtitle to close the masthead block.
    rule_w = int(sw * 0.35)
    d.rectangle([(W - rule_w) / 2, 95, (W + rule_w) / 2, 96], fill=CREAM_INK)

    # ---- Hero panel -----------------------------------------------------
    hy0, hy1 = 110, 270
    d.rectangle([MARGIN, hy0, W - MARGIN, hy1], fill=HERO_BG,
                outline=HERO_EDGE, width=2)
    d.text((MARGIN + 18, hy0 + 12), "EUROPE · UKRAINE WAR · TOP STORY",
           font=f_kick, fill=HERO_KICK)
    hero_lines = wrap(d, "Russia strikes Ukraine a third day as Rubio doubts peace",
                      f_hero, 560, max_lines=2)
    y = hy0 + 36
    for line in hero_lines:
        d.text((MARGIN + 18, y), line, font=f_hero, fill=HERO_INK)
        y += 34
    hero_body = ("Russian attacks hit Ukraine for a third straight day; "
                 "Rubio tells NATO allies Moscow is not serious about "
                 "negotiating a settlement.")
    for line in wrap(d, hero_body, f_hero_body, 560, max_lines=2):
        d.text((MARGIN + 18, y + 4), line, font=f_hero_body, fill=HERO_SUB)
        y += 20
    d.text((MARGIN + 18, y + 2), "— Reuters", font=f_tag, fill=HERO_KICK)
    draw_kyiv(d, W - MARGIN - 330, hy0 + 14, W - MARGIN - 16, hy1 - 14)

    # ---- Region panels --------------------------------------------------
    regions = [
        ("MIDDLE EAST", [
            ("US general: 500 troops could deploy to Gaza in 60 days", "AP"),
            ("Gaza ambulance station's oxygen generator shuts down", "AP"),
            ("Israel coalition talks: Eisenkot back on track, snag eases", "Reuters"),
            ("Trump clears Syria for US military assistance", "wire reports"),
            ("Airstrikes near Sanaa kill two, wound three", "AP"),
            ("Hezbollah crowds stone guards at Lebanon PM's office", "reports"),
        ]),
        ("EUROPE", [
            ("EU approves record €8bn payment to Ukraine after reforms", "reports"),
            ("EU ministers agree to curb Russian tourist visas to minimum", "Euronews"),
            ("EU commits €175m humanitarian aid for Syria in 2027", "EC"),
            ("Russia's petrol output fell 24% in November", "Reuters"),
            ("UK to sanction Russia's Starlink rival satellite system", "BBC"),
            ("Scotland Budget: no income-tax rises for 2027-28", "BBC"),
            ("France logs its hottest year on record in 2026", "reports"),
        ]),
        ("NORTH AMERICA", [
            ("Nvidia's Huang grilled by Senate over chips diverted to China", "USA Today"),
            ("Senators urge DOJ probe: DoorDash-Instacart deal 'illegal'", "Reuters"),
            ("Trump grants posthumous pardon to boxer Joe Louis", "reports"),
            ("CFTC investigates Polymarket and Kalshi prediction markets", "Politico"),
            ("Trump to speak at TSMC Arizona groundbreaking today", "Reuters"),
            ("Canada banks post higher Q4 profits; TSX futures dip", "Reuters"),
        ]),
        ("ASIA", [
            ("India passes delimitation + 33% women's reservation bills", "reports"),
            ("Kim Jong Un concludes China state visit after Xi talks", "reports"),
            ("Japan stays alert after China East China Sea air patrols", "Reuters"),
            ("Nepal declares 3,915 August-flood missing officially dead", "reports"),
            ("Accenture, Jio each put $240m into new AI venture", "reports"),
            ("Sheikh Hasina revises Bangladesh return to by 31 Dec", "reports"),
        ]),
        ("AFRICA", [
            ("UN chief: famine signs flashing red across the Horn", "UN"),
            ("UAE withdraws from Quad mediating Sudan conflict", "PANA"),
            ("Gambia's Barrow pledges two-term limit if re-elected", "reports"),
            ("Ethiopia's Abiy to become president under new constitution", "reports"),
            ("Zimbabwe sends 200,000 litres of fuel to shortage-hit Malawi", "reports"),
        ]),
        ("SOUTH AMERICA", [
            ("Mercosur summit: Milei takes chair as Brazil warns on US deal", "Reuters"),
            ("Lula presses Mercosur unity as partners pursue solo deals", "Reuters"),
            ("Argentina loses bid to halt Falklands oil drilling, 18-3", "reports"),
            ("Paraguay ex-first lady charged in bank scandal", "reports"),
            ("El Niño floods swamp Piura, Manta; Ecuador reports 34 dead", "reports"),
        ]),
        ("OCEANIA", [
            ("Australia's Fiji, Vanuatu security pacts come into force", "RNZ"),
            ("FIBA U15 Oceania semis: Australia v Fiji, NZ v Samoa", "FIBA"),
            ("Air NZ warns fuel bill up to NZ$1.16bn as losses mount", "reports"),
            ("NZ-as-Australia's-7th-state debate reignites, polls say no", "reports"),
            ("PNG puts K100m into Air Niugini fleet renewal", "reports"),
        ]),
        ("WORLD & MARKETS", [
            ("WMO: strongest El Niño on record to peak Dec-January", "WMO"),
            ("Gold +1.9%, silver +3.5%; sterling near 20-month low", "Reuters"),
            ("Audi, VW boards to weigh $4bn Georgia US plant", "Reuters"),
            ("Lamine Yamal out for rest of 2026 with hamstring injury", "Reuters"),
        ]),
    ]

    grid_y0 = 280
    grid_y1 = 966
    gap = 12
    col_w = (W - 2 * MARGIN - gap) // 2
    row_h = (grid_y1 - grid_y0 - 3 * gap) // 4
    total = 1  # the hero story
    for idx, (name, stories) in enumerate(regions):
        col, row = idx % 2, idx // 2
        x = MARGIN + col * (col_w + gap)
        y = grid_y0 + row * (row_h + gap)
        accent = ACCENT[name]
        d.rectangle([x, y, x + col_w, y + row_h], fill=PANEL, outline=EDGE,
                    width=1)
        d.rectangle([x, y, x + col_w, y + 27], fill=(17, 24, 48))
        d.rectangle([x, y, x + 5, y + 27], fill=accent)
        d.text((x + 13, y + 5), name, font=f_region, fill=BODY)
        count = str(len(stories))
        cw = d.textlength(count, font=f_region)
        d.text((x + col_w - 12 - cw, y + 5), count, font=f_region, fill=accent)
        sy = y + 33
        for headline, source in stories:
            sy = draw_story(d, x + 12, sy, col_w - 24, headline, source,
                            f_story, f_tag, accent)
            total += 1
            if sy > y + row_h - 6:
                raise SystemExit(f"panel overflow: {name} at y={sy}")

    # ---- Footer ---------------------------------------------------------
    # Subtle divider separating the region grid from the footer line.
    d.line([(MARGIN, 971), (W - MARGIN, 971)], fill=EDGE, width=1)
    foot = ("Sources: Reuters · BBC · AP · USA Today · Euronews · RNZ · FIBA · WMO · wire reports of 4 Dec 2026"
            "   |   Events reported on 4 December 2026, all time zones")
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, 976), foot, font=f_foot, fill=DIM)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    print(f"wrote {out}: {os.path.getsize(out)} bytes, {total} stories")


if __name__ == "__main__":
    main()
