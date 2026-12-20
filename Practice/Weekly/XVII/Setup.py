import numpy as np
import pandas as pd

rng = np.random.default_rng(20261221)
n = 2400

production_date = (
    pd.Timestamp("2026-07-01")
    + pd.to_timedelta(rng.integers(0, 92, n), unit="D")
)
line = rng.choice(["Line A", "Line B", "Line C"], n)
product = rng.choice(["Valve", "Housing", "Bracket"], n)
shift = rng.choice(["Day", "Night"], n)
planned_units = rng.integers(100, 601, n)
machine_age = rng.integers(1, 16, n)
days_since_service = rng.integers(0, 91, n)

unit_cost = pd.Series(product).map({
    "Valve": 8.75, "Housing": 14.40, "Bracket": 3.25
}).to_numpy()

logit = (
    -4.2
    + 0.025 * machine_age
    + 0.009 * days_since_service
    + 0.35 * (line == "Line C")
    + 0.20 * (shift == "Night")
)
defect_probability = 1 / (1 + np.exp(-logit))
defective_units = rng.binomial(planned_units, defect_probability)

data = pd.DataFrame({
    "batch_id": np.arange(1, n + 1),
    "production_date": production_date.strftime("%Y-%m-%d"),
    "line": line,
    "product": product,
    "shift": shift,
    "planned_units": planned_units,
    "machine_age_years": machine_age,
    "days_since_service": days_since_service,
    "unit_cost": unit_cost,
    "defective_units": defective_units,
})

ddl = """
CREATE TEMP TABLE practice_batches (
    batch_id integer PRIMARY KEY,
    production_date date NOT NULL,
    line text NOT NULL,
    product text NOT NULL,
    shift text NOT NULL,
    planned_units integer NOT NULL,
    machine_age_years integer NOT NULL,
    days_since_service integer NOT NULL,
    unit_cost numeric(10,2) NOT NULL,
    defective_units integer NOT NULL
);
"""
rows = [
    f"({i}, '{d}', '{ln}', '{p}', '{s}', {u}, {age}, {days}, "
    f"{cost:.2f}, {defects})"
    for i, d, ln, p, s, u, age, days, cost, defects
    in data.itertuples(index=False, name=None)
]

with open("manufacturing_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_batches VALUES\n")
    f.write(",\n".join(rows) + ";\n")

raw = data.copy()
raw["unit_cost"] = raw["unit_cost"].map(lambda value: f"${value:.2f}")

idx = rng.choice(n, 60, replace=False)
raw.loc[idx, "line"] = raw.loc[idx, "line"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 20, replace=False), "production_date"] = "invalid"
raw.loc[rng.choice(n, 25, replace=False), "unit_cost"] = "unknown"
raw.loc[rng.choice(n, 16, replace=False), "planned_units"] = 0
raw.loc[rng.choice(n, 15, replace=False), "days_since_service"] = -1
raw.loc[rng.choice(n, 12, replace=False), "defective_units"] = -1

idx = rng.choice(n, 14, replace=False)
raw.loc[idx, "defective_units"] = raw.loc[idx, "planned_units"] + 1

pd.concat(
    [raw, raw.sample(30, random_state=21)],
    ignore_index=True
).sample(frac=1, random_state=22).to_csv(
    "batches_raw.csv", index=False
)