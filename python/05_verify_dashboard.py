"""Check the H1 2026 Power BI export against saved or rebuilt registration counts.

No third-party dependencies. Do not round before computing percentage-point gaps.
All expected readings are transcribed constants from the fixed report snapshot.
"""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MB = "MERCEDES-BENZ"
PEERS = ("BMW", "AUDI", "VOLVO", "TESLA", "PORSCHE", "LEXUS")
DATES = ("2025-01-01", "2025-04-01", "2025-07-01", "2025-10-01", "2026-01-01", "2026-04-01")


def read(folder, number, key):
    (path,) = folder.glob(f"{number:02}_*.csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    table = {row[key]: row for row in rows}
    if not rows or len(table) != len(rows):
        raise ValueError(f"Empty input or duplicate keys in {path.name}")
    return table


def change(current, prior):
    return (current - prior) * 100 / prior


def verify(folder):
    quarterly = read(folder, 3, "quarter_start")
    makes = read(folder, 5, "Manufacturer")
    electric = read(folder, 18, "make_standardised")
    models = read(folder, 19, "generic_model_standardised")
    fuel = read(folder, 20, "generic_model_standardised")
    quarters_bev = read(folder, 21, "Quarter")
    with (ROOT / "outputs" / "uk_control_sql.csv").open(encoding="utf-8-sig") as stream:
        controls = list(csv.DictReader(stream))
    if len(controls) != 6 or tuple(sorted(quarterly)) != DATES:
        raise ValueError("Quarter coverage differs from the six-quarter release.")
    if tuple(sorted(row["quarter_start"] for row in controls)) != DATES:
        raise ValueError("SQL controls do not cover the same quarters.")
    for row in controls:
        if int(row["known_units"]) != int(quarterly[row["quarter_start"]]["UK Registrations"]):
            raise ValueError("Quarterly SQL control mismatch")
        if any(int(row[k]) for k in ("suppressed_cells", "unresolved", "not_applicable")):
            raise ValueError("Review the SQL status counts.")

    def volumes(table, field):
        return {k: int(row[field]) for k, row in table.items()}

    prior, current = [volumes(makes, f"H1 {y} Registrations") for y in (2025, 2026)]
    ev0, ev1 = [volumes(electric, f"H1 {y} BEV Registrations") for y in (2025, 2026)]
    uk0, uk1 = sum(prior.values()), sum(current.values())
    m0, m1 = prior[MB], current[MB]
    b0, b1 = ev0[MB], ev1[MB]
    u0, u1 = sum(ev0.values()), sum(ev1.values())
    q_uk = [int(quarterly[q]["UK Registrations"]) for q in DATES]
    q_mb = [int(quarterly[q]["Mercedes-Benz Registrations"]) for q in DATES]
    q_uk_bev = [int(quarters_bev[q]["UK BEV"]) for q in sorted(quarters_bev)]
    q_mb_bev = [int(quarters_bev[q]["Mercedes-Benz BEV"]) for q in sorted(quarters_bev)]
    labels = tuple(f"{d[:4]}Q{1 + (int(d[5:7]) - 1) // 3}" for d in DATES)
    if tuple(sorted(quarters_bev)) != labels:
        raise ValueError("BEV coverage mismatch.")
    for series, old, new in (
        (q_uk, uk0, uk1),
        (q_mb, m0, m1),
        (q_uk_bev, u0, u1),
        (q_mb_bev, b0, b1),
    ):
        if (sum(series[:2]), sum(series[-2:])) != (old, new):
            raise ValueError("Half-year and quarterly volumes do not agree.")
    model_totals = volumes(models, "H1 2026 Registrations")
    model_bev = volumes(models, "H1 2026 BEV Registrations")
    if (sum(model_totals.values()), sum(model_bev.values())) != (m1, b1):
        raise ValueError("Model totals do not match Mercedes-Benz figures.")
    if set(fuel) != set(models):
        raise ValueError("Model and powertrain lists differ.")
    for name, row in fuel.items():
        counts = sum(
            int(row[k])
            for k in ("BEV", "Conventional ICE", "Non-Plug-in Hybrid", "Other", "Plug-in Hybrid")
        )
        if (
            counts != model_totals[name]
            or int(row["Total Registrations"]) != counts
            or int(row["BEV"]) != model_bev[name]
        ):
            raise ValueError(f"Model powertrain totals differ for {name}")

    growth = change(m1, m0)
    uk_growth = change(uk1, uk0)
    share = 100 * m1 / uk1
    leader = max(PEERS, key=current.get)
    benchmark = change(sum(current[k] for k in PEERS), sum(prior[k] for k in PEERS))
    rank = 1 + sum(v > m1 for v in current.values())
    cards, detail = [], []

    def compare(target, page, label, number, expected, unit="units", places=0):
        actual = f"{number:.{places}f}"
        shown = f"{expected:.{places}f}"
        target.append([page, label, unit, actual, shown, "PASS" if actual == shown else "REVIEW"])

    compare(cards, 1, "UK registrations", uk1, 1170318)
    compare(cards, 1, "Mercedes-Benz registrations", m1, 51833)
    compare(cards, 1, "Mercedes-Benz share", share, 4.43, "%", 2)
    compare(cards, 1, "Mercedes-Benz growth", growth, 5.82, "%", 2)
    compare(cards, 1, "UK growth", uk_growth, 9.83, "%", 2)
    compare(cards, 2, "Mercedes-Benz registrations", m1, 51833)
    compare(cards, 2, "Mercedes-Benz share", share, 4.43, "%", 2)
    compare(cards, 2, "UK rank", rank, 7, "rank")
    compare(cards, 2, "Gap to BMW", m1 - current[leader], -13125)
    compare(cards, 2, "Growth gap vs six peers", growth - benchmark, 0.61, "pp", 2)
    compare(cards, 3, "Mercedes-Benz BEV registrations", b1, 11794)
    compare(cards, 3, "Mercedes-Benz BEV growth", change(b1, b0), 16.65, "%", 2)
    compare(cards, 3, "Mercedes-Benz share of UK BEVs", 100 * b1 / u1, 4.14, "%", 2)
    compare(cards, 3, "BEV mix within Mercedes-Benz", 100 * b1 / m1, 22.75, "%", 2)
    compare(cards, 3, "BEV mix within UK market", 100 * u1 / uk1, 24.34, "%", 2)
    compare(detail, 1, "Share movement", share - 100 * m0 / uk0, -0.17, "pp", 2)
    compare(detail, 1, "Growth gap vs UK", growth - uk_growth, -4.01, "pp", 2)
    for i in range(2):
        compare(
            detail,
            1,
            f"Q{i + 1} Mercedes-Benz growth",
            change(q_mb[i + 4], q_mb[i]),
            (5.27, 6.54)[i],
            "%",
            2,
        )
        compare(
            detail, 1, f"Q{i + 1} UK growth", change(q_uk[i + 4], q_uk[i]), (6.51, 13.98)[i], "%", 2
        )
    compare(detail, 2, "Active make labels", sum(v > 0 for v in current.values()), 146, "makes")
    top8 = {
        "VOLKSWAGEN": (95003, -1.07),
        "BMW": (64958, -0.74),
        "KIA": (62819, -0.43),
        "AUDI": (61184, 0.06),
        "FORD": (58794, -0.69),
        "TOYOTA": (54887, -0.35),
        MB: (51833, -0.17),
        "VAUXHALL": (49247, -0.21),
    }
    if leader != "BMW" or sorted(current, key=current.get, reverse=True)[:8] != list(top8):
        raise ValueError("Peer leader or top eight make order differs.")
    for name, (count, movement) in top8.items():
        compare(detail, 2, name + " registrations", current[name], count)
        compare(
            detail,
            2,
            name + " share change",
            100 * (current[name] / uk1 - prior[name] / uk0),
            movement,
            "pp",
            2,
        )
    for name, rate in {"AUDI": 11.10, MB: 5.82, "BMW": -3.10}.items():
        compare(detail, 2, name + " YoY", change(current[name], prior[name]), rate, "%", 2)
    for label, value, reading in [
        ("BEV growth gap", change(b1, b0) - change(u1, u0), -9.96),
        ("BEV market share movement", 100 * (b1 / u1 - b0 / u0), -0.35),
        ("Mercedes-Benz mix movement", 100 * (b1 / m1 - b0 / m0), 2.11),
        ("UK mix movement", 100 * (u1 / uk1 - u0 / uk0), 3.23),
        ("BEV mix gap", 100 * (b1 / m1 - u1 / uk1), -1.59),
    ]:
        compare(detail, 3, label, value, reading, "pp", 2)
    e_top = {"TESLA": 27734, "BYD": 18294, "KIA": 18220, "FORD": 16703, "VOLKSWAGEN": 16480}
    m_top = {
        MB + " " + k + " CLASS": v
        for k, v in [("CLA", 11229), ("A", 6741), ("GLC", 6677), ("GLA", 5321), ("C", 2860)]
    }
    for series, top, suffix in [(ev1, e_top, " BEVs"), (model_totals, m_top, " registrations")]:
        if sorted(series, key=series.get, reverse=True)[:5] != list(top):
            raise ValueError("Top-five order differs.")
        for name, number in top.items():
            compare(detail, 3, name + suffix, series[name], number)
    for i, label in enumerate(labels):
        compare(
            detail,
            3,
            label + " MB BEV mix",
            100 * q_mb_bev[i] / q_mb[i],
            [22.1, 18.8, 24.6, 29.9, 21.5, 24.3][i],
            "%",
            1,
        )
        compare(
            detail,
            3,
            label + " UK BEV mix",
            100 * q_uk_bev[i] / q_uk[i],
            [20.3, 22.2, 22.7, 27.1, 21.8, 27.3][i],
            "%",
            1,
        )
    return cards, detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuilt", action="store_true", help="Use newly generated tables from build/outputs."
    )
    args = parser.parse_args()
    folder = ROOT / ("build/outputs" if args.rebuilt else "outputs")
    cards, detail = verify(folder)
    dest = ROOT / "build" / ("rebuilt_checks" if args.rebuilt else "saved_checks")
    dest.mkdir(parents=True, exist_ok=True)
    for results, name in [(cards, "22_dashboard_cards.csv"), (detail, "23_dashboard_details.csv")]:
        with (dest / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Page", "Metric", "Unit", "Recalculated", "Power BI export", "Status"])
            writer.writerows(results)
        print(f"{name} - {sum(r[-1] == 'PASS' for r in results)}/{len(results)} match")
    if any(r[-1] != "PASS" for r in cards + detail):
        raise SystemExit("A dashboard value differs. See the review files.")
    print("Results written to", dest)


if __name__ == "__main__":
    main()
