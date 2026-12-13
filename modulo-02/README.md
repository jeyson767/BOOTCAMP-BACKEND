# API de biblioteca - Módulo 02

API REST de Flask para administrar libros. Usa PostgreSQL en Neon, SQLAlchemy,
Flask-Migrate/Alembic para migraciones, Pydantic para validar datos y Cloudinary
para almacenar portadas.

## Requisitos

- Python 3.10 o superior
- Una base PostgreSQL nueva en Neon
- Una cuenta de Cloudinary

El esquema contiene tres tablas relacionadas: `authors`, `categories` y `books`.
El CRUD completo está implementado para libros. Autores y categorías tienen
endpoints de creación y listado para poder asociarlos a los libros.

## Configuración en Windows

Desde esta carpeta:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` con la URL de conexión de la **nueva base de Neon** y las
credenciales de Cloudinary. No subas `.env` a GitHub.

```env
DATABASE_URL=postgresql://USUARIO:CLAVE@HOST/BASE_NUEVA?sslmode=require
DEBUG=true
SECRET_KEY=un-secreto-local
CLOUDINARY_CLOUD_NAME=tu_cloud_name
CLOUDINARY_API_KEY=tu_api_key
CLOUDINARY_API_SECRET=tu_api_secret
```

En Neon crea una base vacía para este proyecto y utiliza su connection string.
La migración inicial crea las tres tablas; no borres ni reutilices la base de
otro proyecto.

## Migraciones

Aplicar el esquema inicial:

```powershell
flask --app app db upgrade
```

Cuando cambien los modelos, generar y aplicar una migración:

```powershell
flask --app app db migrate -m "descripcion del cambio"
flask --app app db upgrade
```

## Ejecutar y probar

```powershell
python app.py
```

La API queda disponible en `http://127.0.0.1:5000`.

Ejecutar pruebas locales:

```powershell
python -m unittest discover -s tests
```

## Endpoints

| Método | Ruta | Función |
|---|---|---|
| GET | `/api/authors` | Listar autores |
| POST | `/api/authors` | Crear autor (`name`, `bio` opcional) |
| GET | `/api/categories` | Listar categorías |
| POST | `/api/categories` | Crear categoría (`name`) |
| GET | `/api/books` | Listar libros |
| POST | `/api/books` | Crear libro y subir portada |
| GET | `/api/books/<id>` | Consultar libro |
| PUT | `/api/books/<id>` | Actualizar libro; acepta una portada nueva opcional |
| DELETE | `/api/books/<id>` | Eliminar libro y su portada |

Para crear un libro, envía `multipart/form-data` con `title`, `description`,
`published_year` (opcional), `author_id`, `category_id` e `image` (archivo).
La respuesta incluye la URL segura de la portada alojada en Cloudinary.

## Uso de herramientas

GitHub Copilot se utilizó como apoyo para estructurar, implementar y probar
este proyecto. Revisa el código y asegúrate de comprender su funcionamiento.
