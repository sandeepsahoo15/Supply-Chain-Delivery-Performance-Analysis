"""Check that Python, SQL and Excel give the same answers. Run from this folder:  python cross_check.py"""
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

PY, SQL = Path("results"), Path("sql/query_results")
book = load_workbook("excel/delivery_analysis.xlsx", data_only=True, read_only=True)
sheets = {name: list(book[name].iter_rows(max_row=80, values_only=True))
          for name in ["Summary", "Monthly", "Category", "Region", "Factors", "Checks"]}
rows = []


def compare(what, python, sql, excel):
    """Each argument maps a label to a number. Labels and numbers must all agree."""
    same = python.keys() == sql.keys() == excel.keys() and all(
        abs(python[k] - sql[k]) < 1e-6 and abs(python[k] - excel[k]) < 1e-6 for k in python)
    rows.append((what, len(python), "OK" if same else "DIFFERENT"))


def table(folder, name, key, columns=("deliveries", "late")):
    t = pd.read_csv(folder / f"{name}.csv", keep_default_na=False)
    if "enough_orders" in t and name == "category":
        t = t[t["enough_orders"] == 1]
    return {(r[key], c): float(r[c]) for _, r in t.iterrows() for c in columns}


def excel_table(sheet, key, deliveries, late):
    out = {}
    for r in sheets[sheet][4:]:
        if not r[key] or r[deliveries] is None:
            break
        out[(r[key], "deliveries")], out[(r[key], "late")] = float(r[deliveries]), float(r[late])
    return out


# Headline numbers
k = pd.read_csv(PY / "kpis.csv").set_index("kpi")["value"]
q3 = pd.read_csv(SQL / "q3_late_deliveries.csv").iloc[0]
q2 = pd.read_csv(SQL / "q2_orders_delivered.csv").set_index("order_status")["orders"]
q4 = pd.read_csv(SQL / "q4_stage_durations.csv").set_index(["stage", "order_group"])["median_days"]
s = {r[0]: r[1] for r in sheets["Summary"][4:15]}
labels = {"orders_placed": "Orders placed", "orders_delivered": "Orders delivered", "measurable_deliveries": "Deliveries we can measure",
          "late_deliveries": "Late deliveries", "late_rate": "Late rate", "overdue_undelivered": "Overdue and still undelivered",
          "on_time_rate_incl_overdue": "On-time rate counting overdue orders", "median_fulfilment_days": "Median fulfilment days",
          "median_transport_days": "Median transport days", "median_total_days": "Median total delivery days"}
sql = {n: float(q3[n]) for n in labels if n in q3}
sql |= {"orders_placed": float(pd.read_csv(SQL / "q1_orders_placed.csv").iloc[0, 0]), "orders_delivered": float(q2["delivered"])}
sql |= {f"median_{stage}_days": q4[stage, "all orders"] for stage in ["fulfilment", "transport", "total"]}
compare("Headline numbers", {n: k[n] for n in labels}, {n: sql[n] for n in labels}, {n: s[labels[n]] for n in labels})

# Late and on-time medians
d = pd.read_csv(PY / "durations.csv")
python = {(st, g): d.loc[i, c] for i, st in enumerate(["fulfilment", "transport", "total"])
          for g, c in [("on time", "median_on_time"), ("late", "median_late")]}
excel = {(r[0].lower(), g): r[c] for r in sheets["Summary"][19:22] for g, c in [("on time", 1), ("late", 2)]}
compare("Median days, late and on time", python, {key: q4[key] for key in python}, excel)

# Tables
compare("Monthly deliveries and late orders", table(PY, "monthly", "purchase_month"),
        table(SQL, "q3_late_by_month", "purchase_month"), excel_table("Monthly", 0, 2, 3))
compare("Category deliveries and late orders", table(PY, "category", "product_category"),
        table(SQL, "q5_late_by_category", "product_category"), excel_table("Category", 0, 1, 2))
compare("State deliveries and late orders", table(PY, "region", "customer_state"),
        table(SQL, "q6_late_by_state", "customer_state"), excel_table("Region", 1, 2, 3))
python = table(PY, "factors", "group")
f = {r[0]: r for r in sheets["Factors"] if isinstance(r[1], (int, float)) and r[0] not in ("Late", "On time")}
compare("Factor groups", python, table(SQL, "q7_factors", "group_name"),
        {(g, c): float(f[g][{"deliveries": 1, "late": 2}[c]]) for g, c in python})
names = {"RJ": "Rio de Janeiro", "SC": "Santa Catarina", "MG": "Minas Gerais", "SP": "São Paulo", "RS": "Rio Grande do Sul", "PR": "Paraná"}
python = table(PY, "similar_distance_states", "customer_state")
compare("States with sellers 300 to 500 km away", python, table(SQL, "q6_states_at_similar_distance", "customer_state"),
        {(g, c): float(f[names[g]][{"deliveries": 1, "late": 2}[c]]) for g, c in python})


def by_two(path):
    t = pd.read_csv(path)
    return {(r.month_group, r.handover, c): float(r[c]) for _, r in t.iterrows() for c in ("deliveries", "late")}


xl = {("Three worst months", "Handed over late"): "Worst months, late handover", ("Three worst months", "Handed over on time"): "Worst months, on-time handover",
      ("All other months", "Handed over late"): "Other months, late handover", ("All other months", "Handed over on time"): "Other months, on-time handover"}
python = by_two(PY / "handover_by_month_group.csv")
compare("Handover within month groups", python, by_two(SQL / "q7_handover_by_month_group.csv"),
        {(m, h, c): float(f[xl[m, h]][{"deliveries": 1, "late": 2}[c]]) for m, h, c in python})
p = pd.read_csv(PY / "reviews.csv").set_index("is_late")
q = pd.read_csv(SQL / "q7_reviews.csv").set_index("delivery")
e = {r[0]: r for r in sheets["Factors"] if r[0] in ("Late", "On time")}
cols = ["reviewed_orders", "average_score", "share_1_or_2_stars"]
compare("Review scores", {(g, c): p.loc[v, c] for g, v in [("Late", 1), ("On time", 0)] for c in cols},
        {(g, c): q.loc[g, c] for g in ["Late", "On time"] for c in cols},
        {(g, c): e[g][i + 1] for g in ["Late", "On time"] for i, c in enumerate(cols)})
rows.append(("Excel's own checks", 7, "OK" if [r[3] for r in sheets["Checks"][4:11]] == ["OK"] * 7 else "DIFFERENT"))

result = pd.DataFrame(rows, columns=["compared", "values", "result"])
result.to_csv(PY / "cross_check.csv", index=False)
print(result.to_string(index=False))
