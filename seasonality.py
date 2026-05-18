from sqlalchemy.orm import Session
from sqlalchemy import func
from models import Sale, Product
from typing import List, Dict, Any

try:
    import holidays
    HOLIDAYS_AVAILABLE = True
except ImportError:
    HOLIDAYS_AVAILABLE = False

FESTIVAL_MONTHS = {
    "Oct": "Navratri / Dussehra",
    "Nov": "Diwali / Black Friday",
    "Dec": "Christmas / New Year",
    "Jan": "Republic Day Sales",
    "Feb": "Valentine's Day",
    "Mar": "Holi",
    "Apr": "End-of-season",
    "May": "Summer Peak",
    "Jun": "Mid-year Sale",
    "Jul": "Monsoon Season",
    "Aug": "Independence Day",
    "Sep": "Onam / Back-to-School",
}


def get_seasonality_summary(db: Session) -> List[Dict[str, Any]]:
    """Get cross-product seasonality summary grouped by month."""
    sales = db.query(Sale).all()

    month_data: Dict[str, Dict] = {}
    for s in sales:
        parts = s.month.split()
        if not parts:
            continue
        mon = parts[0][:3]
        if mon not in month_data:
            month_data[mon] = {
                "month": mon,
                "festival": FESTIVAL_MONTHS.get(mon, "Regular"),
                "total_orders": 0,
                "total_sales": 0.0,
                "product_count": 0,
            }
        month_data[mon]["total_orders"] += s.orders
        month_data[mon]["total_sales"] += float(s.total_sales)
        month_data[mon]["product_count"] += 1

    result = list(month_data.values())
    month_order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    result.sort(key=lambda x: month_order.index(x["month"]) if x["month"] in month_order else 99)
    return result


def get_product_seasonality(db: Session, product_id: str) -> Dict[str, Any]:
    """Get seasonality data for a specific product."""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        return {}

    sales = db.query(Sale).filter(Sale.product_id == product_id).order_by(Sale.month).all()

    monthly = []
    for s in sales:
        parts = s.month.split()
        mon = parts[0][:3] if parts else "?"
        monthly.append({
            "month": s.month,
            "short_month": mon,
            "orders": s.orders,
            "total_sales": float(s.total_sales),
            "festival": FESTIVAL_MONTHS.get(mon, "Regular"),
        })

    avg_orders = sum(m["orders"] for m in monthly) / len(monthly) if monthly else 0
    peak_months = [m for m in monthly if m["orders"] > avg_orders * 1.2]
    low_months = [m for m in monthly if m["orders"] < avg_orders * 0.8]

    return {
        "product_id": product_id,
        "product_name": product.name,
        "category": product.category,
        "monthly_data": monthly,
        "avg_orders": round(avg_orders, 1),
        "peak_months": [m["month"] for m in peak_months],
        "low_months": [m["month"] for m in low_months],
        "risk_level": "High" if len(peak_months) >= 3 else "Medium" if len(peak_months) >= 1 else "Low",
    }
