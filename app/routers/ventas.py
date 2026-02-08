from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, auth

router = APIRouter(
    prefix="/ventas",
    tags=["ventas"]
)

# Dependencia para la base de datos
get_db = database.get_db

@router.post("/", response_model=schemas.VentaResponse)
def crear_venta(
    venta: schemas.VentaCreate, 
    db: Session = Depends(get_db), 
    token: str = Depends(auth.oauth2_scheme)
):
    """
    Registra una nueva venta con múltiples productos y descuenta el stock.
    """
    try:
        nueva_venta = crud.registrar_venta(db=db, venta=venta)
        return nueva_venta
    except Exception as e:
        # Si el error viene del stock insuficiente o producto no encontrado
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.VentaResponse])
def leer_ventas(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    token: str = Depends(auth.oauth2_scheme)
):
    """
    Lista las ventas realizadas (Historial).
    """
    from .. import models
    ventas = db.query(models.Sale).offset(skip).limit(limit).all()
    return ventas