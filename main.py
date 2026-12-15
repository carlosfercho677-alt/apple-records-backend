import os
import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from decimal import Decimal
from psycopg.errors import ForeignKeyViolation, UniqueViolation

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="Apple Records API")

origenes = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[origen.strip() for origen in origenes if origen.strip()],
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Content-Type"],
)


class Album(BaseModel):
    titulo: str
    artista: str
    anio: int
    genero: str
    portada_url: str | None = None

class Edicion(BaseModel):
    album_id: int
    formato_id: int
    precio: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0)

class EdicionActualizar(BaseModel):
    precio: Decimal = Field(ge=0, max_digits=10, decimal_places=2)
    stock: int = Field(ge=0)


@app.get("/")
def inicio():
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM albums")
            total = cursor.fetchone()[0]

    return {
        "mensaje": "Conexión correcta con Supabase",
        "total_albums": total
    }
@app.get("/albums")
def obtener_albums():
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT id, titulo, artista, anio, genero, portada_url
                FROM albums
                ORDER BY id
            """)
            albums = cursor.fetchall()

    return [
        {
            "id": album[0],
            "titulo": album[1],
            "artista": album[2],
            "anio": album[3],
            "genero": album[4],
            "portada_url": album[5]
        }
        for album in albums
    ]

@app.post("/albums")
def crear_album(album: Album):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                INSERT INTO albums
                (titulo, artista, anio, genero, portada_url)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id
            """, (
                album.titulo,
                album.artista,
                album.anio,
                album.genero,
                album.portada_url
            ))

            nuevo_id = cursor.fetchone()[0]

    return {
        "id": nuevo_id,
        **album.model_dump()
    }

@app.put("/albums/{id}")
def actualizar_album(id: int, album: Album):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                UPDATE albums
                SET titulo = %s,
                    artista = %s,
                    anio = %s,
                    genero = %s,
                    portada_url = %s
                WHERE id = %s
                RETURNING id
            """, (
                album.titulo,
                album.artista,
                album.anio,
                album.genero,
                album.portada_url,
                id
            ))

            resultado = cursor.fetchone()

            if resultado is None:
                raise HTTPException(
                    status_code=404,
                    detail="Álbum no encontrado"
                )

    return {
        "id": id,
        **album.model_dump()
    }

@app.delete("/albums/{id}")
def eliminar_album(id: int):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                DELETE FROM albums
                WHERE id = %s
                RETURNING id
            """, (id,))

            resultado = cursor.fetchone()

            if resultado is None:
                raise HTTPException(
                    status_code=404,
                    detail="Álbum no encontrado"
                )

    return {"mensaje": "Álbum eliminado correctamente"}

@app.get("/formatos")
def obtener_formatos():
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT id, nombre, descripcion
                FROM formatos
                ORDER BY id
            """)

            formatos = cursor.fetchall()

    return [
        {
            "id": formato[0],
            "nombre": formato[1],
            "descripcion": formato[2]
        }
        for formato in formatos
    ]

@app.get("/albums/{id}/ediciones")
def obtener_ediciones_album(id: int):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:

            cursor.execute(
                "SELECT id FROM albums WHERE id = %s",
                (id,)
            )

            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Álbum no encontrado"
                )

            cursor.execute("""
                SELECT e.id, f.nombre, e.precio, e.stock
                FROM ediciones e
                JOIN formatos f ON e.formato_id = f.id
                WHERE e.album_id = %s
            """, (id,))

            ediciones = cursor.fetchall()

            return [
                {
                    "id": fila[0],
                    "formato": fila[1],
                    "precio": fila[2],
                    "stock": fila[3]
                }
                for fila in ediciones
            ]
@app.get("/formatos/{id}/ediciones")
def obtener_ediciones_formato(id: int):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:

            cursor.execute(
                "SELECT id FROM formatos WHERE id = %s",
                (id,)
            )

            if cursor.fetchone() is None:
                raise HTTPException(
                    status_code=404,
                    detail="Formato no encontrado"
                )

            cursor.execute("""
                SELECT e.id, a.id, a.titulo, a.artista,
                       a.anio, a.genero, a.portada_url,
                       e.precio, e.stock
                FROM ediciones e
                JOIN albums a ON e.album_id = a.id
                WHERE e.formato_id = %s
            """, (id,))

            ediciones = cursor.fetchall()

            return [
                {
                    "id": fila[0],
                    "album_id": fila[1],
                    "titulo": fila[2],
                    "artista": fila[3],
                    "anio": fila[4],
                    "genero": fila[5],
                    "portada_url": fila[6],
                    "precio": fila[7],
                    "stock": fila[8]
                }
                for fila in ediciones
            ]
@app.post("/ediciones")
def crear_edicion(edicion: Edicion):
    try:
        with psycopg.connect(DATABASE_URL) as conexion:
            with conexion.cursor() as cursor:

                cursor.execute("""
                    INSERT INTO ediciones
                    (album_id, formato_id, precio, stock)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """, (
                    edicion.album_id,
                    edicion.formato_id,
                    edicion.precio,
                    edicion.stock
                ))

                nuevo_id = cursor.fetchone()[0]

                return {
                    "id": nuevo_id,
                    "mensaje": "Edición creada correctamente"
                }

    except ForeignKeyViolation:
        raise HTTPException(
            status_code=404,
            detail="El álbum o el formato no existe"
        )

    except UniqueViolation:
        raise HTTPException(
            status_code=409,
            detail="Este álbum ya tiene ese formato"
        )
@app.put("/ediciones/{id}")
def actualizar_edicion(id: int, edicion: EdicionActualizar):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:

            cursor.execute("""
                UPDATE ediciones
                SET precio = %s, stock = %s
                WHERE id = %s
                RETURNING id
            """, (edicion.precio, edicion.stock, id))

            resultado = cursor.fetchone()

            if resultado is None:
                raise HTTPException(
                    status_code=404,
                    detail="Edición no encontrada"
                )

            return {
                "id": resultado[0],
                "mensaje": "Edición actualizada correctamente"
            }

@app.delete("/ediciones/{id}")
def eliminar_edicion(id: int):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:

            cursor.execute("""
                DELETE FROM ediciones
                WHERE id = %s
                RETURNING id
            """, (id,))

            resultado = cursor.fetchone()

            if resultado is None:
                raise HTTPException(
                    status_code=404,
                    detail="Edición no encontrada"
                )

            return {
                "id": resultado[0],
                "mensaje": "Edición eliminada correctamente"
            }
@app.get("/albums/{id}")
def consultar_album(id: int):
    with psycopg.connect(DATABASE_URL) as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("""
                SELECT id, titulo, artista, anio, genero, portada_url
                FROM albums
                WHERE id = %s
            """, (id,))
            album = cursor.fetchone()

    if album is None:
        raise HTTPException(status_code=404, detail="Álbum no encontrado")

    return {
        "id": album[0],
        "titulo": album[1],
        "artista": album[2],
        "anio": album[3],
        "genero": album[4],
        "portada_url": album[5],
    }

    