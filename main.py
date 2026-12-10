import os
import psycopg
from fastapi import FastAPI
from dotenv import load_dotenv
from pydantic import BaseModel

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI(title="Apple Records API")
class Album(BaseModel):
    titulo: str
    artista: str
    anio: int
    genero: str
    portada_url: str | None = None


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