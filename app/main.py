from fastapi import FastAPI
from .database import engine
from . import models
from .routers import productos
from .routers import auth
from .routers import ventas
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


# Esto crea las tablas en el archivo .db si no existen
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Gestor de Uniformes")

app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(ventas.router)



@app.get("/")
def read_root():
    return {"message": "Bienvenido al Gestor de Stock de Uniformes"}



# Montamos la carpeta frontend para que sea accesible
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/gui")
def principal():
    return FileResponse("frontend/index.html")