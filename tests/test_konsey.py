import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from konsey import allocate, debate, parse, tally


class TestCouncil(unittest.TestCase):
    def test_rounding(self):
        for n in (1, 11, 999, 1001):
            self.assertEqual(sum(allocate(n, [67, 13, 20])), n)
        self.assertEqual(allocate(101, [50, 25, 25]), [51, 25, 25])

    def test_bad_mix(self):
        for ratio in ([99, 2, -1], [0, 20, 79], [True, 0, 99], [], None):
            with self.assertRaises(ValueError):
                allocate(100, ratio)

    def test_quorum(self):
        for votes, expected in [
            ("AAAB", "A"),
            ("AABB", None),
            ("AAABB", None),
            ("AAAAB", "A"),
        ]:
            self.assertEqual(
                tally({i: {"oy": v} for i, v in enumerate(votes)}), expected
            )
        self.assertIsNone(tally({1: {"oy": "CEKIMSER"}}))

    def test_invalid_target(self):
        with self.assertRaises(ValueError):
            parse(
                json.dumps(
                    dict(
                        oneri="a",
                        gerekce="b",
                        risk="c",
                        deney="d",
                        oy="A",
                        elestiri="e",
                        yanit="f",
                        degisim="g",
                        hedef="self",
                    )
                ),
                {"A": {}},
                None,
                {"other"},
            )

    def simulate(self, votes, report=None):
        calls = []
        names = ["Codex", "Claude", "Gemini", "Evren/test"]

        def fake(n, p, deep):
            calls.append(n)
            if n == "Codex" and "Türkçe özetle" in p:
                return "özet"
            context = json.loads(p.split("\n", 1)[1])
            past = context["son_turlar"]
            i = names.index(n)
            reply = dict(oneri=n, gerekce="g", risk="r", deney="d")
            if past:
                self.assertEqual(set(past[-1]), set(names))
                reply.update(
                    hedef=names[i - 1],
                    elestiri="e",
                    yanit="y",
                    degisim="d",
                    oy=votes[context["tur"] - 2][i],
                )
            else:
                reply.update(oran=[65, 15, 20])
            return json.dumps(reply)

        with redirect_stdout(io.StringIO()):
            result = debate("test", names, 4, 1001, True, fake, report)
        return result, len(calls)

    def test_stability(self):
        self.assertEqual(self.simulate(["AAAB", "AAAA"]), ("A", 13))

    def test_no_quorum(self):
        self.assertEqual(self.simulate(["AAAA", "BBBB", "ABAB"]), (None, 17))

    def test_failure(self):
        with redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
            debate("test", ["a", "b"], call=lambda *args: "{}")

    def test_private_report(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "report.json"
            self.simulate(["AAAB", "AAAA"], path)
            data = json.loads(path.read_text())
            self.assertEqual(data["karar"], "A")
            self.assertEqual(len(data["turlar"]), 3)
            self.assertEqual(path.stat().st_mode & 0o077, 0)
            with self.assertRaises(FileExistsError):
                self.simulate(["AAAB", "AAAA"], path)

    def test_tied_trials(self):
        from collections import Counter

        from konsey import shortlist

        self.assertEqual(shortlist("ABCD", Counter("ABBD")), ["B", "A", "D"])
