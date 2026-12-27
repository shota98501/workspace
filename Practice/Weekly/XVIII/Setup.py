import numpy as np
import pandas as pd

rng = np.random.default_rng(20261228)
n = 2800

pick_date = (
    pd.Timestamp("2026-07-01")
    + pd.to_timedelta(rng.integers(0, 92, n), unit="D")
)
warehouse = rng.choice(["North", "Central", "South"], n)
shift = rng.choice(["Day", "Evening"], n)
zone = rng.choice(["Small", "Bulky", "Mixed"], n)
units = rng.integers(1, 41, n)
sku_count = np.array([rng.integers(1, u + 1) for u in units])
walking_m = rng.integers(20, 801, n)

zone_minutes = pd.Series(zone).map({
    "Small": 0, "Bulky": 4, "Mixed": 2
}).to_numpy()
warehouse_minutes = pd.Series(warehouse).map({
    "North": 0, "Central": 1, "South": 2
}).to_numpy()

pick_minutes = np.maximum(
    1,
    2
    + 0.30 * units
    + 0.45 * sku_count
    + 0.012 * walking_m
    + zone_minutes
    + warehouse_minutes
    + 1.0 * (shift == "Evening")
    + rng.normal(0, 2, n)
).round(2)

error_probability = np.clip(
    0.015 + 0.012 * (zone == "Mixed")
    + 0.006 * (shift == "Evening"),
    0, 1
)
wrong_units = rng.binomial(units, error_probability)

data = pd.DataFrame({
    "order_id": np.arange(1, n + 1),
    "pick_date": pick_date.strftime("%Y-%m-%d"),
    "warehouse": warehouse,
    "shift": shift,
    "zone": zone,
    "units": units,
    "sku_count": sku_count,
    "planned_walk_m": walking_m,
    "pick_minutes": pick_minutes,
    "wrong_units": wrong_units,
})

ddl = """
CREATE TEMP TABLE practice_picks (
    order_id integer PRIMARY KEY,
    pick_date date NOT NULL,
    warehouse text NOT NULL,
    shift text NOT NULL,
    zone text NOT NULL,
    units integer NOT NULL,
    sku_count integer NOT NULL,
    planned_walk_m integer NOT NULL,
    pick_minutes numeric(10,2) NOT NULL,
    wrong_units integer NOT NULL
);
"""
rows = [
    f"({i}, '{d}', '{w}', '{s}', '{z}', {u}, {sku}, "
    f"{walk}, {minutes:.2f}, {wrong})"
    for i, d, w, s, z, u, sku, walk, minutes, wrong
    in data.itertuples(index=False, name=None)
]
with open("warehouse_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_picks VALUES\n")
    f.write(",\n".join(rows) + ";\n")

raw = data.copy()
raw["pick_minutes"] = raw["pick_minutes"].map(
    lambda value: f"{value:.2f} min"
)

idx = rng.choice(n, 65, replace=False)
raw.loc[idx, "warehouse"] = raw.loc[idx, "warehouse"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 22, replace=False), "pick_date"] = "invalid"
raw.loc[rng.choice(n, 28, replace=False), "pick_minutes"] = "unknown"
raw.loc[rng.choice(n, 16, replace=False), "units"] = 0
raw.loc[rng.choice(n, 14, replace=False), "planned_walk_m"] = -1
raw.loc[rng.choice(n, 12, replace=False), "wrong_units"] = -1

idx = rng.choice(n, 15, replace=False)
raw.loc[idx, "wrong_units"] = raw.loc[idx, "units"] + 1

idx = rng.choice(n, 13, replace=False)
raw.loc[idx, "sku_count"] = raw.loc[idx, "units"] + 1

pd.concat(
    [raw, raw.sample(32, random_state=28)],
    ignore_index=True
).sample(frac=1, random_state=29).to_csv(
    "picks_raw.csv", index=False
)