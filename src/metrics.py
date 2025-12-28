import pandas as pd

def product_most_money(df: pd.DataFrame) -> dict:
    """
    If profit exists -> rank by profit.
    Else -> rank by net_revenue.
    """
    if df["profit"].notna().any():
        agg = df.groupby("product", dropna=False)["profit"].sum().sort_values(ascending=False)
        return {"metric": "profit", "top": agg.head(10)}
    else:
        agg = df.groupby("product", dropna=False)["net_revenue"].sum().sort_values(ascending=False)
        return {"metric": "net_revenue", "top": agg.head(10)}

def month_sold_least(df: pd.DataFrame) -> pd.Series:
    tmp = df.dropna(subset=["date"]).copy()
    tmp["month"] = tmp["date"].dt.to_period("M").astype(str)
    return tmp.groupby("month")["net_revenue"].sum().sort_values(ascending=True)

def best_seller(df: pd.DataFrame) -> pd.Series:
    if "seller" not in df.columns:
        return pd.Series(dtype=float)
    tmp = df.dropna(subset=["seller"]).copy()
    return tmp.groupby("seller")["net_revenue"].sum().sort_values(ascending=False)

def online_vs_store(df: pd.DataFrame) -> pd.Series:
    if "channel" not in df.columns:
        return pd.Series(dtype=float)
    tmp = df.dropna(subset=["channel"]).copy()
    return tmp.groupby("channel")["net_revenue"].sum().sort_values(ascending=False)

def discounts_hurting(df: pd.DataFrame) -> dict:
    """
    Compare rows with discount vs without discount
    and show revenue + average discount.
    """
    has_discount = df["discount_amount"] > 0
    with_d = df[has_discount]
    without_d = df[~has_discount]

    return {
        "with_discount": {
            "rows": int(with_d.shape[0]),
            "net_revenue": float(with_d["net_revenue"].sum()),
            "avg_discount_pct": float(with_d["discount_pct"].mean()) if "discount_pct" in df.columns else 0.0,
        },
        "without_discount": {
            "rows": int(without_d.shape[0]),
            "net_revenue": float(without_d["net_revenue"].sum()),
            "avg_discount_pct": 0.0,
        }
    }
