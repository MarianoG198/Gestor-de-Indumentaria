from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, auth

router = APIRouter(
    prefix="/productos",
    tags=["productos"]
)

get_db = database.get_db

@router.get("/", response_model=List[schemas.Product])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_products(db, skip=skip, limit=limit)

@router.post("/stock", response_model=schemas.StockItem)
def agregar_stock(
    datos: schemas.StockUpdate, 
    db: Session = Depends(get_db),
    token: str = Depends(auth.oauth2_scheme)
):
    resultado = crud.update_product_stock_by_name(
        db,
        nombre_producto=datos.nombre_prenda,
        talle=datos.talle,
        cantidad=datos.cantidad,
        precio=datos.precio
    )
    if not resultado:
        raise HTTPException(status_code=404, detail="Error al actualizar stock")
    return resultado

# RUTA PARA ELIMINAR
@router.delete("/stock/{stock_id}")
def eliminar_stock(
    stock_id: int, 
    db: Session = Depends(get_db), 
    token: str = Depends(auth.oauth2_scheme)
):
    from .. import models
    item = db.query(models.StockItem).filter(models.StockItem.id == stock_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item de stock no encontrado")
    
    db.delete(item)
    db.commit()
    return {"message": "Item eliminado correctamente"}