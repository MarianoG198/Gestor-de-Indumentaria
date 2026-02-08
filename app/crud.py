from sqlalchemy.orm import Session
from . import models, schemas
from . import auth 
from sqlalchemy import extract
from fastapi import HTTPException

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(username=user.username, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# --- OPERACIONES DE PRODUCTOS ---

def get_products(db: Session, skip: int = 0, limit: int = 100): # <-- Agrega estos parámetros
    return db.query(models.Product).offset(skip).limit(limit).all()

def create_product(db: Session, product: schemas.ProductBase):
    db_product = models.Product(nombre=product.nombre, categoria=product.categoria)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product_stock_by_name(db: Session, nombre_producto: str, talle: str, cantidad: int, precio: float):
    # 1. Intentamos buscar el producto
    db_product = db.query(models.Product).filter(models.Product.nombre.ilike(nombre_producto)).first()
    
    # 2. ✨ SI NO EXISTE, LO CREAMOS AUTOMÁTICAMENTE ✨
    if not db_product:
        db_product = models.Product(nombre=nombre_producto, descripcion="Creado automáticamente al cargar stock")
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
    
    # 3. Buscamos si ya existe ese talle para ese producto
    db_stock_item = db.query(models.StockItem).filter(
        models.StockItem.producto_id == db_product.id,
        models.StockItem.talle == talle
    ).first()

    if db_stock_item:
        # Si ya existe, sumamos cantidad y actualizamos precio
        db_stock_item.cantidad += cantidad
        db_stock_item.precio = precio 
    else:
        # Si es un talle nuevo, lo creamos
        db_stock_item = models.StockItem(
            producto_id=db_product.id, 
            talle=talle, 
            cantidad=cantidad, 
            precio=precio
        )
        db.add(db_stock_item)

    db.commit()
    db.refresh(db_stock_item)
    return db_stock_item

# --- OPERACIONES DE STOCK ---

def update_or_create_stock(db: Session, stock_data: schemas.StockItemCreate, product_id: int):
    # Buscamos si ya existe ese talle para ese producto
    db_item = db.query(models.StockItem).filter(
        models.StockItem.producto_id == product_id,
        models.StockItem.talle == stock_data.talle
    ).first()

    if db_item:
        # Si existe, sumamos la cantidad y actualizamos precio
        db_item.cantidad += stock_data.cantidad
        db_item.precio_venta = stock_data.precio_venta
    else:
        # Si no existe, lo creamos
        db_item = models.StockItem(**stock_data.dict(), producto_id=product_id)
        db.add(db_item)
    
    db.commit()
    db.refresh(db_item)
    return db_item

# --- OPERACIONES DE VENTAS ---

def create_venta(db: Session, venta: schemas.VentaCreate):
    db_venta = models.Venta(total=venta.total, detalle=venta.detalle)
    db.add(db_venta)
    # Aquí es donde en el futuro restaremos el stock automáticamente
    db.commit()
    db.refresh(db_venta)
    return db_venta

def registrar_venta(db: Session, venta: schemas.VentaCreate):
    # 1. Buscar el item de stock
    db_stock = db.query(models.StockItem).filter(
        models.StockItem.producto_id == venta.producto_id,
        models.StockItem.talle == venta.talle
    ).first()

    if not db_stock:
        return {"error": "No existe el producto o el talle"}
    
    if db_stock.cantidad < venta.cantidad:
        return {"error": f"Stock insuficiente. Solo quedan {db_stock.cantidad} unidades"}

    # 2. Descontar stock
    db_stock.cantidad -= venta.cantidad

    # 3. Calcular total y guardar venta
    total_venta = db_stock.precio_venta * venta.cantidad
    nueva_venta = models.Venta(
        producto_id=venta.producto_id,
        talle=venta.talle,
        cantidad=venta.cantidad,
        total=total_venta
    )

    db.add(nueva_venta)
    db.commit()
    db.refresh(nueva_venta)
    return nueva_venta

def get_ventas(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Venta).offset(skip).limit(limit).all()

def get_reporte_ventas(db: Session, mes: int = None, anio: int = None):
    query = db.query(models.Venta)
    if anio:
        query = query.filter(extract('year', models.Venta.fecha) == anio)
    if mes:
        query = query.filter(extract('month', models.Venta.fecha) == mes)
    return query.all()



def registrar_venta(db: Session, venta: schemas.VentaCreate):
    total_venta = 0
    detalles_a_guardar = []
    items_stock_a_actualizar = []

    # 1. Creamos la venta (cabezal)
    nueva_venta = models.Sale(cliente=venta.cliente, total=0)
    db.add(nueva_venta)
    db.flush() # Genera el ID sin cerrar la transacción

    # 2. Procesamos cada prenda de la lista
    for item in venta.items:
        # Buscar producto
        prod = db.query(models.Product).filter(models.Product.nombre.ilike(item.nombre_prenda)).first()
        if not prod:
            db.rollback()
            raise HTTPException(status_code=404, detail=f"No existe: {item.nombre_prenda}")

        # Buscar stock
        stock = db.query(models.StockItem).filter(
            models.StockItem.producto_id == prod.id, 
            models.StockItem.talle == item.talle
        ).first()

        if not stock or stock.cantidad < item.cantidad:
            db.rollback()
            raise HTTPException(status_code=400, detail=f"Sin stock de {item.nombre_prenda} talle {item.talle}")

        # Cálculos
        subtotal = stock.precio * item.cantidad
        total_venta += subtotal
        stock.cantidad -= item.cantidad # Descontamos stock

        # Creamos el detalle
        detalle = models.SaleDetail(
            venta_id=nueva_venta.id,
            producto_id=prod.id,
            talle=item.talle,
            cantidad=item.cantidad,
            precio_unitario=stock.precio
        )
        db.add(detalle)

    nueva_venta.total = total_venta
    db.commit()
    db.refresh(nueva_venta)
    return nueva_venta