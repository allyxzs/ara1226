import argparse, json, sys
from .core import analyze, chart_svg, demo_line
from .server import serve

TITLES = {"en": "ARA 1226 — Industrial Production Consultant (demo, 2026-12-17)",
          "pt": "ARA 1226 — Consultor de Produção Industrial (demo, 2026-12-17)",
          "es": "ARA 1226 — Consultor de Producción Industrial (demo, 2026-12-17)"}
LABELS = {
    "en": ("bottleneck", "line", "demand", "takt", "suggestions"),
    "pt": ("gargalo", "linha", "demanda", "takt", "sugestões"),
    "es": ("cuello de botella", "línea", "demanda", "takt", "sugerencias"),
}


def show(summary, lang="en"):
    lang = lang if lang in TITLES else "en"
    b, line, demand, takt, sugg = LABELS[lang]
    print(TITLES[lang])
    for r in summary["stations"]:
        mark = " <-- " + b.upper() if r["is_bottleneck"] else ""
        print(f"- {r['name']:<12} cycle {r['cycle_s']:>5g}s x{r['machines']}  "
              f"avail {r['availability_pct']:g}%  scrap {r['scrap_pct']:g}%  "
              f"capacity {r['capacity_per_hour']:>6.1f}/h  util {r['utilization_pct']}%{mark}")
    print(f"{line} {summary['line_capacity_per_hour']}/h · {b}: {summary['bottleneck']} · "
          f"{demand} {summary['demand_per_hour']:g}/h · {takt} {summary['takt_s']}s · "
          f"{summary['units_per_shift']:g}/{summary['demand_per_shift']:g} per shift")
    print(sugg + ":")
    for s in summary["suggestions"]:
        print(f"  [{s['priority']}] {s['messages'][lang]}")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] in ("--version", "version"):
        print("ara1226 1.0.0"); return 0
    ap = argparse.ArgumentParser(prog="ara1226")
    ap.add_argument("cmd", nargs="?", default="demo",
                    choices=["demo", "diagnostico", "grafico", "serve"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "es"])
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        stations, demand, shift = demo_line()
        show(analyze(stations, demand, shift), a.lang); return 0
    if a.cmd == "diagnostico":
        if not a.arg:
            print("usage: ara1226 diagnostico exemplo/linha.json", file=sys.stderr); return 2
        with open(a.arg, encoding="utf-8") as f:
            data = json.load(f)
        show(analyze(data["stations"], data.get("demand_per_hour", 60),
                     data.get("shift_hours", 8)), a.lang); return 0
    if a.cmd == "grafico":
        out = a.arg or "assets/grafico.svg"
        stations, demand, shift = demo_line()
        with open(out, "w", encoding="utf-8") as f:
            f.write(chart_svg(stations, demand, shift))
        print("wrote", out); return 0
    if a.cmd == "serve":
        serve(); return 0
    return 2
