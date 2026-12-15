"""Append auditable GW release pointers to living docs without changing old sections."""
from pathlib import Path

def publish(root: Path, gameweek: int, phase: str):
    root = Path(root)
    if phase not in ("freeze","cumulative"):
        raise ValueError("Only frozen pre-match or complete post-match may update docs")
    stamp = f"GW{gameweek:02d}-{phase.upper()}-RELEASE"
    if phase == "freeze":
        body=(f"## GW{gameweek:02d} official pre-match release\n\n"
              f"[Frozen GW{gameweek:02d} journal](docs/gameweeks/GW{gameweek:02d}.md). "
              f"Ten pre-match fixtures and genuine odds were frozen at their real timestamps; "
              f"the fixed 40/60 remains provisional primary, Model2 benchmark, market-only external, "
              f"adaptive v1.0 retired after GW15. **No actual results yet.**\n\n")
    else:
        body=(f"## GW{gameweek:02d} official post-match release\n\n"
              f"[Full source-audited GW{gameweek:02d} retrospective](docs/gameweeks/GW{gameweek:02d}_POSTMATCH.md), "
              f"[same-fixture cumulative scoring](data/live/evaluations/2026_27_gw06_gw{gameweek:02d}_comparable_summary.csv). "
              f"All ten results must independently reconcile; market-only remains an external comparator, "
              f"no model promotion/retune. The historical 1,100 OOT cohort is separate.\n\n")
    planned = []
    for path in (root/"README.md", root/"MODEL_CARD.md", root/"docs/index.md"):
        if not path.is_file():
            raise ValueError(f"Missing living documentation file {path}")
        original=path.read_text(encoding="utf-8")
        if stamp in original:
            raise FileExistsError(f"Documentation release {stamp} already recorded")
        if not original.startswith("# "):
            raise ValueError(f"Unexpected documentation header: {path}")
        relative_body = body.replace("docs/gameweeks/", "gameweeks/").replace(
            "data/live/", "../data/live/") if path.name=="index.md" else body
        replacement=(original.split("\n",1)[0] + "\n\n" +
                     f"<!-- {stamp} -->\n" + relative_body +
                     original.split("\n",1)[1].lstrip("\n"))
        planned.append((path,replacement))
    # Only modify once all three source docs and marker checks have passed.
    for path, new in planned:
        path.write_text(new,encoding="utf-8")
    return [path for path,_ in planned]
