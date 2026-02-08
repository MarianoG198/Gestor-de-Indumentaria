from app.database import SessionLocal, engine # Importamos 'engine' también
from app import crud, schemas, models

def crear_usuario_inicial():
    # 1. ESTA ES LA LÍNEA MAESTRA: Crea las tablas en el nuevo archivo .db
    models.Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    # Cambia estos datos por los que tú quieras usar
    username_admin = "admin" 
    password_admin = "marisol123"

    # Ahora sí podemos buscar porque la tabla 'users' ya existe
    user_exists = crud.get_user_by_username(db, username=username_admin)
    if not user_exists:
        user_in = schemas.UserCreate(username=username_admin, password=password_admin)
        crud.create_user(db=db, user=user_in)
        print(f"✅ Usuario '{username_admin}' creado con éxito en la nueva base de datos.")
    else:
        print("ℹ️ El usuario ya existe.")
    db.close()

if __name__ == "__main__":
    crear_usuario_inicial()