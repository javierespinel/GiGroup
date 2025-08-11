# RRHH API – Candidatos (FastAPI + SQL Server)

API simple para gestionar **Candidatos** (crear, listar, obtener, actualizar, cambiar estado y eliminar) sobre SQL Server.

## Requisitos
- Python 3.10+
- SQL Server (DB: `RRHH`)
- ODBC Driver 17 for SQL Server

## Instalación
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install fastapi uvicorn python-dotenv sqlalchemy pyodbc
