from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String, index=True)
    descripcion = Column(String, nullable=True)
    
    # Relación con el stock
    items = relationship("StockItem", back_populates="producto", cascade="all, delete-orphan")

class StockItem(Base):
    __tablename__ = "stock_items"
    id = Column(Integer, primary_key=True, index=True)
    producto_id = Column(Integer, ForeignKey("products.id"))
    talle = Column(String)
    cantidad = Column(Integer)
    precio = Column(Float, default=0.0)
    
    producto = relationship("Product", back_populates="items")

class Sale(Base):
    __tablename__ = "sales"
    id = Column(Integer, primary_key=True, index=True)
    cliente = Column(String)
    fecha = Column(DateTime, default=datetime.utcnow)
    total = Column(Float)
    
    detalles = relationship("SaleDetail", back_populates="venta")

class SaleDetail(Base):
    __tablename__ = "sale_details"
    id = Column(Integer, primary_key=True, index=True)
    venta_id = Column(Integer, ForeignKey("sales.id"))
    producto_id = Column(Integer, ForeignKey("products.id"))
    talle = Column(String)
    cantidad = Column(Integer)
    precio_unitario = Column(Float)

    venta = relationship("Sale", back_populates="detalles")
    # Relación opcional para obtener el nombre del producto fácil
    producto = relationship("Product")