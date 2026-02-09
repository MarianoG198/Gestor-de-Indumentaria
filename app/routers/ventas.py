from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, auth

router = APIRouter(
    prefix="/ventas",
    tags=["ventas"]
)

@router.post("/", response_model=schemas.VentaResponse)
def crear_venta(venta: schemas.VentaCreate, db: Session = Depends(database.get_db), token: str = Depends(auth.oauth2_scheme)):
    try:
        return crud.registrar_venta(db=db, venta=venta)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[schemas.VentaResponse])
def leer_ventas(db: Session = Depends(database.get_db), token: str = Depends(auth.oauth2_scheme)):
    from .. import models
    # Traemos las ventas de la más nueva a la más vieja
    return db.query(models.Sale).order_by(models.Sale.fecha.desc()).all()