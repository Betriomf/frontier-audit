"""Frontier Operator F(G, A, v) with strict adjacency and 64-char SHA-256 provenance."""
import hashlib
from pathlib import Path


def compute_frontiers(cells: list[dict], op_sha: str | None = None) -> list[dict]:
    if op_sha is None:
        op_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    by_group = {}
    for c in cells:
        if c["axis_type"] != "ordered":
            continue
        key = (c["study_id"], c["env_level"], c["axis_name"])
        by_group.setdefault(key, []).append(c)

    transitions = []
    for (study_id, env, axis), grp in by_group.items():
        grp_sorted = sorted(grp, key=lambda x: x["axis_order"])
        for a, b in zip(grp_sorted, grp_sorted[1:]):
            if b["axis_order"] - a["axis_order"] != 1:
                continue
            va, vb = a["verdict"], b["verdict"]
            if {va, vb} == {"CONFIRMADO", "REFUTADO"}:
                status = "TRANSICION_RESUELTA"
            elif "NO_CONCLUYENTE" in (va, vb):
                status = "ZONA_PENDIENTE"
            else:
                continue
            transitions.append({
                "study_id": study_id, "env_level": env, "axis_name": axis,
                "cell_a": a["cell_id"], "cell_b": b["cell_id"],
                "pair": [a["axis_value"], b["axis_value"]],
                "verdicts": [va, vb], "status": status,
                "operator_sha256": op_sha,
            })
    return transitions
