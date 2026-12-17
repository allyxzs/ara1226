"""Core of ARA 1226: production-line bottleneck diagnosis.

Each station has a cycle time per unit (seconds), a number of parallel
machines/operators, availability (%) and scrap (%). Effective capacity is
machines * 3600 / cycle_s * availability * (1 - scrap). The line capacity is
the smallest station capacity (the bottleneck); utilization is demand over
capacity. Suggestions are prioritized and localized (en/pt/es).
"""
from xml.sax.saxutils import escape


def _num(value, field, station):
    try:
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(f"station {station!r}: {field} must be a number")


def validate(stations, demand_per_hour):
    if not stations:
        raise ValueError("no stations")
    if _num(demand_per_hour, "demand_per_hour", "-") <= 0:
        raise ValueError("demand_per_hour must be positive")
    seen = set()
    for s in stations:
        name = s.get("name")
        if not name:
            raise ValueError("station without name")
        if name in seen:
            raise ValueError(f"duplicate station: {name}")
        seen.add(name)
        if _num(s.get("cycle_s"), "cycle_s", name) <= 0:
            raise ValueError(f"station {name!r}: cycle_s must be positive")
        machines = s.get("machines", 1)
        if int(machines) != machines or int(machines) < 1:
            raise ValueError(f"station {name!r}: machines must be a positive integer")
        for field in ("availability_pct", "scrap_pct"):
            v = _num(s.get(field, 100 if field == "availability_pct" else 0), field, name)
            if not 0 <= v <= 100:
                raise ValueError(f"station {name!r}: {field} must be between 0 and 100")


def station_capacity(s):
    """Effective good units per hour for one station."""
    avail = float(s.get("availability_pct", 100)) / 100.0
    scrap = float(s.get("scrap_pct", 0)) / 100.0
    return int(s.get("machines", 1)) * 3600.0 / float(s["cycle_s"]) * avail * (1 - scrap)


def _suggestion(priority, code, station, en, pt, es):
    return {"priority": priority, "code": code, "station": station,
            "messages": {"en": en, "pt": pt, "es": es}}


def analyze(stations, demand_per_hour=60, shift_hours=8):
    validate(stations, demand_per_hour)
    demand = float(demand_per_hour)
    shift = float(shift_hours)
    if shift <= 0:
        raise ValueError("shift_hours must be positive")
    rows = []
    for s in stations:
        cap = station_capacity(s)
        rows.append({
            "name": s["name"], "cycle_s": float(s["cycle_s"]),
            "machines": int(s.get("machines", 1)),
            "availability_pct": float(s.get("availability_pct", 100)),
            "scrap_pct": float(s.get("scrap_pct", 0)),
            "capacity_per_hour": round(cap, 1),
            "utilization_pct": round(demand / cap * 100, 1) if cap else None,
            "headroom_per_hour": round(cap - demand, 1),
        })
    bottleneck = min(rows, key=lambda r: r["capacity_per_hour"])
    line_cap = bottleneck["capacity_per_hour"]
    for r in rows:
        r["is_bottleneck"] = r["name"] == bottleneck["name"]
        r["load_vs_bottleneck_pct"] = round(line_cap / r["capacity_per_hour"] * 100, 1) \
            if r["capacity_per_hour"] else None
    # What-if: one extra machine/operator at the bottleneck.
    b_src = next(s for s in stations if s["name"] == bottleneck["name"])
    boosted = dict(b_src, machines=int(b_src.get("machines", 1)) + 1)
    new_bottleneck_cap = round(station_capacity(boosted), 1)
    others = [r["capacity_per_hour"] for r in rows if r["name"] != bottleneck["name"]]
    new_line_cap = min([new_bottleneck_cap] + others) if others else new_bottleneck_cap

    suggestions = []
    if line_cap < demand:
        shortfall = round(demand - line_cap, 1)
        suggestions.append(_suggestion(
            1, "bottleneck_below_demand", bottleneck["name"],
            f"Bottleneck {bottleneck['name']} makes {line_cap}/h, {shortfall}/h short of demand "
            f"({demand:g}/h). Adding one machine/operator there lifts the line to {new_line_cap}/h.",
            f"O gargalo {bottleneck['name']} faz {line_cap}/h, faltam {shortfall}/h para a demanda "
            f"({demand:g}/h). Uma máquina/operador a mais ali eleva a linha a {new_line_cap}/h.",
            f"El cuello de botella {bottleneck['name']} hace {line_cap}/h, faltan {shortfall}/h para la "
            f"demanda ({demand:g}/h). Una máquina/operador más allí eleva la línea a {new_line_cap}/h."))
    elif bottleneck["utilization_pct"] >= 85:
        suggestions.append(_suggestion(
            1, "bottleneck_tight", bottleneck["name"],
            f"Bottleneck {bottleneck['name']} runs at {bottleneck['utilization_pct']}% of capacity: "
            "little slack for breakdowns or demand peaks. Plan capacity or buffer stock.",
            f"O gargalo {bottleneck['name']} opera a {bottleneck['utilization_pct']}% da capacidade: "
            "pouca folga para quebras ou picos. Planeje capacidade ou estoque de segurança.",
            f"El cuello de botella {bottleneck['name']} opera al {bottleneck['utilization_pct']}% de su "
            "capacidad: poco margen ante averías o picos. Planifica capacidad o stock de seguridad."))
    for r in rows:
        if r["scrap_pct"] >= 3:
            suggestions.append(_suggestion(
                2, "high_scrap", r["name"],
                f"{r['name']} scraps {r['scrap_pct']:g}% of units; cutting scrap recovers capacity "
                "without new machines. Investigate root causes first.",
                f"{r['name']} descarta {r['scrap_pct']:g}% das unidades; reduzir o refugo recupera "
                "capacidade sem máquinas novas. Investigue as causas-raiz primeiro.",
                f"{r['name']} desecha el {r['scrap_pct']:g}% de las unidades; reducir el desecho recupera "
                "capacidad sin máquinas nuevas. Investiga primero las causas raíz."))
        if r["availability_pct"] < 85:
            suggestions.append(_suggestion(
                2, "low_availability", r["name"],
                f"{r['name']} availability is {r['availability_pct']:g}%: planned maintenance and "
                "setup reduction (SMED) usually pay back faster than extra capacity.",
                f"A disponibilidade de {r['name']} é {r['availability_pct']:g}%: manutenção planejada e "
                "redução de setup (SMED) costumam pagar mais rápido que capacidade extra.",
                f"La disponibilidad de {r['name']} es del {r['availability_pct']:g}%: el mantenimiento "
                "planificado y la reducción de setup (SMED) suelen rendir antes que capacidad extra."))
    idle = [r for r in rows if not r["is_bottleneck"] and r["load_vs_bottleneck_pct"] is not None
            and r["load_vs_bottleneck_pct"] < 50]
    for r in idle:
        suggestions.append(_suggestion(
            3, "idle_capacity", r["name"],
            f"{r['name']} would idle at {r['load_vs_bottleneck_pct']}% load once the line runs at "
            "bottleneck pace: rebalance tasks or move an operator to the bottleneck.",
            f"{r['name']} ficaria a {r['load_vs_bottleneck_pct']}% de carga no ritmo do gargalo: "
            "rebalanceie tarefas ou mova um operador para o gargalo.",
            f"{r['name']} quedaría al {r['load_vs_bottleneck_pct']}% de carga al ritmo del cuello de "
            "botella: reequilibra tareas o mueve un operador al cuello de botella."))
    if not suggestions:
        suggestions.append(_suggestion(
            3, "balanced", bottleneck["name"],
            "Line looks balanced against demand; keep monitoring cycle times and scrap.",
            "A linha parece balanceada frente à demanda; siga monitorando tempos de ciclo e refugo.",
            "La línea parece equilibrada frente a la demanda; sigue vigilando ciclos y desecho."))
    suggestions.sort(key=lambda s: s["priority"])

    return {
        "agent": "ara1226", "date": "2026-12-17",
        "demand_per_hour": demand, "shift_hours": shift,
        "takt_s": round(3600.0 / demand, 1),
        "line_capacity_per_hour": line_cap,
        "bottleneck": bottleneck["name"],
        "meets_demand": line_cap >= demand,
        "shortfall_per_hour": round(max(demand - line_cap, 0), 1),
        "units_per_shift": round(line_cap * shift, 0),
        "demand_per_shift": round(demand * shift, 0),
        "what_if_extra_machine": {
            "station": bottleneck["name"],
            "new_line_capacity_per_hour": new_line_cap,
            "gain_pct": round((new_line_cap - line_cap) / line_cap * 100, 1) if line_cap else None,
        },
        "stations": rows,
        "suggestions": suggestions,
    }


def demo_line():
    """Fictional fixed demo line (reference date 2026-12-17)."""
    stations = [
        {"name": "Cutting", "cycle_s": 45, "machines": 2, "availability_pct": 92, "scrap_pct": 1.0},
        {"name": "Welding", "cycle_s": 90, "machines": 3, "availability_pct": 88, "scrap_pct": 2.5},
        {"name": "Painting", "cycle_s": 120, "machines": 2, "availability_pct": 85, "scrap_pct": 3.0},
        {"name": "Assembly", "cycle_s": 60, "machines": 4, "availability_pct": 95, "scrap_pct": 0.8},
        {"name": "Inspection", "cycle_s": 30, "machines": 2, "availability_pct": 97, "scrap_pct": 0.2},
    ]
    return stations, 60, 8


def chart_svg(stations, demand_per_hour=60, shift_hours=8):
    """Deterministic capacity bars with demand line; bottleneck highlighted."""
    s = analyze(stations, demand_per_hour, shift_hours)
    rows = s["stations"]
    max_cap = max([r["capacity_per_hour"] for r in rows] + [s["demand_per_hour"]]) or 1
    x0, width = 190, 600
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 460" role="img" '
           'aria-label="Station capacity versus demand">',
           '<rect width="880" height="460" fill="#04121f"/>',
           '<text x="40" y="46" font-family="monospace" font-size="23" font-weight="700" '
           'fill="#e0f2fe">ARA 1226 — Capacity per station (units/hour)</text>']
    for i, r in enumerate(rows):
        y = 84 + i * 68
        w = r["capacity_per_hour"] / max_cap * width
        color = "#fb7185" if r["is_bottleneck"] else "#38bdf8"
        out.append(f'<text x="40" y="{y + 26}" font-family="monospace" font-size="16" '
                   f'fill="#bae6fd">{escape(r["name"])}</text>')
        out.append(f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="36" rx="10" fill="{color}"/>')
        label = f'{r["capacity_per_hour"]:.1f}/h' + ("  BOTTLENECK" if r["is_bottleneck"] else "")
        out.append(f'<text x="{x0 + w + 12:.1f}" y="{y + 26}" font-family="monospace" '
                   f'font-size="15" fill="#e0f2fe">{label}</text>')
    dx = x0 + s["demand_per_hour"] / max_cap * width
    out.append(f'<line x1="{dx:.1f}" y1="70" x2="{dx:.1f}" y2="430" stroke="#facc15" '
               'stroke-width="3" stroke-dasharray="8 6"/>')
    out.append(f'<text x="{dx + 8:.1f}" y="66" font-family="monospace" font-size="15" '
               f'fill="#facc15">demand {s["demand_per_hour"]:g}/h</text>')
    out.append("</svg>")
    return "\n".join(out) + "\n"
