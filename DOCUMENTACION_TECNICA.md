# Documentación técnica – Sistema Comercial

## Arquitectura
Aplicación Flask organizada en rutas HTTP (`routes/`), modelos (`models/`), configuración (`conexion.py`), plantillas y recursos estáticos. Flujo: navegador → ruta → modelo → MySQL/MariaDB → respuesta.

## Módulos Python

### app.py
- `uploads(nombre)`: sirve una fotografía desde la carpeta configurada.
- `raiz()`: renderiza la página inicial.
- `principal()`: muestra el panel cuando existe sesión.

### conexion.py
- `_es_testing()`: detecta el modo de pruebas.
- `_obtener_config_bd()`: obtiene configuración desde variables de entorno y valida el nombre de la base de pruebas.
- `requiere_sesion(vista)`: decorador que redirige a inicio si no hay sesión.
- `mi_db` y `mi_cursor`: conexión y cursor utilizados por los modelos.

### models/clientes.py – Clientes
- `consultar()`: lista clientes activos.
- `consultar_id(id_cliente)`: busca por identificador.
- `agregar(nuevo_cliente)`: inserta cliente activo.
- `modificar(nuevo_cliente)`: actualiza nombre, cupo y saldo.
- `eliminar(id_cliente)`: realiza borrado lógico.

### models/productos.py – Productos
- `consultar()`: lista productos activos.
- `consultar_id(id_producto)`: busca por identificador.
- `agregar(nuevo_producto)`: inserta producto y fotografía opcional.
- `modificar(nuevo_producto)`: actualiza datos y, si se adjunta, reemplaza la fotografía.
- `eliminar(id_producto)`: realiza borrado lógico.

### models/usuarios.py – Usuarios
- `login(usuario, contrasena)`: comprueba credenciales de un usuario activo.
- `consultar()`: lista usuarios activos.
- `consultar_id(usuario)`: busca por identificador.
- `agregar(nuevo_usuario)`: crea usuario y calcula hash de contraseña.
- `modificar(nuevo_usuario)`: actualiza nombre, contraseña y rol.
- `eliminar(usuario)`: desactiva el usuario.

### models/ventas.py – Ventas
- Consultas: `consultar`, `consultar_detalle`, `consultar_item_detalle`, `consultar_venta_id`.
- `obtener_siguiente_numero`: calcula MAX + 1 (no es una reserva concurrente).
- Validaciones: `_obtener_precio_y_stock_bd`, `_verificar_cupo_cliente`.
- Efectos encadenados: `_recalcular_venta`, `_revertir_efectos`.
- Operaciones: `registrar`, `modificar`, `eliminar`, `registrar_cabecera`.
- Detalles: `agregar_item_detalle`, `modificar_item_detalle`, `eliminar_item_detalle`.

Los métodos y funciones propias de Python cuentan con docstrings que explican propósito, parámetros, retornos, excepciones y efectos laterales según aplique.

## Rutas HTTP
Las vistas de gestión se protegen con `@requiere_sesion`; `/login` es la ruta pública de autenticación.

- Clientes: `GET /clientes`, `GET /agregacliente`, `POST /guardacliente`, `GET /modificacliente/<id>`, `POST /actualizacliente`, `GET /eliminacliente/<id>`, `GET /consulta_id/<id>`.
- Productos: `GET /productos`, `GET /agregaproducto`, `POST /guardaproducto`, `GET /modificaproducto/<id>`, `POST /actualizaproducto`, `GET /eliminaproducto/<id>`.
- Usuarios: `POST /login`, `GET /usuarios`, `GET /agregausuario`, `POST /guardausuario`, `GET /modificausuario/<usuario>`, `POST /actualizausuario`, `GET /eliminausuario/<id>`.
- Ventas: `GET /ventas`, `GET /agregaventa`, `POST /guardaventa`, `GET /modificaventa/<num_venta>`, `POST /actualizaventa`, `GET /eliminaventa/<num_venta>`, `GET /detalleventa/<num_venta>`, POST agregar/modificar y GET eliminar ítem.

## Reglas de negocio
1. Cupo disponible = cupo de crédito − saldo.
2. Ninguna operación a crédito puede superar el cupo disponible.
3. El precio aplicado se consulta en la tabla productos.
4. La cantidad no puede superar el stock.
5. La cabecera se inicia con total y valor pagado en cero.
6. Agregar, modificar o eliminar un detalle actualiza stock, total y saldo cuando corresponde.
7. La cantidad debe ser un entero mayor a cero.

## Base de datos
`tienda.sql` define clientes, productos, usuarios, venta y detalle_venta. Las consultas con identificadores externos en clientes, productos y usuarios utilizan parámetros SQL.

## Configuración
Aplicación: `COMERCIAL_DB_HOST`, `COMERCIAL_DB_PORT`, `COMERCIAL_DB_USER`, `COMERCIAL_DB_PASSWORD`, `COMERCIAL_DB_NAME` y `COMERCIAL_SECRET_KEY`. Pruebas: `COMERCIAL_TESTING=1` y `COMERCIAL_TEST_DB_NAME` con la palabra test. No guardar secretos en el repositorio.

## Pruebas
La suite vive en `tests/test_unitarias.py`, `tests/test_integracion.py` y `tests/conftest.py`. Los fixtures registran y eliminan los datos temporales. Consultar `PLAN_PRUEBAS.md` para comandos y matrices.

## Limitaciones conocidas
- `MAX(num_venta) + 1` puede colisionar con solicitudes concurrentes; se requiere identificador atómico y prueba de concurrencia.
- SHA-512 sin sal no es un algoritmo moderno de almacenamiento de contraseñas; se recomienda planificar migración a Argon2id o bcrypt.
- Autenticación por sesión no sustituye autorización por rol ni protección CSRF.
- Las pruebas de regresión no equivalen a una auditoría de penetración.
