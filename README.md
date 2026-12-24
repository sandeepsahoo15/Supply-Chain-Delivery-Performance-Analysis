# Supply Chain & Delivery Performance Analysis

Where do online orders lose time, and what should a marketplace fix first? This beginner portfolio project follows 99,441 e-commerce orders from purchase to doorstep, using Python, SQL, Excel and Power BI.

> The orders are from Olist in **Brazil, 2016 to 2018**. This is an independent learning project, nicknamed Flipkart Neev. It is not affiliated with Flipkart and does not use or describe Flipkart's data.

## Key results

- **6.8% of deliveries were late:** 6,534 of 96,470.
- **Three months held 48% of late orders** but only 22% of deliveries: November 2017, February 2018 and March 2018.
- **Most of the lost time was in transport.** Late orders spent a median of 26.2 days with the carrier, against 6.9 for on-time orders.
- **Rio de Janeiro was mainly a five-month problem.** From November 2017 to March 2018, 26.4% of its orders were late, against 9.7% in other states. In other months it was close to the rest.
- **Late seller handover went with late delivery:** 20.9% late, against 5.4% when sellers met the deadline.

![Late rate by month, Rio de Janeiro and all other states](05-business-insights/charts/1_rio_by_month.png)

These are patterns, not proven causes. The data does not record why an order was late.

## Dashboard

![Overview page of the Power BI dashboard](04-power-bi/screenshots/1-overview.jpg)

The [Power BI folder](04-power-bi/) has the finished `.pbix` file, pictures of all six pages and an explanation of the data model.

## What I recommend

1. Adjust promised dates when transport slows.
2. Prepare a peak and disruption plan, starting with Rio.
3. Work with the small group of sellers who often hand over late.

The [insights page](05-business-insights/) has all six recommendations, each with its evidence, a test and a measure.

## Project stages

| Stage | What it holds |
|---|---|
| [1. Business fundamentals](01-business-fundamentals/) | How an order moves, and the measures used |
| [2. Dataset understanding](02-dataset-understanding/) | Data dictionary, table relationships and cleaning rules |
| [3. Data analytics](03-data-analytics/) | Python notebook, SQL queries and result tables |
| [4. Power BI](04-power-bi/) | Six-page dashboard, with screenshots |
| [5. Business insights](05-business-insights/) | Findings and recommendations |
| [6. Final project](06-final-project/) | Project report |

## Run it yourself

1. Download the data from [Kaggle](https://www.kaggle.com/olistbr/brazilian-ecommerce) and unzip it into `data/`.
2. Run these commands from the main project folder:

```bash
pip install pandas numpy matplotlib jupyter
python 02-dataset-understanding/clean_olist.py data 02-dataset-understanding/cleaned
python 05-business-insights/insights_evidence.py
```

3. To repeat the main analysis, follow the steps in [Stage 3](03-data-analytics/).

## Data credit and licence

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce), Kaggle, licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The data was cleaned and new columns were calculated for this project.

The Power BI file `04-power-bi/Delivery Performance.pbix` contains this cleaned data. **The data and the `.pbix` file are shared under the same licence, CC BY-NC-SA 4.0.** You may share and adapt them for non-commercial use if you credit Olist and keep the same licence.

The separate data files and the Excel workbook are not stored in this repository.
