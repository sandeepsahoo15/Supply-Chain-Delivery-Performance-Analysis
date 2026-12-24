"""Clean the Olist e-commerce dataset.

Usage: python clean_olist.py <folder with the 9 raw Olist CSVs> <output folder>

No order is deleted. Impossible values are blanked and flagged, so every
output can be reconciled with the raw files. The rules are explained in
data_dictionary.md.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAW, OUT = Path(sys.argv[1]), Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)


def read(name):
    # Text first: ZIP prefixes such as 01037 must keep their leading zero.
    return pd.read_csv(RAW / f"{name}.csv", encoding="utf-8-sig", dtype=str)


def flag(condition, known=None):
    """1 = yes, 0 = no, blank = cannot be measured."""
    result = condition.astype("Int64")
    return result if known is None else result.where(known)


def days(later, earlier):
    return ((later - earlier).dt.total_seconds() / 86400).round(3)


def distance_km(lat1, lng1, lat2, lng2):
    lat1, lng1, lat2, lng2 = map(np.radians, (lat1, lng1, lat2, lng2))
    a = (np.sin((lat2 - lat1) / 2) ** 2
         + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2)
    return (6371 * 2 * np.arcsin(np.sqrt(a))).round(1)


# ---------- Products ----------
products = read("olist_products_dataset").rename(columns={
    "product_name_lenght": "product_name_length",
    "product_description_lenght": "product_description_length",
})
english = read("product_category_name_translation").set_index(
    "product_category_name")["product_category_name_english"].to_dict()
# Two categories are missing from the translation file.
english["pc_gamer"] = "pc_gamer"
english["portateis_cozinha_e_preparadores_de_alimentos"] = (
    "portable_kitchen_food_preparers")
products["product_category"] = (
    products["product_category_name"].map(english).fillna("unknown"))
weight = pd.to_numeric(products["product_weight_g"])
products["product_weight_g"] = weight.where(weight > 0).astype("Int64")
products = products[["product_id", "product_category", "product_category_name",
                     "product_weight_g", "product_length_cm",
                     "product_height_cm", "product_width_cm",
                     "product_photos_qty"]]

# ---------- Locations: one point per ZIP prefix ----------
geo = read("olist_geolocation_dataset").drop_duplicates()
geo["lat"] = pd.to_numeric(geo["geolocation_lat"])
geo["lng"] = pd.to_numeric(geo["geolocation_lng"])
geo = geo[geo["lat"].between(-34, 6) & geo["lng"].between(-74, -34)]
points = geo.groupby("geolocation_zip_code_prefix")[["lat", "lng"]].median().round(5)

customers = read("olist_customers_dataset").merge(
    points, how="left", left_on="customer_zip_code_prefix", right_index=True
).rename(columns={"lat": "customer_lat", "lng": "customer_lng"})

sellers = read("olist_sellers_dataset").merge(
    points, how="left", left_on="seller_zip_code_prefix", right_index=True
).rename(columns={"lat": "seller_lat", "lng": "seller_lng"})
# A few city cells hold a number or an email address instead of a city.
sellers["seller_city"] = sellers["seller_city"].mask(
    sellers["seller_city"].str.contains(r"[\d@]", regex=True))

# ---------- Order items ----------
items = read("olist_order_items_dataset")
items["order_item_id"] = items["order_item_id"].astype(int)
items[["price", "freight_value"]] = items[["price", "freight_value"]].astype(float)
items["shipping_limit_date"] = pd.to_datetime(items["shipping_limit_date"])

seller_info = items.merge(sellers, on="seller_id", how="left",
                          validate="many_to_one")
per_order = seller_info.groupby("order_id").agg(
    item_count=("order_item_id", "size"),
    seller_count=("seller_id", "nunique"),
    items_value=("price", "sum"),
    freight_value=("freight_value", "sum"),
    last_shipping_limit=("shipping_limit_date", "max"),
    seller_state=("seller_state", "first"),
    seller_lat=("seller_lat", "first"),
    seller_lng=("seller_lng", "first"),
).round({"items_value": 2, "freight_value": 2}).reset_index()

# ---------- Reviews: the latest review for each order ----------
reviews = read("olist_order_reviews_dataset").sort_values(
    ["review_answer_timestamp", "review_id"]
).drop_duplicates("order_id", keep="last")[["order_id", "review_score"]]
reviews["review_score"] = reviews["review_score"].astype("Int64")

# ---------- Orders ----------
orders = read("olist_orders_dataset").rename(columns={
    "order_purchase_timestamp": "purchased_at",
    "order_approved_at": "approved_at",
    "order_delivered_carrier_date": "carrier_at",
    "order_delivered_customer_date": "delivered_at",
    "order_estimated_delivery_date": "estimated_date",
})
for column in ["purchased_at", "approved_at", "carrier_at", "delivered_at",
               "estimated_date"]:
    orders[column] = pd.to_datetime(orders[column])
data_end = orders[["purchased_at", "delivered_at"]].max().max().normalize()

orders = (orders
          .merge(customers, on="customer_id", how="left", validate="one_to_one")
          .merge(per_order, on="order_id", how="left", validate="one_to_one")
          .merge(reviews, on="order_id", how="left", validate="one_to_one"))
o = orders

o["purchase_month"] = o["purchased_at"].dt.strftime("%Y-%m")
o["in_trend_window"] = flag(o["purchase_month"].between("2017-01", "2018-08"))
o["is_delivered"] = flag(o["order_status"] == "delivered")

measurable = (o["order_status"] == "delivered") & o["delivered_at"].notna()
o["is_measurable_delivery"] = flag(measurable)
delivered_day = o["delivered_at"].dt.normalize()
o["is_late"] = flag(delivered_day > o["estimated_date"], measurable)
o["days_late"] = (delivered_day - o["estimated_date"]).dt.days.astype(
    "Int64").where(measurable)
o["is_overdue_undelivered"] = flag(
    ~o["order_status"].isin(["delivered", "canceled"])
    & (o["estimated_date"] < data_end))

# Impossible date orders
o["dq_carrier_before_purchase"] = flag(o["carrier_at"] < o["purchased_at"])
o["dq_carrier_before_approval"] = flag(o["carrier_at"] < o["approved_at"])
o["dq_delivered_before_carrier"] = flag(o["delivered_at"] < o["carrier_at"])
bad_purchase = o["dq_carrier_before_purchase"] == 1
bad_approval = o["dq_carrier_before_approval"] == 1
bad_delivery = o["dq_delivered_before_carrier"] == 1

# Stage durations, for measurable deliveries only
o["approval_days"] = days(o["approved_at"], o["purchased_at"]).where(measurable)
o["fulfilment_days"] = days(o["carrier_at"], o["approved_at"]).where(
    measurable & ~bad_approval & ~bad_purchase & ~bad_delivery)
o["transport_days"] = days(o["delivered_at"], o["carrier_at"]).where(
    measurable & ~bad_purchase & ~bad_delivery)
o["total_days"] = days(o["delivered_at"], o["purchased_at"]).where(measurable)
o["promised_days"] = days(o["estimated_date"], o["purchased_at"])

# Possible factors
o["is_late_handover"] = flag(
    o["carrier_at"] > o["last_shipping_limit"],
    measurable & o["carrier_at"].notna() & o["last_shipping_limit"].notna()
    & ~bad_purchase & ~bad_delivery)
one_seller = o["seller_count"] == 1
o["seller_state"] = o["seller_state"].where(one_seller)
o["is_same_state"] = flag(o["seller_state"] == o["customer_state"], one_seller)
o["distance_km"] = distance_km(o["seller_lat"], o["seller_lng"],
                               o["customer_lat"], o["customer_lng"]).where(one_seller)
o["item_count"] = o["item_count"].fillna(0).astype(int)
o["seller_count"] = o["seller_count"].fillna(0).astype(int)

orders = o[[
    "order_id", "customer_id", "order_status", "purchased_at", "approved_at",
    "carrier_at", "delivered_at", "estimated_date", "purchase_month",
    "in_trend_window", "customer_state", "seller_state", "is_same_state",
    "distance_km", "item_count", "seller_count", "items_value",
    "freight_value", "is_delivered", "is_measurable_delivery", "is_late",
    "days_late", "is_overdue_undelivered", "approval_days", "fulfilment_days",
    "transport_days", "total_days", "promised_days", "last_shipping_limit",
    "is_late_handover", "review_score", "dq_carrier_before_purchase",
    "dq_carrier_before_approval", "dq_delivered_before_carrier"]]

for name, table in {"orders": orders, "order_items": items, "products": products,
                    "customers": customers, "sellers": sellers}.items():
    table.to_csv(OUT / f"{name}_clean.csv", index=False,
                 date_format="%Y-%m-%d %H:%M:%S")
    print(f"{name}_clean.csv: {len(table):,} rows, {table.shape[1]} columns")
print("Data ends on", data_end.date())
