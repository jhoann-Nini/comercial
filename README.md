# Sistema Comercial

Aplicación web Flask para administrar clientes, productos, inventario y ventas al contado o a crédito.

## Requisitos
- Python 3.12 o superior.
- MySQL 8 o MariaDB compatible con `tienda.sql`.

## Instalación
```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
Crea la base de datos de la aplicación y carga `tienda.sql`. Configura `COMERCIAL_DB_HOST`, `COMERCIAL_DB_PORT`, `COMERCIAL_DB_USER`, `COMERCIAL_DB_PASSWORD`, `COMERCIAL_DB_NAME` y una clave privada estable en `COMERCIAL_SECRET_KEY`. Ejecuta con `python app.py` (puerto 5080).

## Pruebas
Usa una base exclusiva, por ejemplo `tienda_test`; nunca uses datos productivos:
```bash
export COMERCIAL_TESTING=1
export COMERCIAL_TEST_DB_NAME=tienda_test
export COMERCIAL_DB_HOST=localhost
export COMERCIAL_DB_PORT=3306
export COMERCIAL_DB_USER=root
export COMERCIAL_DB_PASSWORD='tu_clave'
python -m pytest -v
```
Los fixtures crean identificadores únicos y limpian los registros temporales al finalizar cada prueba.

## Estructura
- `app.py`: vistas generales y punto de entrada.
- `conexion.py`: configuración, conexión MySQL y protección de sesión.
- `models/`: persistencia y reglas de negocio.
- `routes/`: endpoints Flask.
- `templates/`: vistas HTML.
- `static/`: CSS y JavaScript.
- `tests/`: fixtures, pruebas unitarias y de integración.
- `PLAN_PRUEBAS.md`: matrices, trazabilidad y ejecución.
- `DOCUMENTACION_TECNICA.md`: módulos, rutas, reglas y limitaciones.

## Consideraciones
Las rutas de gestión requieren sesión; las consultas con datos externos deben usar parámetros SQL; los precios de venta se obtienen desde la base de datos. No publiques claves ni contraseñas. El cálculo de número de venta mediante `MAX(num_venta) + 1` requiere una estrategia atómica antes de soportar creación concurrente.
