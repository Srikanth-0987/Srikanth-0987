#!/usr/bin/env python3
"""Generate dual-theme (Light & Dark) GitHub-safe SVG assets for the
Executive Bento Dossier (Concept A × Concept D) profile README.

Pure Python standard library — zero external dependencies, zero paid APIs.
Reads verified metrics from data/profile.json and writes SVGs to assets/.
"""

from __future__ import annotations

import html
import json
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "profile.json"
ASSETS_DIR = ROOT / "assets"

SERIF = "Georgia, 'Times New Roman', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

THEMES = {
    "dark": {
        "bg": "#0b111c",
        "tile": "#121a2a",
        "subtle": "#161b22",
        "border": "#243046",
        "ink": "#f1f5f9",
        "muted": "#94a3b8",
        "link": "#60a5fa",
        "blue": "#60a5fa",
        "brass": "#e0b03b",
        "teal": "#2dd4bf",
        "tealSoft": "#0f2f2e",
        "barMuted": "#2d3b52",
        "chips": {
            "blue": ("#17233a", "#bfdbfe", "#263a5f"),
            "brass": ("#2b2412", "#f3d27a", "#4d3f1d"),
            "teal": ("#0f2d2c", "#99f6e4", "#1e4e4b"),
            "neutral": ("#1c2433", "#cbd5e1", "#2e3a4f"),
        },
        "pillBg": "#161f30",
        "pillBorder": "#2a3852",
    },
    "light": {
        "bg": "#f2f5f9",
        "tile": "#ffffff",
        "subtle": "#f6f8fa",
        "border": "#d5dce6",
        "ink": "#0f172a",
        "muted": "#475569",
        "link": "#0969da",
        "blue": "#2563eb",
        "brass": "#b47d0d",
        "teal": "#0d9488",
        "tealSoft": "#f0fdfa",
        "barMuted": "#cbd5e1",
        "chips": {
            "blue": ("#eff6ff", "#1e40af", "#bfdbfe"),
            "brass": ("#fef9ec", "#926008", "#f1d58c"),
            "teal": ("#f0fdfa", "#115e59", "#99f6e4"),
            "neutral": ("#f1f5f9", "#334155", "#cbd5e1"),
        },
        "pillBg": "#f6f8fa",
        "pillBorder": "#d0d7de",
    },
}


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def write_svg(filename: str, content: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    (ASSETS_DIR / filename).write_text(content.strip() + "\n", encoding="utf-8")


def render_hero(data: dict, mode: str) -> str:
    t = THEMES[mode]
    months = data["monthly_h2_2026"]
    max_v = max(m["value"] for m in months) or 1
    avg_v = sum(m["value"] for m in months) / len(months)
    peak = max(months, key=lambda m: m["value"])

    bar_w, gap, x0, baseline, max_h = 44, 24, 60, 298, 44
    avg_y = baseline - round((avg_v / max_v) * max_h)

    bar_nodes = []
    for i, item in enumerate(months):
        v = item["value"]
        h = max(4, round((v / max_v) * max_h))
        x = x0 + i * (bar_w + gap)
        y = baseline - h
        is_peak = item["label"] == peak["label"]
        fill = t["brass"] if is_peak else (t["blue"] if v >= 9 else t["barMuted"])
        weight = "700" if is_peak else "500"
        val_color = t["brass"] if is_peak else t["muted"]
        bar_nodes.append(
            f'<rect class="bar" style="transform-origin:{x + bar_w / 2:.1f}px {baseline}px;'
            f'animation-delay:{0.06 * i:.2f}s" x="{x}" y="{y}" width="{bar_w}" height="{h}" rx="3" fill="{fill}"/>'
            f'<text class="fade" style="animation-delay:{0.10 + 0.05 * i:.2f}s" '
            f'x="{x + bar_w / 2:.1f}" y="{y - 5}" text-anchor="middle" font-size="10.5" '
            f'font-weight="{weight}" font-family="{MONO}" fill="{val_color}">{v}</text>'
            f'<text x="{x + bar_w / 2:.1f}" y="{baseline + 14}" text-anchor="middle" '
            f'font-size="10" font-family="{MONO}" fill="{t["muted"]}">{esc(item["label"])}</text>'
        )

    # Segmented language bar inside Tile 4 (x=522, y=246, w=304, h=14)
    total_bar_w = 304
    langs = data["languages"]
    widths = [max(3, round((lang["pct"] / 100.0) * total_bar_w)) for lang in langs]
    widths[0] += total_bar_w - sum(widths)  # exact pixel sum
    seg_nodes = []
    cur_x = 522
    for lang, sw in zip(langs, widths):
        seg_nodes.append(
            f'<rect x="{cur_x}" y="246" width="{sw}" height="14" fill="{t[lang["tone"]]}"/>'
        )
        cur_x += sw

    legend_coords = [(522, 272), (668, 272), (522, 290), (668, 290)]
    legend_nodes = []
    for lang, (lx, ly) in zip(langs, legend_coords):
        legend_nodes.append(
            f'<rect x="{lx}" y="{ly}" width="8" height="8" rx="2" fill="{t[lang["tone"]]}"/>'
            f'<text x="{lx + 13}" y="{ly + 8}" font-size="11" font-family="{SANS}" fill="{t["ink"]}">'
            f'{esc(lang["name"])} <tspan fill="{t["muted"]}" font-family="{MONO}">{lang["pct"]:.1f}%</tspan></text>'
        )

    kpi_coords = [(568, 114), (706, 114), (568, 152), (706, 152)]
    kpi_nodes = []
    for kpi, (kx, ky) in zip(data["kpis"], kpi_coords):
        kpi_nodes.append(
            f'<text x="{kx}" y="{ky}" font-size="22" font-weight="700" fill="{t[kpi["tone"]]}">{esc(kpi["value"])}</text>'
            f'<text x="{kx}" y="{ky + 13}" font-size="9.5" letter-spacing="0.8" fill="{t["muted"]}">{esc(kpi["label"])}</text>'
        )

    aria = (
        f'{data["name"]} — {data["role_line"]}. {data["education_eyebrow"]}. '
        f'11 original repos, 48 contributions in the last 12 months across 23 active days, '
        f'peaking in November 2026 with 21 contributions. '
        f'Code mix excluding notebooks: Python 56.3%, TypeScript 36.4%.'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="338" viewBox="0 0 860 338" role="img" aria-label="{esc(aria)}">
  <title>{esc(data["name"])} — Technical Dossier ({mode.title()})</title>
  <defs>
    <clipPath id="execBarClip-{mode}"><rect x="522" y="246" width="304" height="14" rx="4"/></clipPath>
    <style>
      .bar {{ animation: grow 0.6s cubic-bezier(.22,1,.36,1) both; }}
      .fade {{ animation: fadeIn 0.55s ease both; }}
      .pulse {{ animation: pulseDot 3s ease-in-out infinite; transform-origin: 572px 72px; }}
      @keyframes grow {{ from {{ transform: scaleY(0.05); opacity: 0.4; }} }}
      @keyframes fadeIn {{ from {{ opacity: 0; }} }}
      @keyframes pulseDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.45; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .bar, .fade, .pulse {{ animation: none !important; }}
      }}
    </style>
  </defs>

  <rect width="860" height="338" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>

  <!-- Masthead -->
  <text x="16" y="25" font-size="10.5" font-weight="700" letter-spacing="1.8" font-family="{MONO}" fill="{t["brass"]}">{esc(data["edition"])}</text>
  <text x="844" y="25" text-anchor="end" font-size="10.5" font-family="{MONO}" fill="{t["muted"]}">{esc(data["location"].upper())} · @{esc(data["username"].upper())}</text>
  <line x1="14" y1="38" x2="846" y2="38" stroke="{t["border"]}"/>

  <!-- Row 1, Tile 1: Editorial Identity -->
  <rect x="14" y="50" width="524" height="150" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
  <rect x="14" y="64" width="4" height="122" rx="2" fill="{t["brass"]}"/>
  <text x="36" y="78" font-size="10.5" font-weight="600" letter-spacing="1.3" font-family="{MONO}" fill="{t["blue"]}">{esc(data["education_eyebrow"])}</text>
  <text x="36" y="122" font-size="37" font-weight="700" font-family="{SERIF}" fill="{t["ink"]}">{esc(data["name"])}</text>
  <text x="36" y="148" font-size="14" font-style="italic" font-family="{SERIF}" fill="{t["muted"]}">{esc(data["role_line"])}</text>
  <line x1="36" y1="164" x2="514" y2="164" stroke="{t["border"]}" stroke-dasharray="3 3"/>
  <text x="36" y="183" font-size="11.5" font-family="{SANS}" fill="{t["muted"]}">{esc(data["tagline"])}</text>

  <!-- Row 1, Tile 2: Availability & Verified KPIs -->
  <rect x="550" y="50" width="296" height="150" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
  <circle class="pulse" cx="572" cy="72" r="4.5" fill="{t["teal"]}"/>
  <text x="584" y="76" font-size="10.5" font-weight="700" letter-spacing="1" font-family="{MONO}" fill="{t["teal"]}">{esc(data["availability"])}</text>
  <line x1="566" y1="88" x2="830" y2="88" stroke="{t["border"]}"/>
  <g font-family="{MONO}">{"".join(kpi_nodes)}</g>
  <rect x="566" y="174" width="264" height="18" rx="5" fill="{t["tealSoft"]}" stroke="{t["teal"]}" stroke-opacity="0.32"/>
  <text x="698" y="186.5" text-anchor="middle" font-size="9.5" font-family="{MONO}" fill="{t["teal"]}">{esc(data["portfolio_pill"])}</text>

  <!-- Row 2, Tile 3: Activity Momentum Bar Chart -->
  <rect x="14" y="212" width="476" height="112" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
  <text x="34" y="233" font-size="10" font-weight="700" letter-spacing="1.1" font-family="{MONO}" fill="{t["muted"]}">ACTIVITY MOMENTUM · H2 2026</text>
  <text x="470" y="233" text-anchor="end" font-size="10" font-weight="700" font-family="{MONO}" fill="{t["brass"]}">PEAK: {esc(peak["label"])} ({peak["value"]})</text>
  <line x1="34" y1="{avg_y}" x2="470" y2="{avg_y}" stroke="{t["border"]}" stroke-dasharray="3 3"/>
  <line x1="34" y1="{baseline}" x2="470" y2="{baseline}" stroke="{t["border"]}"/>
  {"".join(bar_nodes)}

  <!-- Row 2, Tile 4: Verified Code Mix -->
  <rect x="502" y="212" width="344" height="112" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
  <text x="522" y="233" font-size="10" font-weight="700" letter-spacing="1.1" font-family="{MONO}" fill="{t["muted"]}">{esc(data["code_mix_label"])}</text>
  <text x="826" y="233" text-anchor="end" font-size="10" font-family="{MONO}" fill="{t["muted"]}">{esc(data["code_mix_size"])}</text>
  <g clip-path="url(#execBarClip-{mode})">{"".join(seg_nodes)}</g>
  {"".join(legend_nodes)}
  <text x="522" y="314" font-size="9.5" font-family="{MONO}" fill="{t["muted"]}">{esc(data["focus_line"])}</text>
</svg>"""


def render_link_pill(link: dict, mode: str) -> str:
    t = THEMES[mode]
    label = link["label"]
    # Conservative width for 11px monospace text + horizontal padding
    width = round(len(label) * 7.2 + 24)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="28" viewBox="0 0 {width} 28" role="img" aria-label="{esc(label)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="27" rx="6" fill="{t["pillBg"]}" stroke="{t["pillBorder"]}"/>
  <text x="{width / 2:.1f}" y="18" text-anchor="middle" font-size="11" font-weight="600" font-family="{MONO}" fill="{t["link"]}">{esc(label)}</text>
</svg>"""


def render_section_header(left: str, right: str, mode: str) -> str:
    t = THEMES[mode]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="28" viewBox="0 0 860 28" role="img" aria-label="{esc(left)}">
  <text x="2" y="19" font-size="11.5" font-weight="700" letter-spacing="1.8" font-family="{MONO}" fill="{t["brass"]}">{esc(left)}</text>
  <text x="858" y="19" text-anchor="end" font-size="11" font-family="{MONO}" fill="{t["muted"]}">{esc(right)}</text>
  <line x1="0" y1="27" x2="860" y2="27" stroke="{t["border"]}"/>
</svg>"""


def render_project_card(proj: dict, mode: str) -> str:
    t = THEMES[mode]
    accent = t[proj["tone"]]
    chip_bg, chip_fg, chip_border = t["chips"][proj["tone"]]
    right_tone_color = t["muted"] if proj["footer_right_tone"] == "muted" else t[proj["footer_right_tone"]]

    badge = proj["badge"]
    badge_w = round(len(badge) * 6.5 + 18)
    badge_x = 422 - 20 - badge_w

    wrapped = textwrap.wrap(proj["description"], width=61)
    desc_nodes = []
    for idx, line in enumerate(wrapped[:4]):
        desc_nodes.append(
            f'<text x="20" y="{78 + idx * 16:.0f}" font-size="11.5" font-family="{SANS}" fill="{t["muted"]}">{esc(line)}</text>'
        )

    clip_id = f'cardClip-{proj["id"]}-{mode}'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="422" height="178" viewBox="0 0 422 178" role="img" aria-label="{esc(proj["title"])}: {esc(proj["description"])}">
  <title>{esc(proj["title"])}</title>
  <defs>
    <clipPath id="{clip_id}"><rect x="0.5" y="0.5" width="421" height="177" rx="12"/></clipPath>
  </defs>
  <g clip-path="url(#{clip_id})">
    <rect x="0.5" y="0.5" width="421" height="177" rx="12" fill="{t["subtle"]}"/>
    <rect x="0" y="0" width="422" height="3.5" fill="{accent}"/>
  </g>
  <rect x="0.5" y="0.5" width="421" height="177" rx="12" fill="none" stroke="{t["border"]}"/>

  <text x="20" y="27" font-size="10" font-weight="600" letter-spacing="1" font-family="{MONO}" fill="{t["muted"]}">{esc(proj["index"])}</text>
  <rect x="{badge_x}" y="14" width="{badge_w}" height="20" rx="10" fill="{chip_bg}" stroke="{chip_border}"/>
  <text x="{badge_x + badge_w / 2:.1f}" y="27.5" text-anchor="middle" font-size="10" font-weight="600" font-family="{MONO}" fill="{chip_fg}">{esc(badge)}</text>

  <text x="20" y="53" font-size="17" font-weight="700" font-family="{SERIF}" fill="{t["link"]}">{esc(proj["title"])}</text>

  {"".join(desc_nodes)}

  <line x1="20" y1="143" x2="402" y2="143" stroke="{t["border"]}"/>
  <text x="20" y="162" font-size="10.5" font-family="{MONO}" fill="{t["muted"]}">{esc(proj["footer_left"])}</text>
  <text x="402" y="162" text-anchor="end" font-size="10.5" font-weight="600" font-family="{MONO}" fill="{right_tone_color}">{esc(proj["footer_right"])}</text>
</svg>"""


def render_stack_card(data: dict, mode: str) -> str:
    t = THEMES[mode]
    label_col_w = 158
    start_x = 20 + label_col_w
    max_x = 840
    chip_h = 24
    chip_gap_x = 7
    chip_gap_y = 7
    pad_y = 14

    rows_svg = []
    cur_y = 0
    for row_idx, row in enumerate(data["stack_rows"]):
        chip_bg, chip_fg, chip_border = t["chips"][row["tone"]]
        cx = start_x
        cy = 0
        line_count = 1
        chip_elements = []
        for item in row["items"]:
            cw = round(len(item) * 6.5 + 18)
            if cx + cw > max_x and cx > start_x:
                cx = start_x
                cy += chip_h + chip_gap_y
                line_count += 1
            chip_elements.append(
                f'<rect x="{cx}" y="{cur_y + pad_y + cy}" width="{cw}" height="{chip_h}" rx="6" fill="{chip_bg}" stroke="{chip_border}"/>'
                f'<text x="{cx + cw / 2:.1f}" y="{cur_y + pad_y + cy + 15.5:.1f}" text-anchor="middle" '
                f'font-size="10.5" font-weight="500" font-family="{MONO}" fill="{chip_fg}">{esc(item)}</text>'
            )
            cx += cw + chip_gap_x

        row_h = pad_y * 2 + line_count * chip_h + (line_count - 1) * chip_gap_y
        if row_idx > 0:
            rows_svg.append(f'<line x1="1" y1="{cur_y}" x2="859" y2="{cur_y}" stroke="{t["border"]}"/>')
        label_y = cur_y + row_h / 2 + 4
        rows_svg.append(
            f'<text x="20" y="{label_y:.1f}" font-size="12" font-weight="600" font-family="{SANS}" fill="{t["ink"]}">{esc(row["label"])}</text>'
        )
        rows_svg.extend(chip_elements)
        cur_y += row_h

    total_h = cur_y
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="860" height="{total_h}" viewBox="0 0 860 {total_h}" role="img" aria-label="Verified technical stack grouped by Languages, GenAI and LLMs, AI/ML and Data, and Web, API and Infra">
  <title>Verified Technical Stack ({mode.title()})</title>
  <rect x="0.5" y="0.5" width="859" height="{total_h - 1}" rx="12" fill="{t["tile"]}" stroke="{t["border"]}"/>
  {"".join(rows_svg)}
</svg>"""


def main() -> None:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    count = 0
    for mode in ("dark", "light"):
        write_svg(f"hero-{mode}.svg", render_hero(data, mode))
        count += 1
        write_svg(
            f"section-projects-{mode}.svg",
            render_section_header("01 / FEATURED ENGINEERING WORK", "4 SELECTED REPOSITORIES", mode),
        )
        count += 1
        write_svg(
            f"section-stack-{mode}.svg",
            render_section_header("02 / VERIFIED TECHNICAL STACK", "EVIDENCED IN PUBLIC REPOS", mode),
        )
        count += 1
        write_svg(f"stack-{mode}.svg", render_stack_card(data, mode))
        count += 1
        for link in data["links"]:
            write_svg(f'link-{link["id"]}-{mode}.svg', render_link_pill(link, mode))
            count += 1
        for proj in data["projects"]:
            write_svg(f'project-{proj["id"]}-{mode}.svg', render_project_card(proj, mode))
            count += 1
    print(f"Generated {count} SVG assets in {ASSETS_DIR}")


if __name__ == "__main__":
    main()
