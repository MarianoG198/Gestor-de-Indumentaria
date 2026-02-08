# 👕 Sistema de Gestión de Indumentaria (Full-Stack)

Este es un sistema integral de gestión de stock y ventas diseñado para negocios de indumentaria. Permite administrar productos por talles, controlar el inventario en tiempo real y registrar ventas con múltiples ítems.

## 🚀 Características principales
- **Autenticación Segura:** Sistema de login basado en JWT (JSON Web Tokens).
- **Gestión de Stock:** Carga de productos con lógica de "actualizar si existe o crear si es nuevo".
- **Sistema de Ventas:** Interfaz dinámica para agregar múltiples prendas a una sola transacción.
- **Backend Robusto:** Desarrollado con FastAPI, validaciones con Pydantic y ORM (SQLAlchemy).
- **Frontend Responsivo:** Interfaz limpia y funcional construida con Bootstrap 5.

## 🛠️ Tecnologías utilizadas

**Backend:**
- **Python 3.10+**
- **FastAPI:** Framework de alto rendimiento para la API.
- **SQLite:** Base de datos relacional.
- **SQLAlchemy:** ORM para la gestión de datos.
- **Passlib & Jose:** Para hashing de contraseñas y manejo de tokens JWT.

**Frontend:**
- **HTML5 & CSS3**
- **JavaScript (Vanilla):** Lógica asíncrona para consumo de APIs (Fetch API).
- **Bootstrap 5:** Framework de diseño.
