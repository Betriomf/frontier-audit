"""Strict validation for Frontier Audit Cell Schema v1.1."""

REQUIRED = {
    "schema_version", "cell_id", "study_id", "env_level", "independence",
    "retrospective", "axis_name", "axis_type", "axis_value", "axis_order",
    "comparator", "metric_def", "delta_min", "estimate",
    "ci_low", "ci_high", "interval_type", "verdict", "ots_status",
}
VALID_ENV = {"1_sim", "2_local", "3_lan", "4_wan"}
VALID_IND = {"original", "reproduction", "independent_replication"}
VALID_AXT = {"ordered", "categorical"}
VALID_ITV = {"deterministic", "ci_95", "bonferroni_simultaneous"}
VALID_CLAIM_DIR = {"effect_exceeds", "bound_holds"}
VALID_VER = {"CONFIRMADO", "REFUTADO", "NO_CONCLUYENTE", "EMPATE"}
VALID_OTS = {"pending", "anchored", "absent"}


def _is_num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def validate_cell(cell: dict, idx: int) -> list[str]:
    if not isinstance(cell, dict):
        return [f"line {idx}: cell must be a JSON object"]
    missing = REQUIRED - set(cell.keys())
    if missing:
        return [f"line {idx}: missing fields {sorted(missing)}"]
    cid = cell["cell_id"]
    errs = []
    if not isinstance(cid, str) or not cid:
        errs.append(f"line {idx}: cell_id must be a non-empty string")
    if not isinstance(cell["retrospective"], bool):
        errs.append(f"line {idx} ({cid}): retrospective must be a boolean")
    if not isinstance(cell["axis_order"], int) or isinstance(cell["axis_order"], bool):
        errs.append(f"line {idx} ({cid}): axis_order must be an integer")
    for k in ("delta_min", "estimate", "ci_low", "ci_high"):
        if not _is_num(cell[k]):
            errs.append(f"line {idx} ({cid}): {k} must be numeric")
    if errs:
        return errs

    if cell["env_level"] not in VALID_ENV:
        errs.append(f"line {idx} ({cid}): invalid env_level '{cell['env_level']}'")
    if cell["independence"] not in VALID_IND:
        errs.append(f"line {idx} ({cid}): invalid independence '{cell['independence']}'")
    if cell["axis_type"] not in VALID_AXT:
        errs.append(f"line {idx} ({cid}): invalid axis_type '{cell['axis_type']}'")
    if cell["interval_type"] not in VALID_ITV:
        errs.append(f"line {idx} ({cid}): invalid interval_type '{cell['interval_type']}'")
    if cell["verdict"] not in VALID_VER:
        errs.append(f"line {idx} ({cid}): invalid verdict '{cell['verdict']}'")
    if cell["ots_status"] not in VALID_OTS:
        errs.append(f"line {idx} ({cid}): invalid ots_status '{cell['ots_status']}'")

    claim_dir = cell.get("claim_direction", "effect_exceeds")
    if claim_dir not in VALID_CLAIM_DIR:
        errs.append(f"line {idx} ({cid}): invalid claim_direction '{claim_dir}'")

    if cell.get("retrospective") is False:
        prereg = cell.get("prereg_sha256", "")
        if not isinstance(prereg, str) or len(prereg) != 64 or any(c not in "0123456789abcdefABCDEF" for c in prereg):
            errs.append(f"line {idx} ({cid}): prospective cell (retrospective=false) requires valid 64-hex prereg_sha256")


    lo, hi, delta = cell["ci_low"], cell["ci_high"], cell["delta_min"]
    if lo > hi:
        errs.append(f"line {idx} ({cid}): ci_low ({lo}) > ci_high ({hi})")
    if claim_dir == "bound_holds":
        if cell["verdict"] == "CONFIRMADO" and not (hi <= delta):
            errs.append(f"line {idx} ({cid}): bound_holds CONFIRMADO requires ci_high ({hi}) <= delta_min ({delta})")
        if cell["verdict"] == "REFUTADO" and not (lo > delta):
            errs.append(f"line {idx} ({cid}): bound_holds REFUTADO requires ci_low ({lo}) > delta_min ({delta})")
    else:
        if cell["verdict"] == "CONFIRMADO" and not (lo > delta):
            errs.append(f"line {idx} ({cid}): CONFIRMADO requires ci_low ({lo}) > delta_min ({delta})")
        if cell["verdict"] == "REFUTADO" and not (hi <= delta):
            errs.append(f"line {idx} ({cid}): REFUTADO requires ci_high ({hi}) <= delta_min ({delta})")
    if cell["verdict"] == "EMPATE":
        margin = cell.get("equiv_margin")
        if not _is_num(margin) or margin < 0:
            errs.append(f"line {idx} ({cid}): EMPATE requires non-negative numeric equiv_margin")
        elif not (-margin <= lo and hi <= margin):
            errs.append(f"line {idx} ({cid}): EMPATE requires [{lo}, {hi}] inside [-{margin}, {margin}]")
    return errs


def check_duplicate_orders(cells: list[dict]) -> list[str]:
    seen, errs = set(), []
    for c in cells:
        if c.get("axis_type") != "ordered":
            continue
        key = (c.get("study_id"), c.get("env_level"), c.get("axis_name"), c.get("axis_order"))
        if key in seen:
            errs.append(f"duplicate axis_order={key[3]} for {key[0]} ({key[1]}, {key[2]})")
        seen.add(key)
    return errs


def canonical_sha256(rows, sort_key=None):
    """Return SHA-256 hex digest of canonically serialized JSON records."""
    import hashlib
    import json
    ordered = sorted(rows, key=sort_key) if sort_key else list(rows)
    payload = "".join(
        json.dumps(r, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
        for r in ordered
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
