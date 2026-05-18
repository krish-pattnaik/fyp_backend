try:
    from prophet import Prophet
    import pandas as pd

    # Eagerly test that Prophet actually works at runtime.
    # The 'stan_backend' AttributeError only surfaces when .fit() is called,
    # so we do a tiny smoke-test here at import time to detect broken installs.
    def _prophet_sanity_check():
        import pandas as _pd
        _df = _pd.DataFrame({
            "ds": _pd.date_range("2023-01-01", periods=4, freq="MS"),
            "y": [10.0, 12.0, 11.0, 13.0],
        })
        _m = Prophet(yearly_seasonality=False, weekly_seasonality=False, daily_seasonality=False)
        _m.fit(_df)

    _prophet_sanity_check()
    PROPHET_AVAILABLE = True

except Exception:
    # Catches ImportError AND runtime errors like
    # AttributeError: 'Prophet' object has no attribute 'stan_backend'
    PROPHET_AVAILABLE = False

from sqlalchemy.orm import Session
from models import Sale, Forecast
from typing import List, Dict, Any


# ── helpers ──────────────────────────────────────────────────────────────────

MONTH_MAP = {
    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
    "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
    "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
}

MONTH_LABELS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def _stored_forecasts(db: Session, product_id: str) -> List[Dict[str, Any]]:
    """Return forecasts already saved in the DB for this product."""
    rows = db.query(Forecast).filter(Forecast.product_id == product_id).all()
    return [
        {"date_label": f.date_label, "actual": f.actual, "predicted": f.predicted}
        for f in rows
    ]


def _linear_forecast(sales_rows: list, periods: int = 6) -> List[Dict[str, Any]]:
    """
    Simple linear-trend fallback when Prophet is unavailable.
    Uses least-squares slope over historical orders to project future months.
    """
    n = len(sales_rows)
    if n == 0:
        return []

    ys = [r["y"] for r in sales_rows]
    xs = list(range(n))

    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    denom = sum((x - mean_x) ** 2 for x in xs) or 1
    slope = sum((xs[i] - mean_x) * (ys[i] - mean_y) for i in range(n)) / denom
    intercept = mean_y - slope * mean_x

    results = []

    # Historical points — actual + fitted line
    for i, row in enumerate(sales_rows):
        predicted = max(0, round(intercept + slope * i))
        results.append({
            "date_label": row["label"],
            "actual": int(row["y"]),
            "predicted": predicted,
        })

    # Future projected points
    last_ds = sales_rows[-1]["ds"]   # "YYYY-MM-01"
    year, month, _ = map(int, last_ds.split("-"))

    for i in range(1, periods + 1):
        month += 1
        if month > 12:
            month = 1
            year += 1
        label = f"{MONTH_LABELS[month - 1]} {year}"
        predicted = max(0, round(intercept + slope * (n - 1 + i)))
        results.append({"date_label": label, "actual": None, "predicted": predicted})

    return results


def _sales_to_rows(sales) -> list:
    """Convert ORM Sale objects to plain dicts suitable for forecasting."""
    rows = []
    for s in sales:
        parts = s.month.split()
        if len(parts) == 2:
            m, y = parts
            month_num = MONTH_MAP.get(m[:3], "01")
            date_str = f"{y}-{month_num}-01"
            rows.append({"ds": date_str, "y": float(s.orders), "label": s.month})
    return rows


# ── public API ────────────────────────────────────────────────────────────────

def generate_forecast(db: Session, product_id: str, periods: int = 6) -> List[Dict[str, Any]]:
    """
    Generate demand forecast for a product.

    Priority:
      1. Prophet (if fully functional at runtime)
      2. Stored forecasts from the DB
      3. Linear-trend projection computed from sales history
    """
    # ── 1. Try Prophet ────────────────────────────────────────────────────────
    if PROPHET_AVAILABLE:
        sales = (
            db.query(Sale)
            .filter(Sale.product_id == product_id)
            .order_by(Sale.month)
            .all()
        )
        rows = _sales_to_rows(sales)

        if len(rows) >= 3:
            try:
                import pandas as _pd

                df = _pd.DataFrame(rows)[["ds", "y"]]
                df["ds"] = _pd.to_datetime(df["ds"])
                df = df.sort_values("ds")

                model = Prophet(
                    yearly_seasonality=True,
                    weekly_seasonality=False,
                    daily_seasonality=False,
                )
                model.fit(df)

                future = model.make_future_dataframe(periods=periods, freq="MS")
                forecast_df = model.predict(future)

                actual_map = {r["ds"]: r["y"] for r in rows}
                results = []
                for _, row in forecast_df.iterrows():
                    label = row["ds"].strftime("%b %Y")
                    ds_key = row["ds"].strftime("%Y-%m-%d")
                    actual_val = actual_map.get(ds_key)
                    results.append({
                        "date_label": label,
                        "actual": int(actual_val) if actual_val is not None else None,
                        "predicted": max(0, int(round(row["yhat"]))),
                    })
                return results

            except Exception:
                pass  # Prophet failed at runtime — fall through to next option

    # ── 2. Stored DB forecasts ────────────────────────────────────────────────
    stored = _stored_forecasts(db, product_id)
    if stored:
        return stored

    # ── 3. Linear-trend fallback (always works, no ML deps needed) ────────────
    sales = (
        db.query(Sale)
        .filter(Sale.product_id == product_id)
        .order_by(Sale.month)
        .all()
    )
    rows = _sales_to_rows(sales)
    if rows:
        return _linear_forecast(rows, periods=periods)

    return []