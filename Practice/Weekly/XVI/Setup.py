import numpy as np
import pandas as pd

rng = np.random.default_rng(20261207)

campaigns = pd.DataFrame({
    "campaign_id": range(1, 13),
    "channel": ["Search", "Social", "Display"] * 4,
    "product": ["Home", "Tech", "Clothing"] * 4,
})

# Give each channel campaigns across multiple products.
campaigns["product"] = np.repeat(["Home", "Tech", "Clothing"], 4)

daily = pd.MultiIndex.from_product(
    [pd.date_range("2026-07-01", "2026-09-30"), campaigns["campaign_id"]],
    names=["campaign_date", "campaign_id"],
).to_frame(index=False)

daily = daily.merge(campaigns, on="campaign_id", validate="many_to_one")
n = len(daily)

daily["planned_budget"] = rng.uniform(50, 300, n).round(2)
daily["discount_pct"] = rng.choice([0, 10, 20], n)
daily["impressions"] = rng.poisson(daily["planned_budget"] * 45)

click_probability = daily["channel"].map({
    "Search": 0.045, "Social": 0.025, "Display": 0.012
}).to_numpy()

daily["clicks"] = rng.binomial(
    daily["impressions"].to_numpy(), click_probability
)

conversion_probability = (
    daily["channel"].map({
        "Search": 0.065, "Social": 0.040, "Display": 0.025
    }).to_numpy()
    + 0.001 * daily["discount_pct"].to_numpy()
)

daily["purchases"] = rng.binomial(
    daily["clicks"].to_numpy(), conversion_probability
)
daily["spend"] = (
    daily["planned_budget"] * rng.uniform(0.75, 1.0, n)
).round(2)

daily.insert(0, "record_id", np.arange(1, n + 1))
daily = daily[[
    "record_id", "campaign_date", "campaign_id", "channel", "product",
    "planned_budget", "discount_pct", "impressions", "clicks",
    "purchases", "spend"
]]

ddl = """
CREATE TEMP TABLE practice_campaign_daily (
    record_id integer PRIMARY KEY,
    campaign_date date NOT NULL,
    campaign_id integer NOT NULL,
    channel text NOT NULL,
    product text NOT NULL,
    planned_budget numeric(10,2) NOT NULL,
    discount_pct integer NOT NULL,
    impressions integer NOT NULL,
    clicks integer NOT NULL,
    purchases integer NOT NULL,
    spend numeric(10,2) NOT NULL,
    UNIQUE (campaign_date, campaign_id)
);
"""

rows = [
    f"({i}, '{d:%Y-%m-%d}', {c}, '{ch}', '{p}', "
    f"{b:.2f}, {discount}, {imp}, {click}, {purchase}, {spend:.2f})"
    for i, d, c, ch, p, b, discount, imp, click, purchase, spend
    in daily.itertuples(index=False, name=None)
]

with open("marketing_setup.sql", "w", encoding="utf-8") as f:
    f.write(ddl + "\nINSERT INTO practice_campaign_daily VALUES\n")
    f.write(",\n".join(rows) + ";\n")

raw = daily.copy()
raw["campaign_date"] = raw["campaign_date"].dt.strftime("%Y-%m-%d")
for column in ["planned_budget", "spend"]:
    raw[column] = raw[column].map(lambda value: f"${value:.2f}")
raw["discount_pct"] = raw["discount_pct"].map(lambda value: f"{value}%")

idx = rng.choice(n, 45, replace=False)
raw.loc[idx, "channel"] = raw.loc[idx, "channel"].str.lower().map(
    lambda value: f" {value} "
)
raw.loc[rng.choice(n, 12, replace=False), "campaign_date"] = "invalid"
raw.loc[rng.choice(n, 14, replace=False), "spend"] = "unknown"
raw.loc[rng.choice(n, 10, replace=False), "planned_budget"] = "$-5.00"
raw.loc[rng.choice(n, 9, replace=False), "discount_pct"] = "120%"
raw.loc[rng.choice(n, 11, replace=False), "clicks"] = -1

idx = rng.choice(n, 8, replace=False)
raw.loc[idx, "purchases"] = raw.loc[idx, "clicks"].clip(lower=0) + 1

pd.concat(
    [raw, raw.sample(25, random_state=7)],
    ignore_index=True
).sample(frac=1, random_state=8).to_csv(
    "campaigns_raw.csv", index=False
)