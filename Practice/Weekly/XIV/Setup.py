import numpy as np
import pandas as pd

rng = np.random.default_rng(20261123)
n = 3600

carrier_names = ["Swift", "ParcelPro", "RoadLink"]
carrier = rng.choice(carrier_names, n)
region = rng.choice(["North", "South", "East", "West"], n)
service = rng.choice(["Standard", "Express"], n, p=[0.75, 0.25])

booked = (
    pd.Timestamp("2026-08-01")
    + pd.to_timedelta(rng.integers(0, 92, n), unit="D")
)
distance = rng.integers(20, 1501, n)
weight = rng.uniform(0.2, 20, n).round(2)

promised_days = np.where(service == "Express", 2, 5)
carrier_delay = pd.Series(carrier).map(
    {"Swift": 0.0, "ParcelPro": 0.5, "RoadLink": 1.0}
).to_numpy()

actual_days = np.maximum(
    1,
    np.rint(
        promised_days
        - 1
        + carrier_delay
        + 0.001 * distance
        + rng.normal(0, 1.2, n)
    )
).astype(int)

cost = np.maximum(
    1,
    4
    + 0.012 * distance
    + 0.75 * weight
    + 7 * (service == "Express")
    + pd.Series(carrier).map(
        {"Swift": 1.0, "ParcelPro": 0.0, "RoadLink": -0.5}
    ).to_numpy()
    + rng.normal(0, 1.5, n)
).round(2)

shipments = pd.DataFrame({
    "shipment_id": np.arange(1, n + 1),
    "booked_date": booked.strftime("%Y-%m-%d"),
    "carrier": carrier,
    "region": region,
    "service": service,
    "distance_km": distance,
    "weight_kg": weight,
    "actual_days": actual_days,
    "shipping_cost": cost,
})

targets = pd.DataFrame({
    "service": ["Standard", "Express"],
    "promised_days": [5, 2],
})

# Clean PostgreSQL source.
ddl = """
CREATE TEMP TABLE practice_service_targets (
    service text PRIMARY KEY,
    promised_days integer NOT NULL
);
INSERT INTO practice_service_targets VALUES
('Standard', 5), ('Express', 2);

CREATE TEMP TABLE practice_shipments (
    shipment_id integer PRIMARY KEY,
    booked_date date NOT NULL,
    carrier text NOT NULL,
    region text NOT NULL,
    service text NOT NULL,
    distance_km integer NOT NULL,
    weight_kg numeric(6,2) NOT NULL,
    actual_days integer NOT NULL,
    shipping_cost numeric(8,2) NOT NULL
);
"""
rows = [
    f"({i}, '{d}', '{c}', '{r}', '{s}', {km}, "
    f"{kg:.2f}, {days}, {price:.2f})"
    for i, d, c, r, s, km, kg, days, price
    in shipments.itertuples(index=False, name=None)
]
with open("delivery_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_shipments VALUES\n")
    f.write(",\n".join(rows) + ";\n")

targets.to_csv("service_targets.csv", index=False)

# Messy export for cleaning, EDA, ML, and Power BI.
raw = shipments.copy()
raw["shipping_cost"] = raw["shipping_cost"].map(
    lambda value: f"${value:.2f}"
)
raw["weight_kg"] = raw["weight_kg"].map(
    lambda value: f"{value:.2f} kg"
)

idx = rng.choice(n, 90, replace=False)
raw.loc[idx, "carrier"] = raw.loc[idx, "carrier"].str.lower().map(
    lambda value: f" {value} "
)
idx = rng.choice(n, 65, replace=False)
raw.loc[idx, "service"] = raw.loc[idx, "service"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 40, replace=False), "weight_kg"] = "unknown"
raw.loc[rng.choice(n, 20, replace=False), "booked_date"] = "invalid"
raw.loc[rng.choice(n, 22, replace=False), "actual_days"] = -1
raw.loc[rng.choice(n, 15, replace=False), "shipping_cost"] = "$-5.00"
raw.loc[rng.choice(n, 18, replace=False), "distance_km"] = 0

pd.concat(
    [raw, raw.sample(45, random_state=23)],
    ignore_index=True
).sample(frac=1, random_state=24).to_csv(
    "shipments_raw.csv", index=False
)