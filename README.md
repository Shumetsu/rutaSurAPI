# RutaSur Fleet & Service API

API RESTful hecha con **Django + Django REST Framework**, vistas basadas en **clases (`APIView`)**, autenticación **JWT** (SimpleJWT) y base de datos **MySQL**.

## Instalación

```bash
python -m venv venv
venv\Scripts\activate          # Windows  (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env         # Linux/Mac: cp .env.example .env  -> editar credenciales
```

Crear la base de datos en MySQL:

```sql
CREATE DATABASE rutasur_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Migrar y cargar datos de prueba:

```bash
python manage.py migrate
python manage.py cargar_datos
python manage.py runserver
```

`cargar_datos` crea los roles, tres usuarios de prueba y los datos mínimos (3 clientes, 3 categorías con 1 inactiva, 4 vehículos y 6 órdenes en distintos estados).

| Usuario | Contraseña | Rol |
|---|---|---|
| admin_rutasur | Admin12345! | Administrador |
| tecnico1 | Tecnico12345! | Tecnico |
| cliente1 | Cliente12345! | Cliente |

> Para pruebas rápidas sin MySQL: poner `DB_ENGINE=sqlite` en `.env`.

## Respaldo SQL

```bash
mysqldump -u root -p --databases rutasur_db > rutasur_db.sql
```

## Autenticación

`POST /api/token/` con `{"username": "...", "password": "..."}` devuelve `access` y `refresh`.
Enviar en cada petición: `Authorization: Bearer <access>`. Renovar con `POST /api/token/refresh/`.

## Roles y permisos

| Recurso | Administrador | Técnico | Cliente |
|---|---|---|---|
| clientes, categorías, vehículos | CRUD | solo GET | solo GET |
| órdenes | CRUD | GET, POST, PUT, PATCH | solo GET |

Sin token: 401. Rol sin permiso: 403.

## Endpoints

| Ruta | Métodos |
|---|---|
| `/api/clientes/` y `/api/clientes/<id>/` | GET, POST / GET, PUT, PATCH, DELETE |
| `/api/categorias/` (filtro `?activa=true`) y `/api/categorias/<id>/` | idem |
| `/api/vehiculos/` y `/api/vehiculos/<id>/` | idem |
| `/api/ordenes/` y `/api/ordenes/<id>/` | idem |

### Ejemplos de payload

Cliente:
```json
{"rut": "20111222-3", "nombre": "Cliente Prueba", "correo": "prueba@correo.cl", "telefono": "+56911112222"}
```
Vehículo:
```json
{"patente": "zxcv12", "marca": "Kia", "modelo": "Sportage", "anio": 2021, "propietario": 2}
```
Respuesta (la patente se normaliza y se agrega `propietario_nombre`):
```json
{"id": 5, "patente": "ZXCV12", "marca": "Kia", "modelo": "Sportage", "anio": 2021, "propietario": 2, "propietario_nombre": "Agrícola Los Andes SpA"}
```
Orden de trabajo:
```json
{"folio": "OT-0100", "vehiculo": 1, "categoria": 1, "diagnostico": "Revisión inicial del vehículo", "costo_total": 50000, "estado": "INGRESADA"}
```
Error de validación (400):
```json
{"categoria": ["No se puede asociar una orden a una categoría inactiva."]}
```

## Reglas de negocio implementadas

- RUT sin espacios, con guion verificador; se normaliza (sin puntos, K mayúscula).
- Año del vehículo entre 1960 y 2027; patente en mayúsculas y de al menos 6 caracteres alfanuméricos.
- `costo_total` > 0; no se permite una categoría con `activa=False`.
- Orden `FINALIZADA` exige diagnóstico de al menos 15 caracteres (también en PATCH).
- Vehículo y categoría usan `PROTECT` en órdenes: no se pueden borrar si tienen órdenes (400 con mensaje).

## Pruebas

Importar `RutaSur_API.postman_collection.json` en Postman o Thunder Client y ejecutar en orden (la carpeta 0 guarda los tokens).
