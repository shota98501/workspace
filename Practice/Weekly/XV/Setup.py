import numpy as np
import pandas as pd

rng = np.random.default_rng(20261130)
n = 3000

plan = rng.choice(["Starter", "Team", "Business"], n, p=[.45, .35, .20])
channel = rng.choice(["Organic", "Paid", "Partner"], n)
renewal_date = (
    pd.Timestamp("2026-07-01")
    + pd.to_timedelta(rng.integers(0, 92, n), unit="D")
)
tenure = rng.integers(1, 37, n)
seats = rng.integers(1, 16, n)
tickets = rng.poisson(1.5, n)
active_days = rng.integers(0, 31, n)

price = pd.Series(plan).map({
    "Starter": 9.50, "Team": 18.75, "Business": 32.40
}).to_numpy()
prior_mrr = np.round(price * seats, 2)

logit = (
    -0.3
    + 0.09 * active_days
    + 0.025 * tenure
    - 0.25 * tickets
    + 0.35 * (plan == "Business")
)
renewed = rng.binomial(1, 1 / (1 + np.exp(-logit)))

seat_change = rng.choice([-2, -1, 0, 1, 2], n, p=[.10, .15, .50, .15, .10])
new_seats = np.maximum(1, seats + seat_change)
renewed_mrr = np.round(price * new_seats * renewed, 2)

data = pd.DataFrame({
    "account_id": np.arange(1, n + 1),
    "renewal_date": renewal_date.strftime("%Y-%m-%d"),
    "plan": plan,
    "channel": channel,
    "tenure_months": tenure,
    "seats": seats,
    "support_tickets_30d": tickets,
    "active_days_30d": active_days,
    "prior_mrr": prior_mrr,
    "renewed": renewed,
    "renewed_mrr": renewed_mrr,
})

ddl = """
CREATE TEMP TABLE practice_renewals (
    account_id integer PRIMARY KEY,
    renewal_date date NOT NULL,
    plan text NOT NULL,
    channel text NOT NULL,
    tenure_months integer NOT NULL,
    seats integer NOT NULL,
    support_tickets_30d integer NOT NULL,
    active_days_30d integer NOT NULL,
    prior_mrr numeric(10,2) NOT NULL,
    renewed integer NOT NULL CHECK (renewed IN (0,1)),
    renewed_mrr numeric(10,2) NOT NULL
);
"""
rows = [
    f"({i}, '{d}', '{p}', '{c}', {t}, {s}, {q}, {a}, "
    f"{before:.2f}, {r}, {after:.2f})"
    for i, d, p, c, t, s, q, a, before, r, after
    in data.itertuples(index=False, name=None)
]
with open("renewal_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_renewals VALUES\n")
    f.write(",\n".join(rows) + ";\n")

raw = data.copy()
for column in ["prior_mrr", "renewed_mrr"]:
    raw[column] = raw[column].map(lambda value: f"${value:.2f}")

idx = rng.choice(n, 75, replace=False)
raw.loc[idx, "plan"] = raw.loc[idx, "plan"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 30, replace=False), "renewal_date"] = "invalid"
raw.loc[rng.choice(n, 35, replace=False), "prior_mrr"] = "unknown"
raw.loc[rng.choice(n, 18, replace=False), "seats"] = 0
raw.loc[rng.choice(n, 20, replace=False), "active_days_30d"] = 35
raw.loc[rng.choice(n, 15, replace=False), "renewed"] = 2
raw.loc[rng.choice(n, 16, replace=False), "renewed_mrr"] = "$-10.00"

pd.concat(
    [raw, raw.sample(40, random_state=30)],
    ignore_index=True
).sample(frac=1, random_state=31).to_csv(
    "renewals_raw.csv", index=False
)