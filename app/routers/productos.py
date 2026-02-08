from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, auth
from ..auth import oauth2_scheme 

router = APIRouter(
    prefix="/productos",
    tags=["productos"]
)

get_db = database.get_db

# 1. Crear producto base (ej: Remera)
@router.post("/", response_model=schemas.Product)
def create_product(
    product: schemas.ProductCreate, 
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    return crud.create_product(db=db, product=product)

# 2. El endpoint que usa tu nuevo formulario de carga por NOMBRE
@router.post("/stock")
def agregar_stock(
    datos: schemas.StockUpdate, 
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    resultado = crud.update_product_stock_by_name(
        db, 
        nombre_producto=datos.nombre_prenda, 
        talle=datos.talle, 
        cantidad=datos.cantidad, 
        precio=datos.precio
    )
    if not resultado:
        raise HTTPException(status_code=404, detail=f"El producto '{datos.nombre_prenda}' no existe. Créalo primero.")
    return {"message": "Stock actualizado correctamente"}

# 3. Listado de productos para la tabla
@router.get("/", response_model=List[schemas.Product])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_products(db, skip=skip, limit=limit)

# 4. (Opcional) Mantengo este por si lo usas, pero corregido para que no dé error
@router.post("/{product_id}/stock/", response_model=schemas.StockItem)
def create_stock_for_product(
    product_id: int, 
    item: schemas.StockItemCreate, 
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
):
    return crud.update_or_create_stock(db=db, stock_data=item, product_id=product_id)