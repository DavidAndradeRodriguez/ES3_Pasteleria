# Pastelería Artesanal

Aplicación Django con catálogo, cuentas de usuario, encargos, panel de administración y API REST con JWT.

**URL pública:** https://TUUSUARIO.pythonanywhere.com

**Integrantes:** David y Matias

## Ejecutar en local

Requiere Python 3.12 o superior.

```bash
git clone https://github.com/DavidAndradeRodriguez/ES3_Pasteleria.git
cd ES3_Pasteleria
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS o Linux
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Sitio: http://127.0.0.1:8000/ · Panel: http://127.0.0.1:8000/admin/

Pruebas automáticas: `python manage.py test shop`

## Usuarios de prueba

| Usuario | Contraseña | Grupo | Staff | Superusuario |
|---|---|---|---|---|
| Admin | Inacap.2026 | Ninguno | Sí | Sí |
| Cocina | Inacap.2026 | Cocina | Sí | No |
| Cliente1 | Inacap.2026 | Ninguno | No | No |
| Cliente2 | Inacap.2026 | Ninguno | No | No |

## API

El token de acceso dura 30 minutos y el de renovación 1 día. Las rutas privadas usan la cabecera `Authorization: Bearer <access>`.

| Método | Ruta | Token | Qué hace |
| GET | `/api/lineas/` | No | Lista las líneas |
| GET | `/api/productos/` | No (opcional para staff) | Lista productos; filtros `linea` y `buscar` |
| GET | `/api/productos/<id>/` | No (opcional para staff) | Detalle de un producto |
| PATCH | `/api/productos/<id>/` | Sí, staff | Modifica precio, stock o disponibilidad |
| POST | `/api/token/` | No (usuario y contraseña) | Entrega `access` y `refresh` |
| POST | `/api/token/refresh/` | No (token de renovación) | Entrega un nuevo `access` |
| GET | `/api/encargos/` | Sí | Lista los encargos propios |
| GET | `/api/encargos/<id>/` | Sí | Detalle de un encargo propio |
| POST | `/api/encargos/` | Sí | Crea un encargo y descuenta stock |

El público solo ve productos disponibles; el staff con token ve todos. La API no permite eliminar registros ni modificar encargos.

## Ejemplos

Los ejemplos usan sintaxis de macOS, Linux o Git Bash. En Windows se recomienda Git Bash o Thunder Client.

```bash
BASE=https://MatiasCortes.pythonanywhere.com

# Líneas
curl $BASE/api/lineas/

# Productos con filtro y búsqueda
curl "$BASE/api/productos/?linea=1&buscar=choco"

# Detalle de un producto
curl $BASE/api/productos/1/

# Obtener tokens
curl -X POST $BASE/api/token/ -H "Content-Type: application/json" \
  -d '{"username": "Cliente1", "password": "Inacap.2026"}'

# Renovar el token de acceso
curl -X POST $BASE/api/token/refresh/ -H "Content-Type: application/json" \
  -d '{"refresh": "<refresh>"}'

# Listar mis encargos
curl $BASE/api/encargos/ -H "Authorization: Bearer <access>"

# Detalle de un encargo propio (usar un id de la lista anterior)
curl $BASE/api/encargos/<id>/ -H "Authorization: Bearer <access>"

# Crear un encargo (cantidad de 1 a 3; la fecha no puede ser pasada)
curl -X POST $BASE/api/encargos/ -H "Authorization: Bearer <access>" \
  -H "Content-Type: application/json" \
  -d '{"producto": 1, "cantidad": 1, "fecha_retiro": "2026-12-20"}'

# Modificar stock (token de cocina o admin)
curl -X PATCH $BASE/api/productos/1/ -H "Authorization: Bearer <access_staff>" \
  -H "Content-Type: application/json" \
  -d '{"stock": 10}'
```
