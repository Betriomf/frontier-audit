"""Pure-stdlib SVG renderer for Frontier Method cell verdicts."""
COLORS = {
    "CONFIRMADO": "#1b7f4b",
    "REFUTADO": "#c0392b",
    "NO_CONCLUYENTE": "#d48806",
    "EMPATE": "#2b6cb0",
}


def render_svg(cells: list[dict], title: str = "Frontier Method Map") -> str:
    ordered = [c for c in cells if c.get("axis_type") == "ordered"]
    n = max(len(ordered), 1)
    width, height = 720, 260
    pad_x = 60
    step = (width - 2 * pad_x) / max(n - 1, 1) if n > 1 else 0
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="' + str(width) + '" height="' + str(height) + '" viewBox="0 0 ' + str(width) + ' ' + str(height) + '">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="' + str(width / 2) + '" y="28" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold">' + title + '</text>',
        '<line x1="' + str(pad_x) + '" y1="130" x2="' + str(width - pad_x) + '" y2="130" stroke="#cbd5e1" stroke-width="2"/>',
    ]
    for i, c in enumerate(ordered):
        x = pad_x + (i * step if n > 1 else (width - 2 * pad_x) / 2)
        col = COLORS.get(c["verdict"], "#64748b")
        label = str(c["axis_name"]) + "=" + str(c["axis_value"])
        lines.append('<circle cx="' + f"{x:.1f}" + '" cy="130" r="14" fill="' + col + '"/>')
        lines.append('<text x="' + f"{x:.1f}" + '" y="165" text-anchor="middle" font-family="sans-serif" font-size="11">' + label + '</text>')
        lines.append('<text x="' + f"{x:.1f}" + '" y="182" text-anchor="middle" font-family="sans-serif" font-size="10" fill="' + col + '">' + str(c["verdict"]) + '</text>')
    lines.append("</svg>")
    return "\n".join(lines) + "\n"
