from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class ProductBase(BaseModel):
    id: str
    name: str
    category: str
    current_stock: int
    lead_time: int
    threshold: int
    unit_price: Decimal

    class Config:
        from_attributes = True


class ProductResponse(ProductBase):
    pass


class SaleBase(BaseModel):
    id: int
    product_id: str
    month: str
    total_sales: Decimal
    orders: int

    class Config:
        from_attributes = True


class SaleResponse(SaleBase):
    pass


class TopProductBase(BaseModel):
    id: int
    product_id: str
    name: str
    quantity_sold: int

    class Config:
        from_attributes = True


class TopProductResponse(TopProductBase):
    pass


class AlertBase(BaseModel):
    id: str
    type: Optional[str] = None
    product_id: Optional[str] = None
    product_name: Optional[str] = None
    message: Optional[str] = None
    severity: Optional[str] = None
    created_at: Optional[datetime] = None
    suggested_quantity: Optional[int] = None

    class Config:
        from_attributes = True


class AlertResponse(AlertBase):
    pass


class ForecastBase(BaseModel):
    id: int
    product_id: str
    date_label: str
    actual: Optional[int] = None
    predicted: Optional[int] = None

    class Config:
        from_attributes = True


class ForecastResponse(ForecastBase):
    pass


class DashboardSummary(BaseModel):
    total_products: int
    total_sales: float
    low_stock_items: int
    active_alerts: int
    sales_trend: List[dict]
    top_products: List[dict]
    recent_alerts: List[dict]


class HealthResponse(BaseModel):
    status: str
    db_connected: bool
    message: str
