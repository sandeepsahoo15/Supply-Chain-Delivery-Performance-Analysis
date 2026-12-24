# Stage 1: Business fundamentals

An online order passes through several hands before it reaches the customer. To find a delay, you have to know which stage the order was in.

## The journey of an order

```mermaid
flowchart LR
    A[Order placed] --> B[Payment approved] --> C[Picked and packed] --> D[Handed to carrier] --> E[Transported and sorted] --> F[Delivered]
```

This is a general picture of e-commerce. The dataset in this project records only four of these moments: order placed, payment approved, handed to carrier and delivered.

## Where delays can start

| Stage | Possible reasons |
|---|---|
| Before handover | Payment checks, missing stock, slow packing, waiting for pickup |
| Transport | Long distance, busy sorting hubs, strikes, weather |
| Last mile | Wrong address, customer not at home |
| The promise itself | The estimated date was too short |

## Measures used in this project

| Measure | Meaning |
|---|---|
| Late rate | Late deliveries ÷ deliveries with a known date |
| On-time rate | On-time deliveries ÷ deliveries with a known date |
| Fulfilment time | Payment approval to carrier handover |
| Transport time | Carrier handover to customer delivery |

## Three ideas to keep in mind

- **An on-time rate can hide orders that never arrived.** This project also shows the rate with overdue orders counted as misses.
- **A high rate in a small group may be chance.** Look at the number of orders as well as the percentage.
- **A pattern is not a cause.** It shows where to look next.
