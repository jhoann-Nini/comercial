# Plan de pruebas – Sistema Comercial

**Versión del plan:** actualización de matrices para el entregable académico  
**Repositorio:** `jhoann-Nini/comercial`  
**Rama de documentación:** `docs/matrices-pruebas-entregable`  
**Versión de código tomada como base:** `main`, commit `01a74cbee1bf8fce4d1d56bc65721f0f16034c82`  
**Última ejecución CI verificada:** GitHub Actions, ejecución `49149956391` (52 pruebas aprobadas) para el commit `c94524bc818853e15e7c64c57134fefd17526483`.

> **Alcance de esta versión:** este documento completa la trazabilidad y los campos de las matrices solicitados en el entregable. Los resultados obtenidos se consignan con base en las aserciones de la suite y en la ejecución de CI indicada. Los tres defectos exploratorios iniciales se corrigieron en esta rama y se cubrieron con pruebas de regresión. La ejecución CI aprobó las 52 ejecuciones de prueba; esto valida los escenarios incluidos, no todos los riesgos posibles.

## 1. Objetivo

Verificar la lógica de clientes, productos y ventas, así como la integración entre las rutas Flask, los modelos y MariaDB/MySQL mediante Pytest y `app.test_client()`. Las pruebas comprueban operaciones CRUD, reglas de crédito, precio oficial, stock, ciclo de vida de una venta, control de sesión y persistencia.

## 2. Alcance

Incluye:

- Consultar, crear, modificar y eliminar lógicamente clientes y productos.
- Validar clientes y productos activos.
- Validar cupo de crédito y operaciones a crédito.
- Consultar precio y stock desde la base de datos.
- Crear cabeceras y administrar detalles de venta.
- Verificar los cambios en total de venta, stock y saldo del cliente.
- Comprobar las rutas Flask cubiertas por los casos IT-01 a IT-11.
- Verificar el aislamiento y la limpieza de los datos temporales.

No incluye pruebas de carga, pruebas de penetración, auditoría exhaustiva de seguridad, pruebas visuales en navegador ni servicios externos. Los defectos exploratorios encontrados se registran por separado y requieren pruebas de regresión cuando sean corregidos.

## 3. Requisitos y funcionalidades para trazabilidad

La imagen del enunciado establece las funcionalidades de crédito, stock/precio oficial y ciclo de vida de la venta, además de los entregables y los campos de las matrices. Para hacer trazable cada caso, este plan asigna identificadores internos a esas funcionalidades; **no se presentan como códigos oficiales proporcionados por el docente**.

| Referencia interna | Requisito / funcionalidad que se valida |
|---|---|
| RES-01 | Solo se listan clientes con `activo = 1`. |
| RES-02 | Eliminar un cliente aplica borrado lógico (`activo = 0`). |
| RES-03 | No se permiten dos clientes con el mismo `id_cliente`. |
| RES-04 | Cupo disponible = cupo de crédito − saldo; ninguna operación a crédito puede superarlo. |
| RES-05 | El precio unitario se toma de la tabla `productos`, no del formulario. |
| RES-06 | Ninguna cantidad puede superar el stock disponible. |
| RES-07 | La cabecera de venta se crea con total y valor pagado iguales a cero. |
| RES-08 | Agregar, modificar o eliminar un ítem actualiza stock, total y saldo en cadena. |
| RES-09 | Productos: consulta, CRUD y borrado lógico; los listados muestran solo activos. |
| RES-10 | Las rutas protegidas exigen sesión iniciada. |
| RES-11 | Las cantidades de los detalles deben ser mayores a cero. |
| RES-12 | Los identificadores y datos externos se tratan como parámetros SQL, no como fragmentos de consulta. |
| RES-13 | Operaciones de mantenimiento de clientes: alta, consulta por ID y modificación. |

## 4. Entorno y datos de prueba

- Aplicación: Flask.
- Cliente de pruebas HTTP: `app.test_client()`.
- Automatización: Pytest.
- Persistencia: MariaDB/MySQL con el esquema definido en `tienda.sql`.
- Base de datos exclusiva de pruebas, por ejemplo `tienda_test`.
- Variables obligatorias: `COMERCIAL_TESTING=1` y `COMERCIAL_TEST_DB_NAME` con la palabra `test`.
- Conexión: `COMERCIAL_DB_HOST`, `COMERCIAL_DB_PORT`, `COMERCIAL_DB_USER` y `COMERCIAL_DB_PASSWORD`.
- Los fixtures `datos_base` y `registro_pruebas` crean y registran datos temporales con identificadores aleatorios.

### 4.1 Datos base utilizados por los casos

El fixture `datos_base` crea un cliente y un producto temporales con estos valores:

| Dato | Valor |
|---|---:|
| Nombre del cliente | Cliente de prueba |
| Cupo de crédito | 50.000 |
| Saldo inicial | 5.000 |
| Cupo disponible inicial | 45.000 |
| Nombre del producto | Producto de prueba |
| Precio unitario consultado desde BD | 10.000 |
| Stock inicial | 10 unidades |

Los identificadores reales se generan con UUID en cada ejecución; por tanto, los valores de identificación no son constantes.

## 5. Criterios de entrada

1. Código correspondiente a la versión indicada en este documento.
2. Python y dependencias instaladas según `requirements.txt`.
3. Base de datos de pruebas creada e inicializada con `tienda.sql`.
4. Variables de entorno de pruebas configuradas.
5. Servicio MariaDB/MySQL disponible.
6. Suite ejecutada desde la raíz del repositorio.

## 6. Criterios de salida

- Los 20 casos unitarios y los 11 casos de integración deben finalizar sin fallos. UT-17 y UT-20 están parametrizados y generan 23 ejecuciones unitarias; IT-09, IT-10 e IT-11 generan 29 ejecuciones de integración.
- No deben quedar registros temporales creados por cada caso.
- Los datos preexistentes de la base de pruebas deben conservarse.
- La suite no debe conectarse a una base productiva.
- Los resultados deben registrarse junto con la versión de código y el entorno utilizados.
- Los defectos exploratorios abiertos deben permanecer identificados aunque las pruebas automatizadas pasen.

## 7. Matriz de pruebas unitarias

**Convención de resultado:** “Aprobado en CI” significa que el caso correspondiente aparece como aprobado en la ejecución `49146277777`. El resultado obtenido resume la condición que comprueban sus aserciones; no representa una prueba manual adicional.

| ID | Requisito / funcionalidad | Componente o módulo | Descripción de la prueba | Datos de entrada | Resultado esperado | Resultado obtenido | Estado | Prerrequisitos |
|---|---|---|---|---|---|---|---|---|
| UT-01 | RES-12 | `models/clientes.py` / Clientes | Consultar un cliente previamente creado y verificar su identificador y nombre. | ID temporal de `datos_base`. | La consulta devuelve una fila cuyo ID coincide y cuyo nombre es “Cliente de prueba”. | La aserción de ID y nombre fue satisfecha en CI. | APROBADO | BD de pruebas disponible; fixture `datos_base`. |
| UT-02 | RES-01 | `models/clientes.py` / Clientes | Marcar inactivo el cliente de prueba y comprobar que no aparece en el listado de clientes. | Cliente temporal; actualización `activo=0`. | El método `consultar()` no incluye el ID inactivo. | La aserción de exclusión del ID fue satisfecha en CI. | APROBADO | BD de pruebas; cliente temporal activo al inicio. |
| UT-03 | RES-13 | `models/clientes.py` / Clientes | Crear un cliente nuevo y consultar el registro persistido. | ID único; nombre “Cliente nuevo”; cupo 30.000; saldo 0. | El cliente queda almacenado con el nombre indicado y `activo=1`. | La aserción de nombre y estado activo fue satisfecha en CI. | APROBADO | BD de pruebas; fixture `registro_pruebas`. |
| UT-04 | RES-13 | `models/clientes.py` / Clientes | Modificar nombre, cupo y saldo de un cliente existente. | Nombre “Actualizado”; cupo 70.000; saldo 12.000. | La consulta posterior devuelve los tres valores actualizados. | La aserción de los tres campos fue satisfecha en CI. | APROBADO | Cliente temporal existente. |
| UT-05 | RES-02 | `models/clientes.py` / Clientes | Ejecutar la eliminación lógica de un cliente. | ID del cliente temporal. | El registro permanece consultable y su campo `activo` queda en 0. | La aserción del estado inactivo fue satisfecha en CI. | APROBADO | Cliente temporal existente. |
| UT-06 | RES-09 | `models/productos.py` / Productos | Consultar un producto existente y verificar precio y stock. | ID del producto de prueba. | La consulta devuelve precio 10.000 y stock 10. | Las aserciones de ID, precio y stock fueron satisfechas en CI. | APROBADO | BD de pruebas; fixture `datos_base`. |
| UT-07 | RES-09 | `models/productos.py` / Productos | Marcar inactivo el producto y comprobar que no aparece en el listado. | ID temporal; actualización `activo=0`. | El método `consultar()` excluye el producto inactivo. | La aserción de exclusión del ID fue satisfecha en CI. | APROBADO | Producto temporal activo al inicio. |
| UT-08 | RES-09 | `models/productos.py` / Productos | Crear un producto sin fotografía y consultar el registro. | ID único; nombre “Producto nuevo”; precio 2.500; stock 6; fotografía vacía. | El producto se persiste con fotografía vacía y `activo=1`. | Las aserciones de nombre, foto y estado fueron satisfechas en CI. | APROBADO | BD de pruebas; fixture `registro_pruebas`. |
| UT-09 | RES-09 | `models/productos.py` / Productos | Modificar nombre, precio y stock sin reemplazar la fotografía. | Nombre “Editado”; precio 15.000; stock 8; archivo vacío. | La consulta posterior devuelve nombre, precio y stock actualizados. | Las aserciones de los tres campos fueron satisfechas en CI. | APROBADO | Producto temporal existente. |
| UT-10 | RES-09 | `models/productos.py` / Productos | Ejecutar la eliminación lógica de un producto. | ID del producto temporal. | El registro queda con `activo=0`. | La aserción del estado inactivo fue satisfecha en CI. | APROBADO | Producto temporal existente. |
| UT-11 | RES-05 | `models/ventas.py` / Ventas | Obtener nombre, precio y stock directamente desde la información del producto en BD. | ID del producto de prueba. | El método devuelve la tupla (10.000, 10, “Producto de prueba”). | La comparación de la tupla fue satisfecha en CI. | APROBADO | Producto activo con datos base. |
| UT-12 | RES-09 | `models/ventas.py` / Ventas | Intentar obtener precio y stock de un producto inactivo o no disponible. | ID del producto de prueba después de eliminarlo lógicamente. | Se lanza `ValueError` con mensaje que indica que el producto no existe o está inactivo. | La excepción y el mensaje esperado fueron comprobados en CI. | APROBADO | Producto temporal existente; BD de pruebas. |
| UT-13 | RES-04 | `models/ventas.py` / Ventas | Validar una operación cuyo importe es exactamente igual al cupo disponible. | Cupo 50.000; saldo 5.000; importe 45.000. | La validación permite la operación y no lanza excepción. | La llamada finalizó sin excepción en CI. | APROBADO | Cliente temporal con cupo disponible de 45.000. |
| UT-14 | RES-04 | `models/ventas.py` / Ventas | Intentar una operación superior al cupo disponible por una unidad. | Cupo disponible 45.000; importe solicitado 45.001. | Se lanza `ValueError` por cupo insuficiente. | La excepción y el mensaje esperado fueron comprobados en CI. | APROBADO | Cliente temporal con cupo disponible de 45.000. |
| UT-15 | RES-07 | `models/ventas.py` / Ventas | Intentar registrar una cabecera de venta para un cliente inexistente. | ID “CLIENTE_NO_EXISTE”; fecha 2026-12-01; crédito 1. | Se lanza `ValueError` indicando que el cliente no existe o está inactivo; no se registra una cabecera válida. | La excepción y el mensaje esperado fueron comprobados en CI. | APROBADO | BD de pruebas; ID inexistente. |
| UT-16 | RES-06 | `models/ventas.py` / Ventas | Intentar agregar más unidades que las disponibles en inventario. | Stock 10; cantidad solicitada 11. | Se lanza `ValueError` por stock insuficiente y el stock permanece en 10. | La excepción fue comprobada y la consulta posterior confirmó stock 10 en CI. | APROBADO | Cliente, producto y cabecera temporal de venta. |
| UT-17 | RES-11 | `models/ventas.py` / Ventas | Intentar agregar cantidades no positivas. Caso parametrizado: se ejecuta con 0 y con -3. | Cantidades 0 y -3; producto de prueba. | Para ambos valores se lanza `ValueError` indicando que la cantidad debe ser mayor a cero. | Las dos ejecuciones parametrizadas fueron aprobadas en CI. | APROBADO (2 ejecuciones) | Cliente, producto y cabecera temporal de venta. |
| UT-18 | RES-04, RES-08 | `models/ventas.py` / Ventas | Agregar un ítem cuyo importe supera el cupo disponible y verificar que no cambien saldo ni stock. | 5 unidades × 10.000 = 50.000; cupo disponible 45.000; saldo inicial 5.000; stock 10. | Se lanza `ValueError`; saldo sigue en 5.000 y stock en 10. | La excepción fue comprobada y la consulta posterior confirmó saldo 5.000 y stock 10 en CI. | APROBADO | Cliente, producto y cabecera temporal de venta a crédito. |
| UT-19 | RES-04 | `models/ventas.py` / Ventas | Intentar crear una cabecera a crédito cuando el saldo ya iguala el cupo. | Cupo 50.000; saldo 50.000; crédito 1. | Se lanza `ValueError` indicando que no hay cupo de crédito disponible. | La excepción y el mensaje esperado fueron comprobados en CI. | APROBADO | Cliente temporal modificado para tener disponible 0. |

| UT-20 | RES-12 | `models/clientes.py`, `models/productos.py` y `models/usuarios.py` | Consultar cada modelo con una cadena que simula inyección SQL. | Identificador = "' OR '1'='1". | Cada consulta trata el texto como un valor literal y no devuelve todos los registros. | Los tres métodos devolvieron lista vacía en la ejecución CI. | APROBADO | BD de pruebas con registros; métodos de consulta disponibles. |

### 7.1 Resumen de pruebas unitarias

- Casos identificados: 20.
- Ejecuciones efectivas: 23 (UT-17 con dos valores y UT-20 con tres).
- Aprobados en CI: 23; fallidos: 0.

## 8. Matriz de pruebas de integración

Las pruebas de integración recorren rutas Flask, modelos y persistencia en MySQL/MariaDB. Los resultados obtenidos corresponden a las aserciones incluidas en `tests/test_integracion.py` y a la ejecución CI indicada en la portada.

| ID | Requisito / funcionalidad | Componentes integrados | Descripción del flujo de prueba | Datos de entrada | Resultado esperado | Resultado obtenido | Estado | Prerrequisitos |
|---|---|---|---|---|---|---|---|---|
| IT-01 | RES-10 | Cliente Flask + sesión + ruta `GET /clientes` | Solicitar el listado de clientes sin iniciar sesión. | Petición GET sin datos de sesión. | HTTP 302 y redirección a la ruta inicial (/). | La respuesta fue 302 y la cabecera Location terminó en “/”, según las aserciones de CI. | APROBADO | Aplicación Flask configurada; cliente sin sesión. |
| IT-02 | RES-01, RES-10 | Flask + sesión + ruta de clientes + plantilla + BD | Solicitar el listado con una sesión autenticada y comprobar que se muestra el cliente temporal. | Sesión autenticada; ID de cliente creado por `datos_base`. | HTTP 200 y el ID del cliente aparece en el contenido de la respuesta. | La respuesta fue 200 y el ID apareció en el contenido, según las aserciones de CI. | APROBADO | Fixture `authenticated_client`; cliente temporal. |
| IT-03 | RES-13, RES-10 | Ruta `POST /guardacliente` + modelo Clientes + BD | Registrar un cliente desde el formulario HTTP y consultar su persistencia. | ID único; nombre “Cliente HTTP”; cupo 40.000; saldo 0. | HTTP 302 hacia /clientes y un registro persistido con el nombre indicado. | La respuesta redirigió a /clientes y la consulta encontró un único registro con el nombre esperado. | APROBADO | Sesión autenticada; BD de pruebas; registro de limpieza. |
| IT-04 | RES-07, RES-10 | Ruta `POST /guardaventa` + modelo Ventas + modelo Clientes + BD | Registrar una cabecera de venta a crédito para el cliente temporal. | ID de cliente temporal; fecha 2026-12-01; crédito 1. | HTTP 302 hacia /ventas y cabecera de venta persistida asociada al cliente. | La respuesta redirigió a /ventas y la consulta encontró una cabecera asociada al cliente. | APROBADO | Sesión autenticada; cliente activo; fixture de limpieza. |
| IT-05 | RES-05, RES-08, RES-10 | Ruta de detalle + Ventas + Productos + Clientes + BD | Agregar dos unidades a una venta a crédito y verificar detalle y efectos encadenados. | Cantidad 2; precio BD 10.000; stock inicial 10; saldo inicial 5.000. | HTTP 302 al detalle; total 20.000; valor pagado 0; stock 8; saldo 25.000; detalle cantidad 2 y precio 10.000. | Las consultas posteriores confirmaron total, valor pagado, stock, saldo, cantidad y precio esperados. | APROBADO | Sesión autenticada; cliente y producto activos; cabecera temporal. |
| IT-06 | RES-03, RES-10 | Ruta `POST /guardacliente` + modelo Clientes + BD | Enviar un identificador de cliente que ya existe y comprobar que no se sobrescribe. | ID existente; nombre “Duplicado”; cupo 1; saldo 0. | HTTP 200 con mensaje “Id ya existe”; el nombre original permanece. | La respuesta fue 200, incluyó el mensaje y el cliente conservó “Cliente de prueba”. | APROBADO | Sesión autenticada; cliente temporal existente. |
| IT-07 | RES-06, RES-10 | Ruta `POST /detalleventa/<n>/agregar` + Ventas + Productos + Clientes + BD | Intentar agregar 11 unidades desde la ruta cuando solo hay 10 en stock. | Cantidad 11; stock 10; venta temporal de contado. | Redirección con error de stock; total 0, stock 10 y saldo 5.000 sin cambios. | La respuesta redirigió con `error=Stock`; los valores consultados fueron (0, 10, 5.000). | APROBADO | Sesión autenticada; cliente y producto activos; cabecera temporal. |
| IT-08 | RES-08, RES-10 | Rutas agregar, modificar y eliminar detalle + Ventas + Productos + Clientes + BD | Agregar 2 unidades, modificar a 3 y eliminar el ítem; verificar recálculos en cada paso. | Precio 10.000; stock inicial 10; saldo inicial 5.000; crédito 1. | Tras modificar: total 30.000, stock 7, saldo 35.000. Tras eliminar: total 0, stock 10, saldo 5.000. | Las consultas posteriores confirmaron los tres valores después de modificar y después de eliminar. | APROBADO | Sesión autenticada; cliente y producto activos; cabecera temporal. |
| IT-09 | RES-10 | Rutas de clientes, productos y usuarios + decorador de sesión | Ejecutar 18 rutas de gestión mediante solicitudes anónimas. | Métodos GET/POST y rutas de alta, edición, actualización, baja y consulta. | Todas redirigen HTTP 302 a /. | Las 18 solicitudes fueron redirigidas a /; el caso parametrizado pasó en CI. | APROBADO | Cliente Flask sin sesión. |
| IT-10 | RES-11, RES-10 | Rutas de agregar y modificar detalle + modelo Ventas | Enviar cantidad no numérica a ambas rutas. | cantidad = "abc". | Redirección controlada con mensaje “La cantidad debe ser un número entero”; no HTTP 500. | Ambos endpoints respondieron HTTP 302 con error controlado. | APROBADO | Cliente Flask autenticado; endpoints de detalle. |
| IT-11 | RES-10 | Ruta POST /guardacliente + sesión + tabla clientes | Enviar una solicitud de alta anónima y consultar si se persistió el ID. | Identificador aleatorio AN… y datos de cliente. | HTTP 302 y cero filas con ese identificador. | La consulta COUNT(*) devolvió 0 tras el POST anónimo. | APROBADO | Cliente Flask sin sesión; BD de pruebas.

### 8.1 Resumen de pruebas de integración

- Casos identificados: 11.
- Ejecuciones efectivas: 29 (IT-09 con 18 rutas e IT-10 con dos endpoints).
- Aprobados en CI: 29; fallidos: 0.

## 9. Aislamiento y limpieza de datos

La suite utiliza los siguientes mecanismos:

1. `COMERCIAL_TESTING=1` es obligatorio para cargar la configuración de pruebas.
2. `COMERCIAL_TEST_DB_NAME` debe contener “test”; de lo contrario, la configuración detiene la carga de las pruebas.
3. `datos_base` genera identificadores aleatorios y crea un cliente y un producto temporales.
4. `registro_pruebas` registra los clientes, productos y ventas creados por cada caso.
5. La limpieza elimina primero los detalles de venta, luego las cabeceras, productos y clientes, respetando las dependencias de las claves foráneas.
6. La limpieza se ejecuta al finalizar el fixture, incluso si el caso falla.
7. Las credenciales se reciben mediante variables de entorno y no se escriben en el plan.

**Nota de QA:** el mecanismo de protección reduce el riesgo de ejecutar pruebas sobre datos productivos, pero debe mantenerse la configuración de una base desechable y exclusiva para pruebas. No se deben introducir credenciales productivas en el entorno de CI.

## 10. Ejecución de las pruebas

Inicializar previamente el esquema de `tienda.sql` en una base exclusiva, por ejemplo `tienda_test`. Configurar las variables de entorno:

```bash
export COMERCIAL_TESTING=1
export COMERCIAL_TEST_DB_NAME=tienda_test
export COMERCIAL_DB_HOST=localhost
export COMERCIAL_DB_PORT=3306
export COMERCIAL_DB_USER=root
export COMERCIAL_DB_PASSWORD='tu_clave'

python -m pytest -v
```

No utilizar credenciales ni bases de datos productivas.

## 11. Evidencia de ejecución automatizada

La ejecución de GitHub Actions para el commit `c94524bc818853e15e7c64c57134fefd17526483` reportó:

- 52 elementos recopilados.
- 52 aprobados.
- 0 fallidos.
- Tiempo de Pytest: 0,27 segundos.
- Entorno: Python 3.12.16, Pytest 9.2.0 y MySQL 8.0.46.

Evidencia: [GitHub Actions – ejecución 49149956391](https://github.com/jhoann-Nini/comercial/actions/runs/49149956391).

**Importante:** la suite valida los escenarios automatizados; no equivale a una auditoría de penetración ni descarta defectos fuera de su alcance.

## 12. Hallazgos exploratorios y estado tras la corrección

| ID de defecto | Hallazgo | Riesgo | Estado de QA | Prueba de regresión requerida |
|---|---|---|---|---|
| DEF-01 | Rutas de gestión sin verificación de sesión. | Acceso o modificación no autorizada de datos. | CORREGIDO Y APROBADO EN CI. | IT-09 verifica 18 rutas; IT-11 comprueba que el POST anónimo no persiste el cliente. |
| DEF-02 | La conversión de cantidad podía producir una excepción no controlada. | Entrada no válida podía producir HTTP 500. | CORREGIDO Y APROBADO EN CI. | IT-10 verifica cantidades no numéricas en agregar y modificar detalle; ambas rutas responden con error controlado. |
| DEF-03 | Consultas de clientes, productos y usuarios interpolaban datos en SQL. | Riesgo de inyección SQL. | CORREGIDO Y APROBADO EN CI. | UT-20 ejecuta el identificador malicioso contra los tres modelos y comprueba que no devuelve todas las filas. |

## 13. Criterio de cierre

El entregable de pruebas se considera documentado cuando las matrices contienen identificación, requisito/funcionalidad, componente, descripción, entradas, resultado esperado, resultado obtenido, estado y prerrequisitos; la suite se ejecuta en una base aislada; y se conserva evidencia asociada a un commit concreto.

Los defectos DEF-01, DEF-02 y DEF-03 están corregidos y sus pruebas de regresión aprobadas. La aceptación de seguridad completa requiere, además, atender las limitaciones pendientes (concurrencia del número de venta, almacenamiento de contraseñas, autorización por rol y CSRF, y medición de cobertura). **No se declara el sistema libre de defectos únicamente por tener 52 pruebas automatizadas aprobadas.**


## 14. Pruebas de regresión de seguridad incorporadas

- **DEF-01 / IT-09 e IT-11:** prueba parametrizada de rutas de gestión sin sesión y comprobación de que una solicitud anónima no persiste un cliente.
- **DEF-02 / IT-10:** prueba parametrizada de cantidad no numérica en las rutas de agregar y modificar detalle. Se espera una redirección controlada con mensaje de validación, nunca un HTTP 500.
- **DEF-03 / UT-20:** prueba parametrizada de identificadores con texto similar a una inyección SQL contra los modelos de clientes, productos y usuarios. Se espera una búsqueda literal sin devolver todos los registros.

Las tres regresiones están aprobadas en la ejecución 49149956391 (52/52). Esto confirma estos escenarios concretos, no constituye una auditoría integral de seguridad. La suite ampliada no sustituye una auditoría de seguridad especializada.
