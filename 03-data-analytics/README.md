# Stage 3: Data analytics in Python, SQL and Excel

This stage answers the project's seven business questions with the cleaned Olist data from Stage 2. The orders are from **Brazil, 2016 to 2018**. They do not describe Flipkart or India.

## The answers

| # | Question | Answer |
|---|---|---|
| 1 | How many orders were placed? | 99,441 in this sample |
| 2 | How many were delivered? | 96,478 (97.0%) |
| 3 | How many were late? | 6,534, or 6.8% of deliveries with a delivery date. Another 2,338 were overdue and still undelivered when the data ends |
| 4 | How long did each stage take? | Median 1.8 days for fulfilment and 7.1 days for transport; 10.2 days in total |
| 5 | Which categories had delays? | Audio had the highest late rate (11.8%), but only 41 late orders. Most large categories are close to 6.8%. Office furniture was slowest to hand over (9.6 days) |
| 6 | Which regions did poorly? | Alagoas (21.4%), Maranhão (17.4%) and Sergipe (15.2%) had the highest rates. Rio de Janeiro had 12.1% and 1,495 late orders |
| 7 | What went with inefficiency? | Late seller handover, three bad months, long distance, and something specific to Rio de Janeiro. See below |

## What stands out

1. **Most of the lost time was in transport.** Late orders had a median of 26.2 days in transport, against 6.9 for on-time orders. Fulfilment was 3.1 days against 1.8.
2. **Late handover goes with late delivery.** When the seller missed the handover deadline, 20.9% of orders arrived late, against 5.4% otherwise. But 72.2% of late orders were handed over on time, so sellers are only part of the picture.
3. **Three months hold 48% of late orders and 22% of deliveries:** November 2017, February 2018 and March 2018. High volume alone does not explain them, because January 2018 was just as busy with a 5.7% late rate.
4. **Distance does not explain Rio de Janeiro.** With sellers 300 to 500 km away, 12.5% of its orders were late, against 3.3% to 7.8% in the other states compared.
5. **Office furniture is mostly one seller's story.** That seller handled 70% of the category's deliveries and took a median of 10.9 days to hand over. The others took 4.3.
6. **Customers noticed.** Late orders averaged 2.3 stars, against 4.3 for on-time orders.

These are patterns, not proven causes. The data has no delay reasons and no warehouse, picking, packing or courier records.

## Files

| Path | What it is |
|---|---|
| `python/delivery_analysis.ipynb` | The full analysis with explanations and charts |
| `python/charts/` | The five charts as images |
| `sql/delivery_analysis.sql` | Commented queries for each question |
| `sql/build_database.py`, `sql/run_queries.py` | Load the data into SQLite; run the queries |
| `sql/query_results/` | The result of each query |
| `results/` | Result tables as CSV, for Power BI and the final report |
| `cross_check.py` | Compares the Python, SQL and Excel results. It needs the Excel workbook |

The Excel workbook is not in this repository because it contains a copy of the orders. The result of the comparison is saved in `results/cross_check.csv`.

## How to run it

First create the cleaned tables, as described in [Stage 2](../02-dataset-understanding/). Then start from this folder:

```bash
pip install pandas numpy matplotlib jupyter
cd python
jupyter notebook delivery_analysis.ipynb   # then Run All
cd ../sql
python build_database.py
python run_queries.py
```

To write your own SQL, open `sql/olist.db` in DB Browser for SQLite after running `build_database.py`.

## Definitions

- **Late:** delivered on a calendar day after the estimated date.
- **Late rate:** late orders ÷ delivered orders with a delivery date.
- **Fulfilment:** payment approval to carrier handover. **Transport:** carrier handover to customer.
- **Median:** the middle value. A few very slow orders would distort an average.
- **Small groups:** categories and states need at least 300 deliveries to be ranked.
- An order with two categories counts once in each.

The full rules are in the Stage 2 `data_dictionary.md`.

## How the results were checked

`cross_check.py` compares the same figures from Python, SQL and Excel, and all of them match. All three use the late flag and stage times prepared in Stage 2, so this checks the calculations, not the definitions. SQL and Excel also rebuild the late count from the original dates and get the same 6,534.
