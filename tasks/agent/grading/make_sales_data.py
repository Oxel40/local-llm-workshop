#!/usr/bin/env python3
"""Regenerate the deterministic data for the sales-report project.

The data has a few realistic traps that a naive script gets wrong:
  - region names with inconsistent case and stray whitespace ("norr", " Syd ")
  - some orders in EUR that must be converted with the monthly rate
  - status sometimes capitalised ("Completed")
  - about 4 % of dates written as dd.mm.yyyy instead of ISO
The weights are tuned so that ignoring ANY single trap gives the wrong winner;
run sales_answer.py --traps to confirm after changing anything.
"""

import csv
import datetime
import os
import random

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "projects", "sales-report", "data")
SEED = 4711

REGIONS = ["Norr", "Mitt", "Syd", "Väst", "Öst"]
PRODUCTS = {
    "Kaffebryggare": 1290, "Termos": 249, "Kaffebönor 1kg": 189,
    "Espressomaskin": 6990, "Mjölkskummare": 549, "Kvarn": 1890,
}
RATES = {"2026-%02d" % m: r for m, r in zip(range(1, 13), [
    "11.52", "11.47", "11.38", "11.41", "11.29", "11.33", "11.18", "11.24", "11.09", "11.15", "11.21", "11.26"])}

# region -> (share of SEK orders, share of EUR orders) in Q3; tuned by hand
Q3_BIAS = {"Norr": (1.00, 0.10), "Mitt": (0.95, 0.10), "Syd": (0.62, 0.55), "Väst": (0.90, 0.12), "Öst": (0.80, 0.05)}


def messy_region(r, rng):
    x = rng.random()
    if x < 0.10:
        return r.lower()
    if x < 0.16:
        return " %s " % r
    if x < 0.20:
        return r.upper()
    return r


def main():
    rng = random.Random(SEED)
    os.makedirs(OUT, exist_ok=True)
    rows = []
    day0 = datetime.date(2026, 1, 1)
    for i in range(2400):
        d = day0 + datetime.timedelta(days=rng.randrange(365))
        region = rng.choice(REGIONS)
        in_q3 = datetime.date(2026, 7, 1) <= d <= datetime.date(2026, 9, 30)
        sek_w, eur_w = Q3_BIAS[region] if in_q3 else (0.8, 0.15)
        if rng.random() > max(sek_w, eur_w):
            continue
        currency = "EUR" if rng.random() < eur_w / (sek_w + eur_w) * 1.2 else "SEK"
        product = rng.choice(list(PRODUCTS))
        price = PRODUCTS[product]
        if currency == "EUR":
            price = round(price / 11.2 * rng.uniform(0.97, 1.03), 2)
        else:
            price = round(price * rng.uniform(0.95, 1.05), 2)
        qty = rng.choice([1, 1, 1, 2, 2, 3, 5, 10])
        status = rng.choices(["completed", "refunded", "cancelled"], [85, 8, 7])[0]
        if status == "completed" and rng.random() < 0.12:
            status = "Completed"
        date_s = d.strftime("%d.%m.%Y") if rng.random() < 0.04 else d.isoformat()
        rows.append([date_s, messy_region(region, rng), product, qty, "%.2f" % price, currency, status])

    rows.sort(key=lambda r: r[0][-4:] + r[0][3:5] + r[0][:2] if "." in r[0] else r[0].replace("-", ""))
    with open(os.path.join(OUT, "orders.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "order_date", "region", "product", "quantity", "unit_price", "currency", "status"])
        for n, r in enumerate(rows, start=100001):
            w.writerow([n] + r)
    with open(os.path.join(OUT, "eur_sek.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["month", "rate"])
        for m, r in RATES.items():
            w.writerow([m, r])
    print("wrote %d orders to %s" % (len(rows), OUT))


if __name__ == "__main__":
    main()
