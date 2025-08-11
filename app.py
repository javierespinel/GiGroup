import os, urllib.parse
from typing import Optional
from datetime import date
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

odbc_raw = os.getenv("SQLSERVER_CONN")
if not odbc_raw:
    raise RuntimeError("Falta la variable SQLSERVER_CONN en .env")

params = urllib.parse.quote_plus(odbc_raw)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", fast_executemany=True)

app = FastAPI(title="RRHH")

class CandidatoCreate(BaseModel):
    nombre: str
    apellido: str
    tipoDocumentoId: Optional[int] = None
    documento: str = Field(..., min_length=1, max_length=30)
    fechaNacimiento: Optional[date] = None
    rhId: Optional[int] = None
    ciudadExpedicionId: Optional[int] = None
    ciudadNacimientoId: Optional[int] = None
    ciudadDomicilioId: Optional[int] = None

@app.post("/candidatos")
def crear_candidato(data: CandidatoCreate):
    try:
        with engine.begin() as con:
            new_id = con.execute(
                text("""
                    INSERT INTO dbo.Candidatos
                    (Nombre,Apellido,TipoDocumentoId,Documento,FechaNacimiento,RHId,CiudadExpedicionId,CiudadNacimientoId,CiudadDomicilioId)
                    OUTPUT INSERTED.Id
                    VALUES (:n,:a,:td,:doc,:fn,:rh,:ce,:cn,:cd)
                """),
                {
                    "n": data.nombre, "a": data.apellido, "td": data.tipoDocumentoId,
                    "doc": data.documento, "fn": data.fechaNacimiento, "rh": data.rhId,
                    "ce": data.ciudadExpedicionId, "cn": data.ciudadNacimientoId, "cd": data.ciudadDomicilioId
                }
            ).scalar()
        return {"id": new_id, "mensaje": "candidato creado"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/candidatos/{id}")
def obtener_candidato(id: int):
    with engine.begin() as con:
        row = con.execute(text("SELECT * FROM dbo.Candidatos WHERE Id=:id"), {"id": id}).mappings().first()
    if not row:
        raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return dict(row)

class CandidatoUpdate(CandidatoCreate):
    pass

@app.put("/candidatos/{id}")
def actualizar_candidato(id: int, data: CandidatoUpdate):
    sql = """
      UPDATE dbo.Candidatos
         SET Nombre=:n, Apellido=:a, TipoDocumentoId=:td, Documento=:doc,
             FechaNacimiento=:fn, RHId=:rh, CiudadExpedicionId=:ce,
             CiudadNacimientoId=:cn, CiudadDomicilioId=:cd
       WHERE Id=:id
    """
    with engine.begin() as con:
        res = con.execute(text(sql), {
            "n": data.nombre, "a": data.apellido, "td": data.tipoDocumentoId,
            "doc": data.documento, "fn": data.fechaNacimiento, "rh": data.rhId,
            "ce": data.ciudadExpedicionId, "cn": data.ciudadNacimientoId,
            "cd": data.ciudadDomicilioId, "id": id
        })
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return {"id": id, "mensaje": "candidato actualizado"}

@app.patch("/candidatos/{id}/estado")
def cambiar_estado(id: int, activo: bool):
    with engine.begin() as con:
        res = con.execute(text("UPDATE dbo.Candidatos SET Activo=:a WHERE Id=:id"),
                          {"a": 1 if activo else 0, "id": id})
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return {"id": id, "activo": activo}


@app.delete("/candidatos/{id}")
def eliminar_candidato(id: int):
    with engine.begin() as con:
        res = con.execute(text("DELETE FROM dbo.Candidatos WHERE Id=:id"), {"id": id})
        if res.rowcount == 0:
            raise HTTPException(status_code=404, detail="Candidato no encontrado")
    return {"id": id, "mensaje": "candidato eliminado"}