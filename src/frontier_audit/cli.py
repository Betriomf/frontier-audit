"""CLI entrypoint for frontier-audit."""
import argparse, json, sys
from pathlib import Path
from .operator import compute_frontiers
from .plot import render_svg
from .schema import canonical_sha256, check_duplicate_orders, validate_cell


def _load(path: Path) -> tuple[list[dict], list[str]]:
    cells, errors = [], []
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        c = json.loads(line)
        errors.extend(validate_cell(c, i))
        cells.append(c)
    errors.extend(check_duplicate_orders(cells))
    return cells, errors


def _self_test() -> int:
    base = {
        "schema_version": "1.1", "cell_id": "c1", "study_id": "S1", "env_level": "1_sim",
        "independence": "original", "retrospective": True, "axis_name": "x", "axis_type": "ordered",
        "axis_value": 1, "axis_order": 1, "comparator": "base", "metric_def": "m",
        "delta_min": 0.5, "estimate": 0.9, "ci_low": 0.8, "ci_high": 1.0,
        "interval_type": "ci_95", "verdict": "CONFIRMADO", "ots_status": "absent",
    }
    c2 = dict(base, cell_id="c2", axis_value=2, axis_order=2, estimate=0.2, ci_low=0.1, ci_high=0.3, verdict="REFUTADO")
    assert len(compute_frontiers([base, c2])) == 1
    cat = dict(base, axis_type="categorical"), dict(c2, axis_type="categorical")
    assert compute_frontiers(list(cat)) == []
    nc = dict(c2, verdict="NO_CONCLUYENTE", ci_low=0.4, ci_high=0.6)
    assert compute_frontiers([base, nc])[0]["status"] == "ZONA_PENDIENTE"
    assert validate_cell(dict(base, ci_low=0.2), 1)
    assert check_duplicate_orders([base, dict(c2, axis_order=1)])
    tie_ok = dict(base, verdict="EMPATE", ci_low=-0.05, ci_high=0.05, equiv_margin=0.1)
    assert not validate_cell(tie_ok, 1)
    assert validate_cell(dict(tie_ok, ci_high=0.2), 1)
    # v0.3.0 tests: prereg_sha256, claim_direction='bound_holds', canonical_sha256
    assert validate_cell(dict(base, retrospective=False), 1)  # falta prereg_sha256 -> error
    valid_sha = "a" * 64
    assert not validate_cell(dict(base, retrospective=False, prereg_sha256=valid_sha), 1)
    bh_ok = dict(base, claim_direction="bound_holds", delta_min=0.36, estimate=0.30, ci_low=0.30, ci_high=0.30, verdict="CONFIRMADO")
    assert not validate_cell(bh_ok, 1)  # cota cumplida -> CONFIRMADO valido
    bh_bad = dict(bh_ok, ci_low=0.40, ci_high=0.40)
    assert validate_cell(bh_bad, 1)  # cota violada -> CONFIRMADO invalido
    assert canonical_sha256([{"b": 1, "a": 2}]) == canonical_sha256([{"a": 2, "b": 1}])
    print("OK: 12/12 frontier-audit self-tests passed.")
    return 0


def main() -> None:
    p = argparse.ArgumentParser(prog="frontier-audit")
    sub = p.add_subparsers(dest="cmd", required=True)
    p_chk = sub.add_parser("check", help="Validate JSONL registry and print transitions")
    p_chk.add_argument("registry", type=Path)
    p_plt = sub.add_parser("plot", help="Render an SVG frontier map")
    p_plt.add_argument("registry", type=Path)
    p_plt.add_argument("--out", type=Path, default=Path("frontier_map.svg"))
    sub.add_parser("self-test", help="Run built-in contract tests")
    args = p.parse_args()

    if args.cmd == "self-test":
        sys.exit(_self_test())

    cells, errors = _load(args.registry)
    if errors:
        print("ERRORS:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)

    if args.cmd == "check":
        trans = compute_frontiers(cells)
        print(f"OK: {len(cells)} valid cells | {len(trans)} transitions/pending zones")
        for t in trans:
            print(f"  [{t['status']}] {t['study_id']} ({t['axis_name']} {t['pair'][0]} -> {t['pair'][1]}): {t['verdicts'][0]} -> {t['verdicts'][1]}")
    elif args.cmd == "plot":
        args.out.write_text(render_svg(cells), encoding="utf-8")
        print(f"OK: SVG map written to {args.out}")
