# Apple Records - Backend

API REST para la gestión de un catálogo musical de Apple Records.

Proyecto final individual del curso de Programación y Desarrollo Web.

## Tecnologías

- Python
- FastAPI
- PostgreSQL
- Supabase
- Psycopg
- Pydantic
- Postman
- Render
- Git y GitHub

## Funcionalidades

- Gestión de álbumes y sus ediciones.
- Operaciones CRUD de álbumes y ediciones.
- Consulta de álbumes por formato: Vinilo, CD y Casete.
- Validación de precios y stock.
- Control de ediciones duplicadas.
- Gestión de errores HTTP.

## Instalación

Clonar el repositorio:

```bash
git clone https://github.com/carlosfercho677-alt/apple-records-backend.git
cd apple-records-backend
```

Crear y activar el entorno virtual en Windows con Git Bash:

```bash
python -m venv .venv
source .venv/Scripts/activate
```

Instalar las dependencias:

```bash
pip install -r requirements.txt
```

## Variables de entorno

Crear un archivo `.env` a partir de `.env.example`.

```env
DATABASE_URL=tu_url_de_conexion_a_supabase
CORS_ORIGINS=http://localhost:5173
```

Las credenciales de la base de datos no deben subirse a GitHub.

## Ejecutar la API

```bash
uvicorn main:app --reload
```

Servidor local: http://localhost:8000

Documentación Swagger: http://localhost:8000/docs

## Base de datos

La base de datos está alojada en Supabase y contiene tres tablas:

- albums
- formatos
- ediciones

La tabla ediciones representa la relación muchos a muchos entre álbumes y formatos e incluye el precio y el stock.

Se utilizan claves primarias, claves foráneas, restricciones UNIQUE, CHECK, eliminación en cascada y RLS.

El archivo `database.sql` contiene la estructura y los datos iniciales: 10 álbumes, 3 formatos y 15 ediciones.

Para instalar la base de datos desde cero, ejecutar el archivo SQL en una base de datos vacía de Supabase.

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | / | Comprobar conexión |
| GET | /albums | Listar álbumes |
| GET | /albums/{id} | Consultar álbum |
| POST | /albums | Crear álbum |
| PUT | /albums/{id} | Editar álbum |
| DELETE | /albums/{id} | Eliminar álbum |
| GET | /formatos | Listar formatos |
| GET | /albums/{id}/ediciones | Consultar ediciones de un álbum |
| GET | /formatos/{id}/ediciones | Consultar ediciones por formato |
| POST | /ediciones | Crear edición |
| PUT | /ediciones/{id} | Editar edición |
| DELETE | /ediciones/{id} | Eliminar edición |

## Códigos HTTP

| Código | Descripción |
|--------|-------------|
| 200 | Operación correcta |
| 404 | Recurso no encontrado |
| 409 | Edición duplicada |
| 422 | Datos no válidos |

## Pruebas con Postman

Importar el archivo `apple-records.postman_collection.json`.

La colección incluye 14 peticiones y comprobaciones de los códigos HTTP.

Ejecutar las peticiones en orden para crear, consultar,
modificar y eliminar los recursos de prueba.

## Metodología GitFlow

- main: versión estable.
- develop: rama de desarrollo.
- feature: nuevas funcionalidades.
- fix: corrección de errores.
- docs: documentación.

Los cambios se integran mediante Pull Requests.

## Enlaces del proyecto

- [Backend en Render](https://apple-records-backend.onrender.com)
- [Documentación de la API](https://apple-records-backend.onrender.com/docs)
- [Frontend en Vercel](https://apple-records-frontend.vercel.app/)
- [Repositorio frontend](https://github.com/carlosfercho677-alt/apple-records-frontend)
- [Diagrama DrawSQL](https://drawsql.app/teams/carlos-kc/diagrams/apple-records)
- [Diseño en Figma](https://www.figma.com/design/VjVm48ARvHAitnkxSfmZs7/)

- [Tablero Kanban (GitHub Projects)](https://github.com/users/carlosfercho677-alt/projects/5/views/1)

## Autor
Carlos - Proyecto final individual de Desarrollo Web.

