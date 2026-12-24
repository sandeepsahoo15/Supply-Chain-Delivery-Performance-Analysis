# Stage 5: Business insights and recommendations

6.8% of deliveries arrived after the estimated date (6,534 of 96,470). These delays were not spread evenly. They gathered in three months, in Rio de Janeiro during a five-month period, and among orders that sellers handed over late.

The data is from Olist in **Brazil, 2016 to 2018**. It does not describe Flipkart or India. The findings are patterns, not proven causes.

## What the analysis shows

### 1. Most of the lost time was in transport
Late orders spent a median of 26.2 days with the carrier, against 6.9 days for on-time orders. Time before handover differed much less: 3.1 days against 1.8.

### 2. Promised dates did not follow the slowdown
In January 2018 the median transport time was 8.0 days. It rose to 11.0 in February and 9.9 in March. Over the same months the median promised time *fell* from 25.6 to 24.3 to 21.3 days. The late rate went from 5.7% to 14.1% to 19.0%.

### 3. Rio de Janeiro's problem was mainly a five-month problem
From November 2017 to March 2018, 26.4% of Rio orders were late, against 9.7% in other states. In all other months, Rio was close to the rest: 4.3% against 4.0%.

![Late rate by month, Rio de Janeiro and all other states](charts/1_rio_by_month.png)

Distance does not explain it. Among orders with sellers 300 to 500 km away, Rio's late rate in those five months was 27.8%, against 8.9% elsewhere.

### 4. Late handover was concentrated in a small group of sellers
Orders handed over after the seller's deadline were late 20.9% of the time, against 5.4% for the rest. In a group of 63 sellers (out of 2,946), at least one order in five was handed over late. They made 9% of deliveries but 30% of late handovers.

This is only part of the picture: 72.2% of late orders had been handed over on time.

### 5. The north-east had high late rates over long distances
The nine north-eastern states had a 12.7% late rate. The median distance from seller to customer was about 1,900 km.

### 6. Reviews were much lower after three days late

![Average review score by length of delay](charts/2_reviews_by_delay.png)

Orders 1 to 3 days late averaged 3.3 stars. At 4 to 7 days late, the average was 2.1.

### What did not stand out
Most large product categories sat close to the 6.8% average. Audio had the highest rate among categories with at least 300 deliveries (11.8%), but that was only 41 late orders. Category is a weak place to start.

## Recommendations

These are written as if advising the marketplace in the data. Each one says what to test first, because the data cannot prove what caused the delays.

| Priority | Action | Evidence | Test it first | Measure |
|---|---|---|---|---|
| 1 | **Adjust promised dates when transport slows.** Track transport time weekly by destination state | Transport slowed in February and March 2018 while promised times got shorter | Replay past months with the new rule, then try it in a few states | Late rate, and average promised days so promises don't become needlessly long |
| 2 | **Prepare a peak and disruption plan for weak destinations, starting with Rio** | Rio was 26.4% late in the five months, 4.3% otherwise | Ask carriers for scan records from those months to find where parcels waited | Late rate and slowest 10% of transport times, by state |
| 3 | **Work with the sellers who often hand over late** | 63 sellers made 30% of late handovers | Run a trial with half of them: reminders, pickup help or longer handling times | Late handover rate and late delivery rate |
| 4 | **Contact customers before a delay reaches three days** | Reviews averaged 3.3 stars at 1 to 3 days late and 2.1 at 4 to 7 | Message half of the delayed customers and compare | Review score and support contacts |
| 5 | **Review long-distance service to the north-east** | 12.7% late, about 1,900 km median distance | Compare carriers, and the cost of holding popular items nearer | Late rate, transport days and shipping cost |
| 6 | **Record why orders are late** | The data has no delay reason, courier or delivery-attempt fields | Add a short list of reason codes | Share of late orders with a reason |

## How large is each group?

This is what-if arithmetic, **not a forecast**. It asks how many fewer orders would have been late if a group had matched its comparison group.

| Group | Late rate | Compared with | Fewer late orders |
|---|---|---|---|
| Three worst months (Nov 2017, Feb and Mar 2018) | 15.1% | 4.5% in all other months | 2,227 |
| Orders handed over late | 20.9% | 5.4% when handed over on time | 1,346 |
| Rio de Janeiro, Nov 2017 to Mar 2018 | 26.4% | 9.7% in other states, same months | 728 |

The groups overlap, so do not add them together. The months were chosen after seeing the results, which makes their gap look as large as possible.

## Outside events in the same months

These come from news reports, not from the dataset. The data does not name the couriers, so we cannot say these events caused the delays.

- **November 2017:** Brazil's postal service, Correios, [expected 25% more parcels for Black Friday](https://mundologistica.com.br/noticias/correios-se-preparam-para-demanda-da-black-friday).
- **12 March 2018:** Correios workers [began a national strike](https://agenciabrasil.ebc.com.br/geral/noticia/2018-03/saiba-o-que-fazer-para-ficar-com-contas-em-dia-durante-greve-dos-correios).
- **2018, Rio de Janeiro:** Correios set [an extra charge of R$ 3 per parcel, citing cargo theft](https://agenciabrasil.ebc.com.br/economia/noticia/2018-04/tribunal-autoriza-correios-cobrar-taxa-por-encomenda-entregue-no-rio).

## Limits

- There are no warehouse, picking, packing, courier or delivery-attempt records, and no reason for any delay.
- This is a sample of orders, not all of Olist's business.
- Some customers may have written their review before the late parcel arrived.
- The analysis has no predictive model and makes no predictions.

## Files

- `insights_evidence.py` rebuilds the extra checks on this page from the Stage 2 cleaned data.
- `results/` holds the tables and `charts/` the two charts.
- Other figures come from [Stage 3](../03-data-analytics/).

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce), Kaggle, licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The data was cleaned and new columns were calculated for this project.
