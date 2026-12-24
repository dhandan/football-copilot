"""Unattended 2026/27 H10. Only the separate evidence checkout is writable."""

import csv
import io
import json
import math
import os
import statistics
import subprocess
import sys
import time
from datetime import UTC, datetime
from functools import lru_cache
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path("ledger/reports/h10")
FPL = "https://fantasy.premierleague.com/api/"
PL = "https://sdp-prem-prod.premier-league-prod.pulselive.com/api/v2/matches/"
BRANCH = "h10-evidence-2026-27"
WEIGHTS = (
    0.0335383763744927,
    0.03539947683505504,
    0.019709438657438752,
    -0.002134459421950076,
)


def now():
    return datetime.now(UTC)


def stamp(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def check(condition, msg):
    if not condition:
        raise ValueError(msg)


def get(url, headers=None):
    with urlopen(
        Request(url, headers=headers or {"User-Agent": "FootballCopilot/1.0"}),
        timeout=12,
    ) as response:
        return json.load(response)


def save(name, doc):
    path = ROOT / (name + ".json")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as out:
        json.dump(
            dict(
                doc, recorded=now().isoformat(), revision=os.environ.get("GITHUB_SHA")
            ),
            out,
            sort_keys=True,
            indent=2,
            allow_nan=False,
        )
        out.write("\n")

    def git(*args):
        subprocess.run(["git", "-C", "ledger", *args], check=True)

    git("add", "--sparse", str(path.relative_to("ledger")))
    git("commit", "-m", "H10 " + name)
    git("push", "origin", "HEAD:refs/heads/" + BRANCH)


def read(name):
    path = ROOT / (name + ".json")
    return json.loads(path.read_text()) if path.exists() else None


def norm(p):
    check(len(p) == 3 and all(math.isfinite(x) and x > 0 for x in p), "Invalid vector")
    return [v / sum(p) for v in p]


def blend(m, k):
    return norm([0.4 * x + 0.6 * y for x, y in zip(m, k)])


def eligible(k):
    return 0.45 <= max(k) < 0.55 and k[1] < max(k)


def pick(p):
    return "HDA"[p.index(max(p))]


def market(row):
    return [float(row["Market" + s + "Probability"]) for s in ("Home", "Draw", "Away")]


def official(g):
    path = f"data/live/challenger_predictions/2026_27_gw{g:02d}_market_shadow_predictions.csv"
    if Path(path).exists():
        return list(csv.DictReader(Path(path).read_text().splitlines()))
    url = (
        "https://api.github.com/repos/"
        + os.environ["GITHUB_REPOSITORY"]
        + "/contents/"
        + path
        + "?ref=release/gw%02d-freeze" % g
    )
    try:
        with urlopen(
            Request(
                url,
                headers={
                    "Authorization": "Bearer " + os.environ["GH_TOKEN"],
                    "Accept": "application/vnd.github.raw+json",
                },
            ),
            timeout=15,
        ) as r:
            return list(csv.DictReader(io.StringIO(r.read().decode())))
    except HTTPError as err:
        if err.code != 404:
            raise
    return None


def require_key():
    key = os.getenv("ODDS_API_KEY")
    check(key, "ODDS_API_KEY unavailable")
    return key


def fallback(g, fixtures, boot, claim):
    # Reuse the production functions in memory. Supplement unarchived finished games only.
    import pandas as pd

    from scripts import run_gameweek_once as base

    t = pd.Timestamp(now())
    frame = base.get_fixtures(boot, fixtures, g)
    hist, _ = base.get_history(t)
    known = set(zip(hist.Season, hist.HomeTeam, hist.AwayTeam))
    teams = {x["id"]: base.team_name(x["name"]) for x in boot["teams"]}
    extra = []
    for f in fixtures:
        if (
            not f["finished"]
            or not f["kickoff_time"]
            or stamp(f["kickoff_time"]).date() >= t.date()
        ):
            continue
        h, a = teams[f["team_h"]], teams[f["team_a"]]
        if (base.SEASON, h, a) in known:
            continue
        x, y = f["team_h_score"], f["team_a_score"]
        extra.append(
            dict(
                Season=base.SEASON,
                Date=pd.Timestamp(f["kickoff_time"][:10]),
                HomeTeam=h,
                AwayTeam=a,
                FTHG=x,
                FTAG=y,
                FTR="H" if x > y else "A" if x < y else "D",
            )
        )
    if extra:
        hist = pd.concat([hist, pd.DataFrame(extra)]).sort_values("Date")
    model = base.model_forecasts(
        frame,
        hist,
        t,
        g,
        base.hashlib.sha256(
            Path("models/production_model_v2.pkl").read_bytes()
        ).hexdigest(),
    )
    key = require_key()
    save(claim, {"phase": "opening"})
    check(pd.Timestamp(now()) < frame.KickoffUTC.min(), "Opening too late")
    odds = base.market_forecasts(frame, t, g, key)
    odds["SnapshotTimestamp"] = now().isoformat()
    return base.blend_forecasts(model, odds, t, g).to_dict("records")


def baseline(rows, current):
    check(
        len(rows) == len(current) == 10
        and len({int(r["FixtureId"]) for r in rows}) == 10,
        "Incomplete GW",
    )
    out = {}
    for r in rows:
        i = int(r["FixtureId"])
        f = current[i]
        check(
            stamp(r["SnapshotTimestamp"]) < stamp(f["kickoff_time"])
            and not f["started"],
            "Invalid opening time",
        )
        k = market(r)
        check(abs(sum(k) - 1) < 1e-6 and min(k) > 0, "Invalid opening")
        m = norm([float(r[n + "Probability"]) for n in ("HomeWin", "Draw", "AwayWin")])
        out[str(i)] = dict(
            teams=[f["team_h"], f["team_a"]],
            names=[r["HomeTeam"], r["AwayTeam"]],
            code=f["code"],
            event=r["OddsEventId"],
            at=r["SnapshotTimestamp"],
            kickoff=f["kickoff_time"],
            model=m,
            market=k,
            fixed=blend(m, k),
            eligible=eligible(k),
        )
    return out


def starters(f, teams):
    data = get(PL + str(int(f["code"])) + "/lineups")
    ids = {
        int(x["teamId"]): sorted(int(p) for row in x["lineup"] for p in row)
        for x in data
    }
    xi = [ids[teams[f[side]]] for side in ("team_h", "team_a")]
    check(
        len(set(xi[0] + xi[1])) == 22 and all(len(x) == 11 for x in xi),
        "Incomplete or duplicate XI",
    )
    return xi


@lru_cache(None)
def past(g):
    return {e["id"]: e for e in get(FPL + f"event/{g}/live/")["elements"]}


def prior_prices(g):
    # Use the last pre-GW prices, exactly as in the historical replay.
    saved = read(f"gw{g}/opening")
    if saved and saved.get("prices"):
        return {int(i): v for i, v in saved["prices"].items()}
    for manifest in Path("data/live/players/h07_snapshots").glob("*/manifest.json"):
        if json.loads(manifest.read_text())["Gameweek"] == g:
            return {
                p["id"]: p["now_cost"]
                for p in json.loads(manifest.with_name("bootstrap.json").read_text())[
                    "elements"
                ]
            }
    raise ValueError("Missing prior price snapshot")


def features(xi, fixture, fixtures, boot):
    players = {e["code"]: e for e in boot["elements"]}
    by_id = {e["id"]: e for e in players.values()}
    vectors = []
    for team, codes in zip([fixture["team_h"], fixture["team_a"]], xi):
        check(all(players[c]["team"] == team for c in codes), "Player team mismatch")
        today = {players[c]["id"] for c in codes}
        games = sorted(
            [
                r
                for r in fixtures
                if r["finished"]
                and r["kickoff_time"] < fixture["kickoff_time"]
                and team in (r["team_h"], r["team_a"])
            ],
            key=lambda x: x["kickoff_time"],
        )[-5:]
        check(len(games) == 5, "Need five previous matches")
        prices = prior_prices(games[-1]["event"])
        rows = []
        for match in games:
            stats = {
                i: e["stats"]
                for i, e in past(match["event"]).items()
                if i in by_id
                and by_id[i]["team"] == team
                and any(z["fixture"] == match["id"] for z in e["explain"])
            }
            check(
                all(len(past(match["event"])[i]["explain"]) == 1 for i in stats),
                "Ambiguous double GW",
            )
            prior = {i for i, v in stats.items() if v["starts"] == 1}
            check(len(prior) == 11, "Cannot verify prior starters")
            same = today & prior
            rows.append(
                [
                    len(same),
                    sum(by_id[i]["element_type"] <= 2 for i in same),
                    (sum(prices[i] for i in today) - sum(prices[i] for i in prior))
                    / 10,
                    sum(
                        float(v["expected_goal_involvements"])
                        for i, v in stats.items()
                        if i not in today
                    ),
                ]
            )
        vectors.append([statistics.mean(x) for x in zip(*rows)])
    return [x - y for x, y in zip(*vectors)]


def adjusted(a, v):
    delta = sum(x * w for x, w in zip(v, WEIGHTS))
    return norm([a[0] * math.exp(delta), a[1], a[2] * math.exp(-delta)])


def odds(ids, key):
    from urllib.parse import urlencode

    query = urlencode(
        dict(
            apiKey=key,
            regions="uk",
            markets="h2h",
            oddsFormat="decimal",
            eventIds=",".join(ids),
        )
    )
    try:
        return get("https://api.the-odds-api.com/v4/sports/soccer_epl/odds/?" + query)
    except Exception:
        raise RuntimeError("Late odds unavailable, reservation consumed") from None


def closing(event, kick):
    check(stamp(event["commence_time"]) == kick, "Changed odds kickoff")
    prices = []
    for b in event["bookmakers"]:
        for m in b["markets"]:
            if m["key"] != "h2h":
                continue
            q = {x["name"]: float(x["price"]) for x in m["outcomes"]}
            row = [
                q.get(n, 0) for n in [event["home_team"], "Draw", event["away_team"]]
            ]
            if min(row) > 1:
                prices.append(row)
    check(prices, "No valid three-way market")
    return norm([1 / statistics.mean(x) for x in zip(*prices)]), len(prices)


def window(kick, group, fixtures, boot):
    slot = "windows/" + kick.strftime("%Y%m%dT%H%MZ")
    teams = {t["id"]: t["code"] for t in boot["teams"]}

    def lead():
        return (kick - now()).total_seconds()

    if read(slot + "/late") or read(slot + "/claim") or not 0 < lead() <= 82 * 60:
        return
    if lead() > 75 * 60:
        time.sleep(lead() - 75 * 60)
    lineups = {}
    for i, (f, b) in group.items():
        path = slot + "/xi-" + i
        rec = read(path)
        if not rec and lead() > 0:
            try:
                x = starters(f, teams)
            except Exception as err:
                print("::warning::XI unavailable", i, type(err).__name__)
                continue
            if lead() <= 0:
                return
            rec = dict(starters=x, at=now().isoformat())
            save(path, rec)
        if rec:
            lineups[i] = rec
    if lead() > 23 * 60:
        return
    vectors = {}
    for i, rec in lineups.items():
        try:
            vectors[i] = features(rec["starters"], group[i][0], fixtures, boot)
        except Exception as err:
            print("::warning::Missing XI history", i, type(err).__name__)
    if lead() > 15 * 60:
        time.sleep(lead() - 15 * 60)
    if lead() <= 0:
        return
    current = {str(f["id"]): f for f in get(FPL + "fixtures/")}
    ids = [
        i
        for i, (f, b) in group.items()
        if not current[i]["started"]
        and current[i]["kickoff_time"] == f["kickoff_time"]
        and current[i]["code"] == b["code"]
    ]
    if not ids or lead() <= 0:
        return
    key = require_key()
    save(slot + "/claim", {"ids": ids, "phase": "late"})
    if lead() <= 0:
        return
    events = {e["id"]: e for e in odds([group[i][1]["event"] for i in ids], key)}
    out = {}
    for i in ids:
        b = group[i][1]
        try:
            k, n = closing(events[b["event"]], kick)
        except (KeyError, ValueError, TypeError) as err:
            print("::warning::Missing late market", i, type(err).__name__)
            continue
        a = blend(b["model"], k)
        fav = b["market"].index(max(b["market"]))
        out[i] = dict(
            market=k,
            books=n,
            move=k[fav] - b["market"][fav],
            H10A=a,
            features=vectors.get(i),
            H10B=adjusted(a, vectors[i]) if i in vectors else None,
        )
    if lead() > 0:
        save(
            slot + "/late",
            dict(kickoff=kick.isoformat(), at=now().isoformat(), forecasts=out),
        )
    else:
        print("::warning::Late response excluded")


def evaluate(base, current):
    results = {}
    for i, b in base.items():
        f = current[i]
        kick = stamp(f["kickoff_time"])
        late = (
            read("windows/" + kick.strftime("%Y%m%dT%H%MZ") + "/late")
            if b["eligible"]
            else None
        )
        forecasts = {}
        if late and stamp(late["at"]) < kick and stamp(late["recorded"]) < kick:
            forecasts = late["forecasts"].get(i, {})
        h, a = f["team_h_score"], f["team_a_score"]
        y = "H" if h > a else "A" if h < a else "D"
        results[i] = dict(actual=y, eligible=b["eligible"], move=forecasts.get("move"))
        for method, p in [
            ("fixed", b["fixed"]),
            ("H10A", forecasts.get("H10A")),
            ("H10B", forecasts.get("H10B")),
        ]:
            if p:
                j = "HDA".index(y)
                results[i][method] = dict(
                    pick=pick(p),
                    correct=int(pick(p) == y),
                    loss=-math.log(p[j]),
                    brier=sum((x - int(z == j)) ** 2 for z, x in enumerate(p)),
                )
    summary = {}
    for method in ["H10A", "H10B"]:
        paired = [r for r in results.values() if method in r]
        summary[method] = {
            "covered": len(paired),
            "missed": [
                i for i, r in results.items() if r["eligible"] and method not in r
            ],
        }
        for label in ("fixed", method):
            if paired:
                summary[method][label] = {
                    k: statistics.mean(r[label][k] for r in paired)
                    for k in ["correct", "loss", "brier"]
                }
    return dict(summary=summary, results=results, source="FPL finished, shadow only")


def schedule(fixtures, clock):
    openings = []
    windows = {}
    finished = []
    for g in range(17, 39):
        prefix = f"gw{g}"
        if read(prefix + "/score"):
            continue
        curr = {str(f["id"]): f for f in fixtures if f["event"] == g}
        if not curr or any(not r["kickoff_time"] for r in curr.values()):
            continue
        start = min(stamp(r["kickoff_time"]) for r in curr.values())
        if start.year not in (2026, 2027) or start.date().isoformat() > "2027-06-30":
            continue
        snapshot = read(prefix + "/opening")
        if not snapshot:
            if (
                len(curr) == 10
                and 0 < (start - clock).total_seconds() <= 18 * 3600
                and not read(prefix + "/claim")
            ):
                openings.append((g, curr))
            continue
        base = snapshot["fixtures"]
        for i, b in base.items():
            f = curr.get(i)
            if (
                not f
                or [f["team_h"], f["team_a"]] != b["teams"]
                or f["code"] != b["code"]
            ):
                print("::warning::Rescheduled or changed fixture", i)
                continue
            kick = stamp(f["kickoff_time"])
            if (
                b["eligible"]
                and not f["started"]
                and 0 < (kick - clock).total_seconds() <= 82 * 60
            ):
                windows.setdefault(kick, {})[i] = (f, b)
        if all(
            i in curr
            and curr[i]["finished"]
            and curr[i]["code"] == b["code"]
            and curr[i]["team_h_score"] is not None
            and curr[i]["team_a_score"] is not None
            for i, b in base.items()
        ):
            finished.append((prefix, base, curr))
    return openings, windows, finished


def main(mode):
    fixtures = get(FPL + "fixtures/")
    openings, windows, finished = schedule(fixtures, now())
    print(
        "Opening",
        [g for g, _ in openings],
        "windows",
        list(windows),
        "score",
        [p for p, _, _ in finished],
    )
    if mode == "plan":
        for prefix, base, curr in finished:
            score = evaluate(base, curr)
            print(score["summary"])
            save(prefix + "/score", score)
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            if openings:
                print("opening=yes", file=out)
            if openings or windows:
                print("due=yes", file=out)
        return
    check(mode == "run", "Unknown action")
    boot = get(FPL + "bootstrap-static/")
    for kick, group in sorted(windows.items()):
        window(kick, group, fixtures, boot)
    for g, curr in openings:
        prefix = f"gw{g}"
        rows = official(g)
        source = "official"
        if rows is None:
            rows = fallback(g, fixtures, boot, prefix + "/claim")
            source = "standalone shadow"
        base = baseline(rows, {int(i): f for i, f in curr.items()})
        check(
            now() < min(stamp(b["kickoff"]) for b in base.values()),
            "Opening crossed kickoff",
        )
        save(
            prefix + "/opening",
            dict(
                source=source,
                fixtures=base,
                prices={p["id"]: p["now_cost"] for p in boot["elements"]},
            ),
        )
        print("Eligible", [b["names"] for b in base.values() if b["eligible"]])


if __name__ == "__main__":
    main(sys.argv[1])
