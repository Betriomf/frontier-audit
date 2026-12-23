"""Pure-stdlib SVG renderer for Frontier Method cell verdicts (one row per map)."""
from html import escape

COLORS = {
    "CONFIRMADO": "#1b7f4b",
    "REFUTADO": "#c0392b",
    "NO_CONCLUYENTE": "#d48806",
    "EMPATE": "#2b6cb0",
}


def render_svg(cells: list[dict], title: str = "Frontier Method Map") -> str:
    groups: dict[tuple[str, str, str], list[dict]] = {}
    for c in cells:
        if c.get("axis_type") != "ordered":
            continue
        key = (str(c["study_id"]), str(c["env_level"]), str(c["axis_name"]))
        groups.setdefault(key, []).append(c)

    width = 760
    pad_x = 80
    top_margin = 56
    row_height = 115
    height = max(200, top_margin + row_height * max(len(groups), 1) + 20)

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="{width / 2:.1f}" y="30" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold" fill="#0f172a">{escape(title)}</text>',
    ]

    if not groups:
        lines.append(
            f'<text x="{width / 2:.1f}" y="{height / 2:.1f}" text-anchor="middle" font-family="sans-serif" font-size="13" fill="#64748b">No ordered cells to display</text>'
        )
    else:
        for row_idx, ((study_id, env_level, axis_name), grp) in enumerate(groups.items()):
            grp_sorted = sorted(grp, key=lambda x: x["axis_order"])
            y_label = top_margin + row_idx * row_height + 16
            y_line = y_label + 36
            lines.append(
                f'<text x="{pad_x}" y="{y_label}" font-family="sans-serif" font-size="12" font-weight="bold" fill="#1e293b">{escape(study_id)} ({escape(env_level)} · axis: {escape(axis_name)})</text>'
            )
            lines.append(
                f'<line x1="{pad_x}" y1="{y_line}" x2="{width - pad_x}" y2="{y_line}" stroke="#cbd5e1" stroke-width="2"/>'
            )

            n = len(grp_sorted)
            step = (width - 2 * pad_x) / (n - 1) if n > 1 else 0
            for i, c in enumerate(grp_sorted):
                x = pad_x + i * step if n > 1 else width / 2
                col = COLORS.get(c["verdict"], "#64748b")
                val_txt = f"{axis_name}={c['axis_value']}"
                ver_txt = str(c["verdict"])
                lines.append(f'<circle cx="{x:.1f}" cy="{y_line}" r="13" fill="{col}"/>')
                lines.append(
                    f'<text x="{x:.1f}" y="{y_line + 30}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#0f172a">{escape(val_txt)}</text>'
                )
                lines.append(
                    f'<text x="{x:.1f}" y="{y_line + 45}" text-anchor="middle" font-family="sans-serif" font-size="10" font-weight="bold" fill="{col}">{escape(ver_txt)}</text>'
                )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"
