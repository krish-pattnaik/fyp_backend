from sqlalchemy import Column, String, Integer, DateTime, Text, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class Product(Base):
    __tablename__ = "products"

    id = Column(String(10), primary_key=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False)
    current_stock = Column(Integer, nullable=False, default=0)
    lead_time = Column(Integer, nullable=False)
    threshold = Column(Integer, nullable=False)
    unit_price = Column(DECIMAL(10, 2), nullable=False)

    sales = relationship("Sale", back_populates="product")
    alerts = relationship("Alert", back_populates="product")
    forecasts = relationship("Forecast", back_populates="product")


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(10), ForeignKey("products.id"), nullable=False)
    month = Column(String(20), nullable=False)
    total_sales = Column(DECIMAL(12, 2), nullable=False)
    orders = Column(Integer, nullable=False)

    product = relationship("Product", back_populates="sales")


class TopProduct(Base):
    __tablename__ = "top_products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(10), ForeignKey("products.id"), nullable=False)
    name = Column(String(255), nullable=False)
    quantity_sold = Column(Integer, nullable=False)


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(String(10), primary_key=True)
    type = Column(String(50))
    product_id = Column(String(10), ForeignKey("products.id"))
    product_name = Column(String(255))
    message = Column(Text)
    severity = Column(String(20))
    created_at = Column(DateTime, default=datetime.utcnow)
    suggested_quantity = Column(Integer)

    product = relationship("Product", back_populates="alerts")


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(String(10), ForeignKey("products.id"), nullable=False)
    date_label = Column(String(20))
    actual = Column(Integer)
    predicted = Column(Integer)

    product = relationship("Product", back_populates="forecasts")
