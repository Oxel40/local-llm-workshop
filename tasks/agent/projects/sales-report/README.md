# sales-report

Order export from the web shop, all of 2026.

- `data/orders.csv` – one row per order: `order_id, order_date, region, product, quantity, unit_price, currency, status`
- `data/eur_sek.csv` – average EUR→SEK rate per month (`month` is `YYYY-MM`)

`unit_price` is per item, in the order's `currency`, excluding VAT.
