import numpy as np
import pandas as pd

rng = np.random.default_rng(20261214)
n = 3000

booked = (
    pd.Timestamp("2026-06-01")
    + pd.to_timedelta(rng.integers(0, 92, n), unit="D")
)
hotel = rng.choice(["City", "Airport", "Resort"], n)
channel = rng.choice(["Direct", "Agency", "Corporate"], n)
lead_days = rng.integers(1, 61, n)
nights = rng.integers(1, 8, n)
guests = rng.integers(1, 5, n)
refundable = rng.choice([0, 1], n, p=[0.35, 0.65])

base_rate = pd.Series(hotel).map({
    "City": 125, "Airport": 95, "Resort": 175
}).to_numpy()
nightly_rate = np.maximum(
    40, base_rate + rng.normal(0, 20, n)
).round(2)

logit = (
    -3
    + 0.03 * lead_days
    + 0.9 * refundable
    + 0.45 * (channel == "Agency")
)
cancelled = rng.binomial(1, 1 / (1 + np.exp(-logit)))

data = pd.DataFrame({
    "booking_id": np.arange(1, n + 1),
    "booked_date": booked.strftime("%Y-%m-%d"),
    "arrival_date": (
        booked + pd.to_timedelta(lead_days, unit="D")
    ).strftime("%Y-%m-%d"),
    "hotel": hotel,
    "channel": channel,
    "nights": nights,
    "guests": guests,
    "refundable": refundable,
    "nightly_rate": nightly_rate,
    "cancelled": cancelled,
})

ddl = """
CREATE TEMP TABLE practice_bookings (
    booking_id integer PRIMARY KEY,
    booked_date date NOT NULL,
    arrival_date date NOT NULL,
    hotel text NOT NULL,
    channel text NOT NULL,
    nights integer NOT NULL,
    guests integer NOT NULL,
    refundable integer NOT NULL,
    nightly_rate numeric(10,2) NOT NULL,
    cancelled integer NOT NULL
);
"""
rows = [
    f"({i}, '{b}', '{a}', '{h}', '{c}', {nt}, {g}, "
    f"{r}, {price:.2f}, {cancel})"
    for i, b, a, h, c, nt, g, r, price, cancel
    in data.itertuples(index=False, name=None)
]
with open("hotel_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_bookings VALUES\n")
    f.write(",\n".join(rows) + ";\n")

raw = data.copy()
raw["nightly_rate"] = raw["nightly_rate"].map(
    lambda value: f"${value:.2f}"
)
idx = rng.choice(n, 70, replace=False)
raw.loc[idx, "channel"] = raw.loc[idx, "channel"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 25, replace=False), "booked_date"] = "invalid"
raw.loc[rng.choice(n, 30, replace=False), "nightly_rate"] = "unknown"
raw.loc[rng.choice(n, 18, replace=False), "nights"] = 0
raw.loc[rng.choice(n, 15, replace=False), "guests"] = -1
raw.loc[rng.choice(n, 12, replace=False), "cancelled"] = 2
raw.loc[rng.choice(n, 10, replace=False), "refundable"] = 3

idx = rng.choice(n, 16, replace=False)
raw.loc[idx, "arrival_date"] = (
    booked[idx] - pd.Timedelta(days=1)
).strftime("%Y-%m-%d")

pd.concat(
    [raw, raw.sample(35, random_state=14)],
    ignore_index=True
).sample(frac=1, random_state=15).to_csv(
    "bookings_raw.csv", index=False
)