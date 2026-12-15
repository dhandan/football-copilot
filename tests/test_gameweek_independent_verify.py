"""Completely offline exact two-source source verification tests.

Use unchanged GW15 official full-time rows to fabricate ONLY TEST PROVIDER DATA.
No generated examples enter official forecast/results/manifest folders.
"""
from __future__ import annotations
import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd

from scripts.gameweek_independent_verify import (
    verify,parse_football_data,parse_espn,parse_open_matchday,FOOTBALL_DATA_URL,ESPN_URL)
from scripts.score_gameweek_four_way import ROOT


class IndependentVerificationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        src=ROOT/"data/live/results/2026_27_gw15_results.csv"
        dst=self.root/"data/live/results/2026_27_gw15_results.csv"
        dst.parent.mkdir(parents=True)
        dst.write_bytes(src.read_bytes())
        data=pd.read_csv(dst)
        fd=[]
        events=[]
        for r in data.itertuples(index=False):
            date=pd.to_datetime(r.ActualKickoffUTC,utc=True)
            fd.append({"Date":date.tz_convert("Europe/London").strftime("%d/%m/%Y"),
                "HomeTeam":r.HomeTeam,"AwayTeam":r.AwayTeam,
                "FTHG":int(r.ActualHomeGoals),"FTAG":int(r.ActualAwayGoals),
                "FTR":r.ActualResultCode})
            events.append({
                "date":date.isoformat(),
                "status":{"type":{"completed":True}},
                "competitions":[{"competitors":[
                    {"homeAway":"home","team":{"displayName":r.HomeTeam},"score":str(int(r.ActualHomeGoals))},
                    {"homeAway":"away","team":{"displayName":r.AwayTeam},"score":str(int(r.ActualAwayGoals))}
                ]}]})
        self.fd=pd.DataFrame(fd)
        self.payload={"events":events}

    def streams(self):
        return self.fd.to_csv(index=False).encode(),json.dumps(self.payload).encode()

    def test_all_ten_sources_reconcile_without_network(self):
        m=verify(self.root,15,self.streams())
        self.assertEqual(len(m["fixture_results"]),10)
        self.assertEqual(len(m["sources"]),2)
        self.assertEqual({x["coverage"] for x in m["sources"]},{10})
        self.assertEqual(m["status"],"INDEPENDENT_10_OF_10_RECONCILED")
        self.assertFalse((self.root/"reports/gw15_independent_results_manifest.json").exists())

    def test_external_provider_score_disagreement_rejected(self):
        self.payload["events"][0]["competitions"][0]["competitors"][0]["score"]="99"
        with self.assertRaisesRegex(ValueError,"ESPN independent verification incomplete"):
            verify(self.root,15,self.streams())

    def test_external_provider_missing_match_rejected(self):
        self.payload["events"].pop()
        with self.assertRaisesRegex(ValueError,"missing 1/10"):
            verify(self.root,15,self.streams())

    def test_football_data_score_disagreement_rejected(self):
        self.fd.loc[0,"FTHG"]=99
        self.fd.loc[0,"FTR"]="H"
        with self.assertRaisesRegex(ValueError,"Football-Data independent verification incomplete"):
            verify(self.root,15,self.streams())

    def test_incorrect_football_data_outcome_rejected(self):
        self.fd.loc[0,"FTR"]="X"
        with self.assertRaisesRegex(ValueError,"contradicts goals"):
            parse_football_data(self.fd.to_csv(index=False).encode())

    def test_espn_unfinished_match_not_credited(self):
        self.payload["events"][0]["status"]["type"]["completed"]=False
        with self.assertRaisesRegex(ValueError,"missing 1/10"):
            verify(self.root,15,self.streams())

    def test_espn_duplicate_conflict_rejected(self):
        extra=json.loads(json.dumps(self.payload["events"][0]))
        extra["competitions"][0]["competitors"][0]["score"]="55"
        self.payload["events"].append(extra)
        with self.assertRaisesRegex(ValueError,"Conflicting external scores"):
            parse_espn(self.streams()[1])

    def test_fallback_rejects_football_data_derived_rows(self):
        rows=[{"date":"2026-12-12","home":"Arsenal","away":"Chelsea",
               "ft_home":2,"ft_away":1,"source":"fd.co.uk"}]
        self.assertEqual(parse_open_matchday(pd.DataFrame(rows).to_csv(index=False).encode()),{})

    def test_fallback_accepts_truly_separate_publisher(self):
        rows=[{"date":"2026-12-12","home":"Manchester United","away":"Chelsea",
               "ft_home":2,"ft_away":1,"source":"fixturedl"}]
        checked=parse_open_matchday(pd.DataFrame(rows).to_csv(index=False).encode())
        self.assertEqual(checked[("2026-12-12","Man United","Chelsea")],(2,1))

    def test_both_original_source_urls_are_fixed(self):
        self.assertIn("football-data.co.uk",FOOTBALL_DATA_URL)
        self.assertIn("espn.com",ESPN_URL)


if __name__=="__main__":
    unittest.main()
