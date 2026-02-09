from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime 

# --- Esquemas de Usuario ---
class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

# --- Esquemas para el Stock (Talles y Precios) ---
class StockItemBase(BaseModel):
    talle: str
    cantidad: int = Field(..., ge=0)
    precio: float = Field(..., ge=0)

class StockItemCreate(StockItemBase):
    pass

class StockItem(StockItemBase):
    id: int
    producto_id: int

    class Config:
        from_attributes = True

# --- Esquemas para el Producto ---
class ProductBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None 

class ProductCreate(ProductBase):
    items: List[StockItemCreate] = []

class Product(ProductBase):
    id: int
    items: List[StockItem] = []

    class Config:
        from_attributes = True

# --- Esquemas para la Venta (Entrada) ---
class VentaItem(BaseModel):
    nombre_prenda: str
    talle: str
    cantidad: int

class VentaCreate(BaseModel):
    cliente: str
    items: List[VentaItem]

# --- Esquemas para la Venta (Salida/Historial) ---
class SaleDetailResponse(BaseModel):
    id: int
    producto_id: int
    talle: str
    cantidad: int
    precio_unitario: float

    class Config:
        from_attributes = True

class VentaResponse(BaseModel):
    id: int
    cliente: str
    fecha: datetime
    total: float
    detalles: List[SaleDetailResponse]

    class Config:
        from_attributes = True

# --- Esquema para actualización de Stock desde GUI ---
class StockUpdate(BaseModel):
    nombre_prenda: str 
    talle: str
    cantidad: int
    precio: float