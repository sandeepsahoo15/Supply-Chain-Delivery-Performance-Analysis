# Stage 2: Data dictionary, relationships and cleaning rules

Dataset: Olist Brazilian e-commerce orders, September 2016 to October 2018. These are Brazilian orders from Olist, not Flipkart orders. Nothing here describes Flipkart's performance.

## 1. The five cleaned tables

| File (in `cleaned/`) | One row is | Rows | Key |
|---|---|---|---|
| `orders_clean.csv` | one order | 99,441 | `order_id` |
| `order_items_clean.csv` | one item in an order | 112,650 | `order_id` + `order_item_id` |
| `products_clean.csv` | one product | 32,951 | `product_id` |
| `customers_clean.csv` | one customer record for one order | 99,441 | `customer_id` |
| `sellers_clean.csv` | one seller | 3,095 | `seller_id` |

## 2. How the tables connect

A **key** is a column that identifies a row. Tables connect by sharing a key.

```mermaid
erDiagram
    CUSTOMERS ||--|| ORDERS : customer_id
    ORDERS ||--o{ ORDER_ITEMS : order_id
    PRODUCTS ||--o{ ORDER_ITEMS : product_id
    SELLERS ||--o{ ORDER_ITEMS : seller_id
```

- **Customers to orders is one to one.** Olist creates a new `customer_id` for every order. To recognise a returning person, use `customer_unique_id` (96,096 people).
- **Orders to order items is one to many.** 775 orders have no items. Most of them were unavailable or cancelled.
- **Products and sellers to order items are one to many.** Every item matches a product and a seller.

**Common mistake:** joining orders to items repeats an order once per item. Count orders with `COUNT(DISTINCT order_id)`, never `COUNT(*)`, after that join.

## 3. Business definitions

| Term | Definition | Result |
|---|---|---|
| Orders placed | All rows in orders | 99,441 |
| Orders delivered | `order_status` is "delivered" | 96,478 |
| Measurable delivery | Delivered and has a delivery date (8 do not) | 96,470 |
| Late | Delivered on a calendar day after the estimated date | 6,534 |
| Late rate | Late ÷ measurable deliveries | 6.8% |
| On-time rate | On time ÷ measurable deliveries | 93.2% |
| On-time rate, including overdue orders | On time ÷ (measurable deliveries + overdue undelivered orders) | 91.0% |
| Overdue undelivered | Not delivered or cancelled, and the estimated date is before 17 October 2018, the last date in the data | 2,338 |
| Fulfilment time | Payment approval to carrier handover | median 1.85 days |
| Transport time | Carrier handover to customer delivery | median 7.10 days |
| Total delivery time | Purchase to customer delivery | median 10.22 days |
| Region | The customer's state | 27 states |

The estimated date is stored as midnight. Comparing full timestamps would wrongly mark orders delivered on the promised day as late (7,826 instead of 6,534), so we compare dates.

## 4. Cleaning rules

No order is deleted. Values that cannot be right are left blank in the calculated columns and flagged. The original dates stay as they were.

| # | Problem found | Rule |
|---|---|---|
| 1 | 8 delivered orders have no delivery date | Count them as delivered; leave them out of the late rate |
| 2 | 1,359 orders reached the carrier before payment approval (1,350 of them measurable) | Keep them; leave fulfilment time blank |
| 3 | 166 orders reached the carrier before purchase (165 measurable) | Leave fulfilment and transport time blank, and the late-handover flag |
| 4 | 23 orders were delivered before reaching the carrier | Same as rule 3 |
| 5 | 6 cancelled orders have a delivery date | Treat as cancelled, not delivered |
| 6 | 610 products have no category | Label them "unknown" |
| 7 | 2 categories have no English name | Translated by us: `pc_gamer`, `portable_kitchen_food_preparers` |
| 8 | 4 products weigh 0 g | Leave weight blank |
| 9 | 2 seller city cells hold a number or an email address | Leave blank. Other seller city spellings are untidy, so use seller state |
| 10 | 551 extra reviews on orders with more than one | Keep the latest review per order |
| 11 | Map data has duplicates and points outside Brazil | One middle (median) point per ZIP prefix |
| 12 | ZIP prefixes start with zero, such as 01037 | Store as text |
| 13 | 4 items have a shipping deadline after December 2018 | Kept unchanged; too few to affect results |
| 14 | Months before 2017 and after August 2018 are nearly empty | Keep all orders, but use `in_trend_window` = 1 for monthly charts |

## 5. Columns in `orders_clean.csv`

Yes/no columns use 1 = yes, 0 = no, blank = cannot be measured.

| Column | Meaning |
|---|---|
| `order_id`, `customer_id` | Identifiers |
| `order_status` | delivered, shipped, canceled, unavailable, invoiced, processing, created, approved |
| `purchased_at`, `approved_at` | When the customer ordered; when payment was approved |
| `carrier_at`, `delivered_at` | Handover to the carrier; arrival at the customer |
| `estimated_date` | Delivery date estimated for the customer |
| `purchase_month` | Year and month of purchase |
| `in_trend_window` | Purchased January 2017 to August 2018 |
| `customer_state`, `seller_state` | Seller state is blank when an order has several sellers |
| `is_same_state` | Seller and customer are in the same state (single-seller orders) |
| `distance_km` | Straight-line distance between ZIP areas (single-seller orders). Not the road distance |
| `item_count`, `seller_count` | Items and sellers in the order |
| `items_value`, `freight_value` | Total item price and shipping charge, in Brazilian reais |
| `is_delivered` | Status is delivered |
| `is_measurable_delivery` | Delivered with a delivery date |
| `is_late` | Delivered after the estimated date |
| `days_late` | Days after the estimate; negative means early |
| `is_overdue_undelivered` | See the definition above |
| `approval_days`, `fulfilment_days`, `transport_days`, `total_days` | Time in each stage, in days |
| `promised_days` | Purchase to estimated date |
| `last_shipping_limit` | Latest seller handover deadline among the order's items |
| `is_late_handover` | Reached the carrier after that deadline |
| `review_score` | 1 to 5; blank for 768 orders without a review |
| `dq_carrier_before_purchase`, `dq_carrier_before_approval`, `dq_delivered_before_carrier` | Impossible or suspicious date order (rules 2 to 4) |

## 6. Columns in the other tables

**order_items:** `order_id`, `order_item_id` (item number within the order), `product_id`, `seller_id`, `shipping_limit_date` (seller's handover deadline), `price`, `freight_value`.

**products:** `product_id`, `product_category` (English), `product_category_name` (original Portuguese), `product_weight_g`, `product_length_cm`, `product_height_cm`, `product_width_cm`, `product_photos_qty`.

**customers:** `customer_id`, `customer_unique_id`, `customer_zip_code_prefix`, `customer_city`, `customer_state`, `customer_lat`, `customer_lng`.

**sellers:** `seller_id`, `seller_zip_code_prefix`, `seller_city`, `seller_state`, `seller_lat`, `seller_lng`.

## 7. What this data cannot tell us

- It has no warehouse, picking, packing, courier or delivery-attempt records.
- It has no recorded reason for a delay. We can show patterns, not prove causes.
- "Fulfilment time" includes any waiting before handover. It cannot be split into picking and packing.
- It is a sample, so 99,441 is not Olist's total order volume. One write-up calls it a sample of reviewed purchases, but 768 orders here have no review.
- An order can contain several categories (727 do). It then counts once in each category, so category totals add up to more than the number of orders.

## 8. Checks

The cleaned files were compared with the raw files using a separate SQL calculation. Row counts, item and freight totals, all original order dates, customer states, and every order's late flag matched. No stage duration is negative.

To rebuild: `python clean_olist.py <raw folder> <output folder>` (needs pandas and numpy).

Raw files came from a public GitHub copy that matched a second copy exactly. They were not compared with Kaggle's own download.

## 9. Licence and credit

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce), Kaggle, licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The data was cleaned and new columns were calculated for this project.

The licence requires credit, allows non-commercial use only, and requires any shared cleaned version to carry the same licence. The licence name was confirmed on the Kaggle page on 24 December 2026.
