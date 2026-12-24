"""Stage 5: the extra checks behind the insights and recommendations.

Run from this folder:  python insights_evidence.py
Needs pandas and matplotlib, and ../02-dataset-understanding/cleaned/ from Stage 2.
Writes tables to results/ and charts to charts/.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "02-dataset-understanding" / "cleaned"
RESULTS, CHARTS = HERE / "results", HERE / "charts"
RESULTS.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

BLUE, ORANGE, INK, GREY, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({
    "font.size": 10, "text.color": INK, "axes.edgecolor": "#c2c2c2",
    "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY,
    "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "grid.color": GRID, "grid.linewidth": 0.8, "axes.titleweight": "bold",
    "axes.titlesize": 12, "axes.titlelocation": "left", "axes.titlecolor": INK,
    "savefig.dpi": 200,
})

# Both groups of months were chosen after looking at the results.
DISRUPTED = ["2017-11", "2017-12", "2018-01", "2018-02", "2018-03"]
WORST = ["2017-11", "2018-02", "2018-03"]

orders = pd.read_csv(DATA / "orders_clean.csv", low_memory=False)
items = pd.read_csv(DATA / "order_items_clean.csv")
deliveries = orders[orders["is_measurable_delivery"] == 1].copy()
deliveries["is_late"] = deliveries["is_late"].astype(int)


def late_summary(data, by):
    """Deliveries, late orders and late rate for each group."""
    t = data.groupby(by, observed=True)["is_late"].agg(deliveries="size", late="sum")
    t["late_rate"] = t["late"] / t["deliveries"]
    return t.reset_index()


# 1. Rio de Janeiro: was it always worse, or only in some months?
deliveries["place"] = np.where(deliveries["customer_state"] == "RJ", "Rio de Janeiro", "All other states")
deliveries["period"] = np.where(deliveries["purchase_month"].isin(DISRUPTED), "Nov 2017 to Mar 2018", "All other months")

rio_period = late_summary(deliveries, ["period", "place"]).assign(orders_compared="All")
similar = deliveries[deliveries["distance_km"].between(300, 500)]
rio_similar = late_summary(similar, ["period", "place"]).assign(orders_compared="Seller 300 to 500 km away")
pd.concat([rio_period, rio_similar]).to_csv(RESULTS / "rio_by_period.csv", index=False)

trend = deliveries[deliveries["in_trend_window"] == 1]
rio_month = late_summary(trend, ["purchase_month", "place"])
rio_month.to_csv(RESULTS / "rio_by_month.csv", index=False)

fig, ax = plt.subplots(figsize=(9, 4.4))
wide = rio_month.pivot(index="purchase_month", columns="place", values="late_rate") * 100
x = np.arange(len(wide))
span = [wide.index.get_loc(m) for m in (DISRUPTED[0], DISRUPTED[-1])]
ax.axvspan(span[0] - 0.5, span[1] + 0.5, color="#f3f3f3", zorder=0)
for name, colour in [("All other states", BLUE), ("Rio de Janeiro", ORANGE)]:
    ax.plot(x, wide[name], color=colour, linewidth=2, marker="o", markersize=5, label=name)
for month in ["2017-11", "2018-03"]:
    i = wide.index.get_loc(month)
    for name in wide.columns:
        ax.annotate(f"{wide[name].iloc[i]:.0f}%", (i, wide[name].iloc[i]), xytext=(0, 8),
                    textcoords="offset points", ha="center", fontsize=9)
ax.set_xticks(x, wide.index, rotation=45, ha="right")
ax.set_ylim(0, 40)
ax.set_ylabel("Late rate (%)")
ax.set_xlabel("Month of purchase")
ax.grid(axis="y")
ax.legend(frameon=False, loc="upper left")
ax.set_title("Rio's late rate stood out mainly from November 2017 to March 2018")
fig.tight_layout()
fig.savefig(CHARTS / "1_rio_by_month.png")
plt.close(fig)

# 2. How review scores fall as the delay grows
bands = pd.cut(deliveries["days_late"], [-10_000, 0, 3, 7, 14, 10_000],
               labels=["On time", "1 to 3 days late", "4 to 7 days late", "8 to 14 days late", "Over 14 days late"])
reviewed = deliveries[deliveries["review_score"].notna()]
reviews = reviewed.groupby(bands, observed=True)["review_score"].agg(
    reviewed_orders="size", average_score="mean",
    share_1_or_2_stars=lambda s: (s <= 2).mean()).rename_axis("delay").reset_index()
reviews.to_csv(RESULTS / "reviews_by_delay.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 3.3))
y = np.arange(len(reviews))
ax.barh(y, reviews["average_score"], height=0.6, color=BLUE)
for i, score in enumerate(reviews["average_score"]):
    ax.text(score + 0.06, i, f"{score:.1f}", va="center", fontsize=9)
ax.set_yticks(y, reviews["delay"])
ax.invert_yaxis()
ax.tick_params(axis="y", length=0)
ax.set_xlim(0, 5)
ax.set_xlabel("Average review score (1 to 5 stars)")
ax.grid(axis="x")
ax.set_title("Review scores dropped sharply after three days late")
fig.tight_layout()
fig.savefig(CHARTS / "2_reviews_by_delay.png")
plt.close(fig)

# 3. Is late handover spread evenly across sellers? (orders with a single seller)
per_order = items.groupby("order_id")["seller_id"].agg(["nunique", "first"])
single = per_order.loc[per_order["nunique"] == 1, "first"].rename("seller_id")
handed = deliveries[deliveries["is_late_handover"].notna()].merge(single, left_on="order_id", right_index=True)
sellers = handed.groupby("seller_id").agg(
    deliveries=("order_id", "size"), late_handovers=("is_late_handover", "sum"),
    late_handover_rate=("is_late_handover", "mean"), late=("is_late", "sum"))
often_late = sellers[(sellers["deliveries"] >= 50) & (sellers["late_handover_rate"] >= 0.20)]
top50 = sellers.nlargest(50, "late_handovers")
rows = []
for name, group in [("All sellers", sellers), ("50 sellers with the most late handovers", top50),
                    ("50+ deliveries and at least 20% handed over late", often_late)]:
    rows.append({"seller_group": name, "sellers": len(group),
                 "share_of_deliveries": group["deliveries"].sum() / sellers["deliveries"].sum(),
                 "late_handovers": int(group["late_handovers"].sum()),
                 "share_of_late_handovers": group["late_handovers"].sum() / sellers["late_handovers"].sum()})
pd.DataFrame(rows).to_csv(RESULTS / "seller_concentration.csv", index=False)

# 4. How cautious were the delivery estimates?
promise = trend.groupby("purchase_month")[["promised_days", "total_days", "transport_days"]].median()
promise.to_csv(RESULTS / "promise_by_month.csv")

# 5. What-if arithmetic: late orders if a group had matched its comparison group.
#    These sizes overlap, so they must not be added together. They are not forecasts.
late_total = int(deliveries["is_late"].sum())


def matched(name, comparison, in_group, data=deliveries):
    group, rest = data[in_group], data[~in_group]
    fewer = group["is_late"].sum() - len(group) * rest["is_late"].mean()
    return {"group": name, "matched_to": comparison, "group_late_rate": group["is_late"].mean(),
            "comparison_late_rate": rest["is_late"].mean(), "fewer_late_orders": round(fewer),
            "late_rate_after": (late_total - fewer) / len(deliveries)}


known = deliveries[deliveries["is_late_handover"].notna()]
disrupted = deliveries[deliveries["period"] == "Nov 2017 to Mar 2018"]
what_if = pd.DataFrame([
    matched("Three worst months", "All other months", deliveries["purchase_month"].isin(WORST)),
    matched("Orders handed over late", "Orders handed over on time", known["is_late_handover"] == 1, known),
    matched("Rio de Janeiro, Nov 2017 to Mar 2018", "Other states, same months",
            disrupted["place"] == "Rio de Janeiro", disrupted),
])
what_if.to_csv(RESULTS / "what_if.csv", index=False)

# 6. Other figures quoted in the report
late = deliveries[deliveries["is_late"] == 1]
north_east = deliveries["customer_state"].isin(["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"])
other = pd.Series({
    "north_east_deliveries": north_east.sum(),
    "north_east_late": deliveries.loc[north_east, "is_late"].sum(),
    "north_east_late_rate": deliveries.loc[north_east, "is_late"].mean(),
    "north_east_median_distance_km": deliveries.loc[north_east, "distance_km"].median(),
    "late_handover_rate": known["is_late_handover"].mean(),
    "median_promised_days": deliveries["promised_days"].median(),
    "median_total_days": deliveries["total_days"].median(),
    "share_delivered_7_or_more_days_early": (deliveries["days_late"] <= -7).mean(),
    "average_days_late": late["days_late"].mean(),
    "median_days_late": late["days_late"].median(),
    "cancellation_rate": (orders["order_status"] == "canceled").mean(),
}, name="value").rename_axis("figure")
other.to_csv(RESULTS / "other_figures.csv")

assert len(deliveries) == 96_470 and late_total == 6_534, "Totals differ from Stage 2"
print("Done. Totals match Stage 2.")
