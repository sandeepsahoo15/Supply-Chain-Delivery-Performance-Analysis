# Stage 4: Power BI dashboard

A six-page Power BI report that answers the project's seven business questions with the cleaned Olist data. The orders are from **Brazil, 2016 to 2018**. They do not describe Flipkart or India.

![Overview page](screenshots/1-overview.jpg)

## Open it

Download [`Delivery Performance.pbix`](Delivery%20Performance.pbix) and open it in Power BI Desktop. The data is already inside, so you don't need to load anything or sign in.

The `project/` folder holds the same dashboard without data. To use that version, open `project/Delivery Performance.pbip`, then follow "Load the data" below.

- **Filter:** choose a year or region at the top right. Your choice applies to all the data pages.
- **Explore:** click a bar to see the other charts for that bar only. Click it again to undo.

## Pages

| Page | Question it answers | Main result |
|---|---|---|
| Overview | How many orders were placed, delivered and late? | 99,441 placed, 96,478 delivered, 6,534 late (6.8%) |
| Time by stage | How long did fulfilment and transport take? | Median 1.85 days and 7.1 days. Late orders spent 26.2 days in transport, against 6.9 for on-time orders |
| Categories | Which product categories had delays? | Audio has the highest late rate (11.8%), but only 41 late orders |
| Regions | Which regions did poorly? | Alagoas has the highest rate (21.4%). Rio de Janeiro has 1,495 late orders (12.1%) |
| Possible causes | What goes together with late delivery? | 20.9% late when the seller missed the handover deadline, 5.4% when they met it |
| About | What do the numbers mean? | Definitions and limits |

The causes page shows patterns, not proof. The data records no reason for a delay.

## How the data model works

A **data model** is a set of tables joined by shared columns. In Power BI Desktop, open **Model view** on the left to see it.

| Table | One row is | Joined to |
|---|---|---|
| Orders | one order | States (customer's state), Date (purchase date) |
| Order Items | one item in an order | Orders, Products |
| Products | one product | |
| States | one Brazilian state, with its region | |
| Date | one day | |
| Key Measures | no rows; holds the calculations | |

An order can contain several products, so categories reach orders through Order Items.

## The main calculations

A **measure** is a calculation that updates with your filters. Measures are written in DAX, Power BI's formula language.

```dax
Orders Placed = COUNTROWS(Orders)
Late Orders = SUM(Orders[Is Late])
Measured Deliveries = SUM(Orders[Is Measurable Delivery])
Late % = DIVIDE([Late Orders], [Measured Deliveries])
Median Transport Days = MEDIAN(Orders[Transport Days])
Category Late Orders = CALCULATE([Late Orders], 'Order Items')
```

- `Late %` uses `DIVIDE` because it returns blank instead of an error when there is nothing to divide by.
- `Category Late Orders` counts an order once per category, even if it has several items from that category.
- The category chart ranks only categories with at least 300 deliveries, as in Stage 3. Small groups swing too much.

All 20 measures have a description. Hover over one in the **Data** pane to read it.

## Load the data

You need this for the `project/` version, or if you want to refresh the `.pbix`. The folder path saved in the `.pbix` is only a placeholder, so Refresh won't work until you set your own. First create the cleaned tables, as described in [Stage 2](../02-dataset-understanding/).

1. Create the folder `C:\OlistDashboard\data`.
2. Copy `orders_clean.csv`, `order_items_clean.csv` and `products_clean.csv` into it from `02-dataset-understanding/cleaned/`.
3. In Power BI Desktop, choose **Home > Transform data > Edit parameters** and set `DataFolder` to that folder.
4. Choose **Home > Refresh**.

## Files

| Path | What it is |
|---|---|
| `Delivery Performance.pbix` | The finished dashboard, with data |
| `project/` | The dashboard as text files, without data |
| `screenshots/` | One picture of each page |

## How it was checked

- The dashboard was opened, loaded and saved in Power BI Desktop, and every page was viewed.
- The headline numbers match Stages 2 and 3.
- Deliveries, late orders and late rates for 25 categories and 25 states, read from the dashboard, match the Stage 3 results.
- The filters were tested with 2018 alone and with 2018 plus the Northeast. The headline numbers matched a separate calculation from the cleaned data.

Four category names have spelling fixes, such as "Home Confort" to "Home Comfort". The other stages keep the original spelling.

## Data credit and licence

The `.pbix` file contains data from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce), cleaned and with new columns calculated for this project. The data and the `.pbix` file are shared under the dataset's own licence, [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
