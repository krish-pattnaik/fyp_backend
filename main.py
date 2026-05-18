from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import io
import csv
from datetime import datetime

# ML imports — wrapped so server starts even without Prophet/pandas
try:
    import pandas as pd
    import numpy as np
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

from database import get_db, check_db_connection, engine
from models import Product, Sale, TopProduct, Alert, Forecast
import models
import schemas
from forecasting import generate_forecast
from reorder_alerts import check_and_generate_reorder_alerts, get_reorder_summary
from seasonality import get_seasonality_summary, get_product_seasonality

# Create all tables on startup
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="RetailIQ API",
    description="Retail Demand & Supply Chain Optimizer",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────────────────────
# Health & Root
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    return {"message": "RetailIQ API is running", "version": "1.0.0"}


@app.get("/health", response_model=schemas.HealthResponse, tags=["Health"])
def health_check():
    db_status = check_db_connection()
    connected = db_status is True
    return schemas.HealthResponse(
        status="ok" if connected else "degraded",
        db_connected=connected,
        message="All systems operational" if connected else str(db_status),
    )


# ─────────────────────────────────────────────────────────────────────────────
# Products
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/products", response_model=List[schemas.ProductResponse], tags=["Products"])
def get_products(db: Session = Depends(get_db)):
    return db.query(Product).all()


@app.get("/products/{product_id}", response_model=schemas.ProductResponse, tags=["Products"])
def get_product(product_id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


# ─────────────────────────────────────────────────────────────────────────────
# Inventory
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/inventory", response_model=List[schemas.ProductResponse], tags=["Inventory"])
def get_inventory(db: Session = Depends(get_db)):
    return db.query(Product).order_by(Product.current_stock.asc()).all()


# ─────────────────────────────────────────────────────────────────────────────
# Sales
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/sales", response_model=List[schemas.SaleResponse], tags=["Sales"])
def get_sales(db: Session = Depends(get_db)):
    return db.query(Sale).all()


@app.post("/sales/upload", tags=["Sales"])
async def upload_sales(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are accepted")

    content = await file.read()
    decoded = content.decode("utf-8")
    reader = csv.DictReader(io.StringIO(decoded))

    inserted = 0
    errors = []

    for i, row in enumerate(reader):
        try:
            sale = Sale(
                product_id=row["product_id"].strip(),
                month=row["month"].strip(),
                total_sales=float(row["total_sales"]),
                orders=int(row["orders"]),
            )
            db.add(sale)
            inserted += 1
        except Exception as e:
            errors.append({"row": i + 2, "error": str(e)})

    db.commit()
    return {"inserted": inserted, "errors": errors}


# ─────────────────────────────────────────────────────────────────────────────
# Top Products
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/top-products", response_model=List[schemas.TopProductResponse], tags=["Products"])
def get_top_products(db: Session = Depends(get_db)):
    return db.query(TopProduct).order_by(TopProduct.quantity_sold.desc()).all()


# ─────────────────────────────────────────────────────────────────────────────
# Alerts
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/alerts", response_model=List[schemas.AlertResponse], tags=["Alerts"])
def get_alerts(
    include_reorder: bool = Query(False),
    db: Session = Depends(get_db),
):
    query = db.query(Alert)
    if not include_reorder:
        query = query.filter(Alert.type != "reorder")
    return query.order_by(Alert.created_at.desc()).all()


@app.post("/alerts/check-reorder", tags=["Alerts"])
def trigger_reorder_check(db: Session = Depends(get_db)):
    new_alerts = check_and_generate_reorder_alerts(db)
    summary = get_reorder_summary(db)
    return {
        "alerts_generated": len(new_alerts),
        "summary": summary,
        "alerts": [
            {
                "id": a.id,
                "product_name": a.product_name,
                "severity": a.severity,
                "message": a.message,
                "suggested_quantity": a.suggested_quantity,
            }
            for a in new_alerts
        ],
    }


# ─────────────────────────────────────────────────────────────────────────────
# Forecasting
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/forecast/{product_id}", tags=["Forecast"])
def get_forecast(product_id: str, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    try:
        data = generate_forecast(db, product_id, periods=6)
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Forecast unavailable: {str(e)}")

    if not data:
        raise HTTPException(status_code=404, detail="No forecast data available for this product")

    return {
        "product_id": product_id,
        "product_name": product.name,
        "forecast": data,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Dashboard Summary
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/dashboard/summary", tags=["Dashboard"])
def get_dashboard_summary(db: Session = Depends(get_db)):
    total_products = db.query(func.count(Product.id)).scalar() or 0

    total_sales_result = db.query(func.sum(Sale.total_sales)).scalar()
    total_sales = float(total_sales_result) if total_sales_result else 0.0

    low_stock_items = (
        db.query(func.count(Product.id))
        .filter(Product.current_stock <= Product.threshold)
        .scalar()
        or 0
    )

    active_alerts = db.query(func.count(Alert.id)).scalar() or 0

    # Sales trend — aggregate by month
    sales_raw = db.query(Sale.month, func.sum(Sale.total_sales)).group_by(Sale.month).all()
    month_order_map = {
        "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
        "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12,
    }

    def month_sort_key(item):
        parts = item[0].split()
        if len(parts) == 2:
            mon, yr = parts
            return int(yr) * 100 + month_order_map.get(mon[:3], 0)
        return 0

    sales_raw_sorted = sorted(sales_raw, key=month_sort_key)
    sales_trend = [
        {"month": row[0], "total_sales": float(row[1])} for row in sales_raw_sorted
    ]

    # Top products
    top = db.query(TopProduct).order_by(TopProduct.quantity_sold.desc()).limit(5).all()
    top_products = [{"name": t.name, "quantity_sold": t.quantity_sold} for t in top]

    # Recent alerts
    recent_raw = db.query(Alert).order_by(Alert.created_at.desc()).limit(3).all()
    recent_alerts = [
        {
            "id": a.id,
            "product_name": a.product_name,
            "message": a.message,
            "severity": a.severity,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in recent_raw
    ]

    return {
        "total_products": total_products,
        "total_sales": total_sales,
        "low_stock_items": low_stock_items,
        "active_alerts": active_alerts,
        "sales_trend": sales_trend,
        "top_products": top_products,
        "recent_alerts": recent_alerts,
    }


# ─────────────────────────────────────────────────────────────────────────────
# Seasonality
# ─────────────────────────────────────────────────────────────────────────────

@app.get("/seasonality/summary", tags=["Seasonality"])
def seasonality_summary(db: Session = Depends(get_db)):
    return get_seasonality_summary(db)


@app.get("/seasonality/{product_id}", tags=["Seasonality"])
def product_seasonality(product_id: str, db: Session = Depends(get_db)):
    data = get_product_seasonality(db, product_id)
    if not data:
        raise HTTPException(status_code=404, detail="Product not found")
    return data
