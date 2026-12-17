import json, os, re, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from producao_industrial.core import analyze, chart_svg, demo_line, station_capacity
from producao_industrial.web import PAGE

ROOT = os.path.join(os.path.dirname(__file__), "..")


class TestProducao(unittest.TestCase):
    def test_demo_bottleneck(self):
        stations, demand, shift = demo_line()
        s = analyze(stations, demand, shift)
        self.assertEqual(s["bottleneck"], "Painting")
        self.assertEqual(s["line_capacity_per_hour"], 49.5)
        self.assertFalse(s["meets_demand"])
        self.assertEqual(s["shortfall_per_hour"], 10.5)
        self.assertEqual(s["takt_s"], 60.0)
        self.assertEqual(s["units_per_shift"], 396)
        self.assertEqual(s["demand_per_shift"], 480)

    def test_capacity_formula(self):
        # 2 machines, 60s cycle, 90% availability, 10% scrap -> 97.2/h
        st = {"name": "X", "cycle_s": 60, "machines": 2,
              "availability_pct": 90, "scrap_pct": 10}
        self.assertAlmostEqual(station_capacity(st), 97.2, places=6)
        # defaults: 1 machine, 100% availability, no scrap
        self.assertEqual(station_capacity({"name": "Y", "cycle_s": 36}), 100.0)

    def test_utilization_and_what_if(self):
        stations, demand, shift = demo_line()
        s = analyze(stations, demand, shift)
        painting = next(r for r in s["stations"] if r["name"] == "Painting")
        self.assertTrue(painting["is_bottleneck"])
        self.assertEqual(painting["utilization_pct"], 121.3)
        self.assertEqual(s["what_if_extra_machine"]["station"], "Painting")
        self.assertEqual(s["what_if_extra_machine"]["new_line_capacity_per_hour"], 74.2)
        self.assertGreater(s["what_if_extra_machine"]["gain_pct"], 40)

    def test_suggestions_prioritized_and_localized(self):
        stations, demand, shift = demo_line()
        s = analyze(stations, demand, shift)
        priorities = [g["priority"] for g in s["suggestions"]]
        self.assertEqual(priorities, sorted(priorities))
        self.assertEqual(s["suggestions"][0]["code"], "bottleneck_below_demand")
        codes = {g["code"] for g in s["suggestions"]}
        self.assertIn("high_scrap", codes)
        self.assertIn("idle_capacity", codes)
        for g in s["suggestions"]:
            self.assertEqual(set(g["messages"]), {"en", "pt", "es"})
            self.assertTrue(all(g["messages"].values()))

    def test_balanced_line_meets_demand(self):
        stations = [{"name": "A", "cycle_s": 30, "machines": 1},
                    {"name": "B", "cycle_s": 40, "machines": 1}]
        s = analyze(stations, 50, 8)
        self.assertTrue(s["meets_demand"])
        self.assertEqual(s["bottleneck"], "B")
        self.assertEqual(s["shortfall_per_hour"], 0)

    def test_errors(self):
        with self.assertRaises(ValueError):
            analyze([], 60)
        with self.assertRaises(ValueError):
            analyze([{"name": "A", "cycle_s": 0}], 60)
        with self.assertRaises(ValueError):
            analyze([{"name": "A", "cycle_s": 10, "machines": 0}], 60)
        with self.assertRaises(ValueError):
            analyze([{"name": "A", "cycle_s": 10, "scrap_pct": 101}], 60)
        with self.assertRaises(ValueError):
            analyze([{"name": "A", "cycle_s": 10}, {"name": "A", "cycle_s": 20}], 60)
        with self.assertRaises(ValueError):
            analyze([{"name": "A", "cycle_s": 10}], 0)

    def test_chart_deterministic(self):
        stations, demand, shift = demo_line()
        svg = chart_svg(stations, demand, shift)
        self.assertEqual(svg, chart_svg(stations, demand, shift))
        self.assertIn("Painting", svg)
        self.assertIn("BOTTLENECK", svg)
        self.assertIn("demand 60/h", svg)

    def test_trilingual_page(self):
        for needle in ["en:{", "pt:{", "es:{", "localStorage", "ara1226-lang",
                       'data-lang="en"', 'data-lang="pt"', 'data-lang="es"',
                       'document.documentElement.lang']:
            self.assertIn(needle, PAGE)
        keys = ["title", "subtitle", "funnel", "funnelhint", "indicators",
                "linecap", "bottleneck", "takt", "demandkpi", "stations",
                "capacity", "utilization", "cycle", "machines", "availability",
                "scrap", "suggestions", "try", "tryhint", "analyze", "limits",
                "ok", "err", "perhour", "demandlabel", "selected", "whatif",
                "meets", "misses"]
        for key in keys:
            self.assertEqual(len(re.findall(r'(?<![A-Za-z])' + key + r':"', PAGE)), 3, key)
        # English is the default when no preference is saved
        self.assertIn('localStorage.getItem("ara1226-lang")||"en"', PAGE)

    def test_readmes(self):
        for f in ["README.md", "README.pt-BR.md", "README.es.md"]:
            with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
                txt = fh.read()
            for link in ["README.md", "README.pt-BR.md", "README.es.md",
                         "assets/demo.gif", "assets/print.png", "assets/grafico.svg",
                         "assets/logo.svg", "12260"]:
                self.assertIn(link, txt, f)

    def test_example_file(self):
        with open(os.path.join(ROOT, "exemplo/linha.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        s = analyze(data["stations"], data["demand_per_hour"], data["shift_hours"])
        self.assertEqual(s["bottleneck"], "Painting")
        self.assertEqual(len(s["stations"]), 5)


if __name__ == "__main__":
    unittest.main()
