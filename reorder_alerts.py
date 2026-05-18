from sqlalchemy.orm import Session
from models import Product, Alert
from datetime import datetime
import uuid


def check_and_generate_reorder_alerts(db: Session) -> list:
    """
    Scan all products and generate reorder alerts for those below threshold.
    Deletes old reorder alerts before regenerating.
    """
    # Remove existing reorder alerts
    db.query(Alert).filter(Alert.type == "reorder").delete()
    db.commit()

    products = db.query(Product).all()
    new_alerts = []

    for product in products:
        if product.current_stock <= product.threshold:
            severity = "critical" if product.current_stock <= product.threshold // 2 else "warning"
            suggested_qty = (product.threshold * 3) - product.current_stock

            alert_id = f"A{str(uuid.uuid4().int)[:7]}"
            alert = Alert(
                id=alert_id,
                type="reorder",
                product_id=product.id,
                product_name=product.name,
                message=(
                    f"{product.name} is below reorder point. "
                    f"Current stock: {product.current_stock}, Threshold: {product.threshold}. "
                    f"Lead time: {product.lead_time} days."
                ),
                severity=severity,
                created_at=datetime.utcnow(),
                suggested_quantity=max(suggested_qty, 10),
            )
            db.add(alert)
            new_alerts.append(alert)

    db.commit()
    return new_alerts


def get_reorder_summary(db: Session) -> dict:
    """Return a summary of reorder status across all products."""
    products = db.query(Product).all()
    critical = [p for p in products if p.current_stock <= p.threshold // 2]
    warning = [p for p in products if p.threshold // 2 < p.current_stock <= p.threshold]
    ok = [p for p in products if p.current_stock > p.threshold]

    return {
        "critical_count": len(critical),
        "warning_count": len(warning),
        "ok_count": len(ok),
        "critical_products": [p.id for p in critical],
        "warning_products": [p.id for p in warning],
    }
