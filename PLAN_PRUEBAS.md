# Plan de pruebas – Sistema Comercial

## 1. Objetivo
Verificar la lógica de clientes, productos y ventas, y la integración entre las rutas Flask, los modelos y MariaDB/MySQL mediante Pytest y `app.test_client()`.

## 2. Alcance
Incluye consultas y operaciones CRUD de clientes y productos; validaciones de crédito, precio y stock; registro de cabeceras y detalles de venta; control de sesión y persistencia.

No incluye pruebas de carga, seguridad avanzada, interfaz visual en navegador ni servicios externos.

## 3. Entorno y datos
- Python y dependencias de `requirements.txt`.
- Flask con `app.test_client()`.
- Pytest.
- MariaDB/MySQL con el esquema de `tienda.sql`, instalado en una base exclusiva de pruebas (por ejemplo, `tienda_test`).
- Las pruebas requieren `COMERCIAL_TESTING=1` y `COMERCIAL_TEST_DB_NAME` con un nombre que contenga `test`. Nunca deben apuntar a la base de datos productiva.
- Las credenciales se suministran mediante `COMERCIAL_DB_HOST`, `COMERCIAL_DB_PORT`, `COMERCIAL_DB_USER` y `COMERCIAL_DB_PASSWORD`.

## 4. Criterios de entrada
1. Base de datos exclusiva de pruebas creada e inicializada con el esquema de `tienda.sql`.
2. Dependencias instaladas.
3. Variables de entorno de pruebas configuradas.
4. Servidor MySQL/MariaDB disponible.

## 5. Criterios de salida
- Los 19 casos unitarios (20 ejecuciones, UT-17 parametrizado) y los 8 casos de integración se ejecutan sin fallos.
- No quedan registros de prueba después de cada caso.
- Los datos originales de la base de pruebas permanecen sin modificaciones, salvo los registros temporales creados por el caso.
- No se ejecutan pruebas contra la base de datos productiva.

## 6. Plan de pruebas unitarias

| ID | Módulo | Escenario / datos | Resultado esperado |
|---|---|---|---|
| UT-01 | Clientes | Consultar cliente existente | Retorna el identificador y nombre correctos |
| UT-02 | Clientes | Listar clientes activos e inactivos | Solo retorna clientes activos |
| UT-03 | Clientes | Agregar cliente nuevo | Persiste el cliente con activo=1 |
| UT-04 | Clientes | Modificar nombre, cupo y saldo | Los campos quedan actualizados |
| UT-05 | Clientes | Eliminar cliente | Realiza eliminación lógica (activo=0) |
| UT-06 | Productos | Consultar producto existente | Retorna precio y stock correctos |
| UT-07 | Productos | Listar productos activos e inactivos | Solo retorna productos activos |
| UT-08 | Productos | Agregar producto sin fotografía | Persiste el producto con foto vacía y activo=1 |
| UT-09 | Productos | Modificar producto sin cambiar fotografía | Actualiza nombre, precio y stock |
| UT-10 | Productos | Eliminar producto | Realiza eliminación lógica (activo=0) |
| UT-11 | Ventas | Consultar precio y stock de producto activo | Retorna precio, stock y nombre de BD |
| UT-12 | Ventas | Consultar producto inexistente o inactivo | Lanza ValueError |
| UT-13 | Ventas | Validar crédito exactamente igual al cupo disponible | La validación permite la operación |
| UT-14 | Ventas | Solicitar crédito superior al disponible | Lanza ValueError por cupo insuficiente |
| UT-15 | Ventas | Registrar cabecera para cliente inexistente | Lanza ValueError y no crea venta |
| UT-16 | Ventas | Agregar al detalle 11 unidades con stock 10 | Lanza ValueError por stock insuficiente; stock intacto |
| UT-17 | Ventas | Agregar cantidad 0 o -3 (parametrizado) | Lanza ValueError: la cantidad debe ser mayor a cero |
| UT-18 | Ventas | Agregar ítem de 50000 con cupo disponible de 45000 | Lanza ValueError por cupo insuficiente; saldo y stock intactos |
| UT-19 | Ventas | Registrar cabecera a crédito con saldo igual al cupo | Lanza ValueError: sin cupo de crédito disponible |

## 7. Plan de pruebas de integración

| ID | Componentes | Escenario / entrada | Resultado esperado |
|---|---|---|---|
| IT-01 | Flask + sesión | GET /clientes sin sesión | Redirección a la página inicial |
| IT-02 | Flask + clientes + BD | GET /clientes con sesión | HTTP 200 y listado renderizado |
| IT-03 | Ruta + modelo Clientes + BD | POST /guardacliente con identificador nuevo | HTTP 302 y cliente persistido |
| IT-04 | Ruta + modelo Ventas + BD | POST /guardaventa con cliente activo y crédito | HTTP 302 y cabecera persistida |
| IT-05 | Ruta + Ventas + Productos + Clientes + BD | Crear cabecera y agregar dos unidades | Detalle persistido, total actualizado, stock reducido y saldo incrementado |
| IT-06 | Ruta + modelo Clientes + BD | POST /guardacliente con identificador existente | HTTP 200 con "Id ya existe" y sin cambios en el cliente |
| IT-07 | Ruta + Ventas + Productos + BD | POST /detalleventa/<n>/agregar con 11 unidades y stock 10 | Redirección con error de stock; total, stock y saldo intactos |
| IT-08 | Ruta + Ventas + Productos + Clientes + BD | Agregar 2, modificar a 3 y eliminar el ítem | Tras modificar: total 30000, stock 7, saldo 35000; tras eliminar: total 0, stock 10, saldo 5000 |

## 8. Aislamiento y limpieza
Cada caso registra sus identificadores temporales únicos. El fixture de limpieza elimina primero los detalles, después las ventas, los productos y finalmente los clientes, respetando las claves foráneas. La limpieza se ejecuta en un bloque `finally`, incluso si una aserción falla. Las pruebas usan exclusivamente la base configurada como base de pruebas.

## 9. Ejecución
Inicializar previamente el esquema de `tienda.sql` en una base llamada, por ejemplo, `tienda_test`. Luego configurar las variables de entorno y ejecutar:

```bash
export COMERCIAL_TESTING=1
export COMERCIAL_TEST_DB_NAME=tienda_test
export COMERCIAL_DB_HOST=localhost
export COMERCIAL_DB_PORT=3306
export COMERCIAL_DB_USER=root
export COMERCIAL_DB_PASSWORD='tu_clave'
pytest -v
```

No usar credenciales productivas. La suite falla de forma preventiva si no se activa explícitamente el modo de pruebas o si el nombre de la base no contiene `test`.
