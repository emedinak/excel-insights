import pandas as pd

CANONICAL_COLUMNS = [
    "date", "product", "quantity", "unit_price",
    "seller", "channel", "discount_pct", "unit_cost"
]

def standardize_sales_df(raw: pd.DataFrame, mapping: dict) -> pd.DataFrame:
    """
    raw: dataframe read from Excel
    mapping: {canonical_field -> original_column_name}
    Returns: cleaned dataframe with canonical columns + derived metrics
    """
    df = raw.copy()

    # 1) Rename detected columns into canonical names
    rename_dict = {orig: canon for canon, orig in mapping.items()}
    df = df.rename(columns=rename_dict)

    # 2) Keep only canonical columns that exist
    keep = [c for c in CANONICAL_COLUMNS if c in df.columns]
    df = df[keep].copy()

    # 3) Type conversions
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")

    for col in ["quantity", "unit_price", "discount_pct", "unit_cost"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # 4) Basic cleaning
    if "product" in df.columns:
        df["product"] = df["product"].astype(str).str.strip()

    if "seller" in df.columns:
        df["seller"] = df["seller"].astype(str).str.strip()

    if "channel" in df.columns:
        df["channel"] = df["channel"].astype(str).str.strip()

    # 5) Derived metrics
    df["gross_revenue"] = df["quantity"] * df["unit_price"]

    # discount_pct can be like 10 (meaning 10%) or 0.10 (meaning 10%)
    if "discount_pct" in df.columns:
        d = df["discount_pct"].fillna(0)
        d = d.apply(lambda x: x / 100 if x > 1 else x)
        df["discount_pct"] = d
        df["discount_amount"] = df["gross_revenue"] * df["discount_pct"]
    else:
        df["discount_amount"] = 0.0

    df["net_revenue"] = df["gross_revenue"] - df["discount_amount"]

    # Profit only if we have unit_cost
    if "unit_cost" in df.columns:
        df["profit"] = (df["unit_price"] - df["unit_cost"]) * df["quantity"] - df["discount_amount"]
    else:
        df["profit"] = pd.NA

    return df
