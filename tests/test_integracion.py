import uuid
from io import BytesIO

import pytest
def test_it01_ruta_clientes_sin_sesion_redirige(client):
    """Comprueba que el listado de clientes requiere autenticación."""
    response = client.get("/clientes")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_it02_ruta_clientes_con_sesion_renderiza(authenticated_client, datos_base):
    """Verifica que una sesión válida pueda consultar clientes."""
    response = authenticated_client.get("/clientes")
    assert response.status_code == 200
    assert datos_base["id_cliente"].encode() in response.data


def test_it03_crear_cliente_desde_ruta_y_persistir(authenticated_client, db, registro_pruebas):
    """Verifica el alta HTTP de un cliente y su persistencia."""
    identificador = "CI" + uuid.uuid4().hex[:9].upper()
    registro_pruebas["clientes"].add(identificador)
    response = authenticated_client.post(
        "/guardacliente",
        data={"id": identificador, "nombre": "Cliente HTTP", "cupo": "40000", "saldo": "0"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/clientes")
    from models.clientes import mis_clientes
    fila = mis_clientes.consultar_id(identificador)
    assert len(fila) == 1 and fila[0][1] == "Cliente HTTP"


def test_it04_registrar_cabecera_venta_desde_ruta(
    authenticated_client, db, datos_base, registro_pruebas
):
    """Verifica la creación HTTP de una cabecera de venta."""
    response = authenticated_client.post(
        "/guardaventa",
        data={"id_cliente": datos_base["id_cliente"], "fecha": "2026-12-01", "credito": "1"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/ventas")
    cursor = db.cursor()
    try:
        cursor.execute(
            "SELECT num_venta FROM venta WHERE id_cliente=%s ORDER BY num_venta DESC LIMIT 1",
            (datos_base["id_cliente"],),
        )
        fila = cursor.fetchone()
        assert fila is not None
        registro_pruebas["ventas"].add(int(fila[0]))
    finally:
        cursor.close()


def test_it05_agregar_detalle_actualiza_total_stock_y_saldo(
    authenticated_client, db, datos_base, registro_pruebas
):
    """Comprueba los efectos del detalle en total, inventario y saldo."""
    from models.ventas import mis_ventas
    numero = mis_ventas.registrar_cabecera(datos_base["id_cliente"], "2026-12-01", 1)
    registro_pruebas["ventas"].add(numero)
    response = authenticated_client.post(
        f"/detalleventa/{numero}/agregar",
        data={"id_producto": datos_base["id_producto"], "cantidad": "2"},
    )
    assert response.status_code == 302
    assert response.headers["Location"].endswith(f"/detalleventa/{numero}")
    cursor = db.cursor()
    try:
        cursor.execute("SELECT total,valor_pagado FROM venta WHERE num_venta=%s", (numero,))
        total, pagado = cursor.fetchone()
        cursor.execute("SELECT stock FROM productos WHERE id_producto=%s", (datos_base["id_producto"],))
        stock = cursor.fetchone()[0]
        cursor.execute("SELECT saldo FROM clientes WHERE id_cliente=%s", (datos_base["id_cliente"],))
        saldo = cursor.fetchone()[0]
        cursor.execute(
            "SELECT cantidad,precio FROM detalle_venta WHERE num_venta=%s AND id_producto=%s",
            (numero, datos_base["id_producto"]),
        )
        cantidad, precio = cursor.fetchone()
    finally:
        cursor.close()
    assert (int(total), int(pagado)) == (20000, 0)
    assert (int(stock), int(saldo)) == (8, 25000)
    assert (int(cantidad), int(precio)) == (2, 10000)


# --- Casos adicionales: cliente duplicado, stock por ruta y ciclo completo del detalle ---

def _valores(db, numero, id_producto, id_cliente):
    """Consulta total, stock y saldo para comprobar efectos de una operación de venta."""
    cursor = db.cursor()
    try:
        cursor.execute("SELECT total FROM venta WHERE num_venta=%s", (numero,))
        total = int(cursor.fetchone()[0])
        cursor.execute("SELECT stock FROM productos WHERE id_producto=%s", (id_producto,))
        stock = int(cursor.fetchone()[0])
        cursor.execute("SELECT saldo FROM clientes WHERE id_cliente=%s", (id_cliente,))
        saldo = int(cursor.fetchone()[0])
    finally:
        cursor.close()
    return total, stock, saldo


def test_it06_cliente_duplicado_no_se_registra(authenticated_client, db, datos_base):
    """Comprueba que la ruta rechace un identificador de cliente duplicado."""
    response = authenticated_client.post(
        "/guardacliente",
        data={"id": datos_base["id_cliente"], "nombre": "Duplicado", "cupo": "1", "saldo": "0"},
    )
    assert response.status_code == 200
    assert b"Id ya existe" in response.data
    from models.clientes import mis_clientes
    fila = mis_clientes.consultar_id(datos_base["id_cliente"])
    assert len(fila) == 1 and fila[0][1] == "Cliente de prueba"


def test_it07_agregar_mas_que_el_stock_por_ruta(authenticated_client, db, datos_base, registro_pruebas):
    """Verifica que la ruta rechace unidades superiores al stock."""
    from models.ventas import mis_ventas
    numero = mis_ventas.registrar_cabecera(datos_base["id_cliente"], "2026-12-01", 0)
    registro_pruebas["ventas"].add(numero)
    response = authenticated_client.post(
        f"/detalleventa/{numero}/agregar",
        data={"id_producto": datos_base["id_producto"], "cantidad": "11"},
    )
    assert response.status_code == 302
    assert "error=Stock" in response.headers["Location"]
    assert _valores(db, numero, datos_base["id_producto"], datos_base["id_cliente"]) == (0, 10, 5000)


def test_it08_modificar_y_eliminar_item_recalcula_en_cadena(
    authenticated_client, db, datos_base, registro_pruebas
):
    """Comprueba el recálculo encadenado al modificar y eliminar un ítem."""
    from models.ventas import mis_ventas
    numero = mis_ventas.registrar_cabecera(datos_base["id_cliente"], "2026-12-01", 1)
    registro_pruebas["ventas"].add(numero)
    producto, cliente = datos_base["id_producto"], datos_base["id_cliente"]

    authenticated_client.post(f"/detalleventa/{numero}/agregar", data={"id_producto": producto, "cantidad": "2"})
    response = authenticated_client.post(
        f"/detalleventa/{numero}/modificar", data={"id_producto": producto, "cantidad": "3"}
    )
    assert response.status_code == 302
    assert _valores(db, numero, producto, cliente) == (30000, 7, 35000)

    response = authenticated_client.get(f"/detalleventa/{numero}/eliminar/{producto}")
    assert response.status_code == 302
    assert _valores(db, numero, producto, cliente) == (0, 10, 5000)



@pytest.mark.parametrize(
    ("method", "path", "data"),
    [
        ("get", "/agregacliente", None),
        ("post", "/guardacliente", {"id": "NOAUTH01", "nombre": "X", "cupo": "1", "saldo": "0"}),
        ("get", "/modificacliente/NOAUTH01", None),
        ("post", "/actualizacliente", {"id": "NOAUTH01", "nombre": "X", "cupo": "1", "saldo": "0"}),
        ("get", "/eliminacliente/NOAUTH01", None),
        ("get", "/consulta_id/NOAUTH01", None),
        ("get", "/productos", None),
        ("get", "/agregaproducto", None),
        ("post", "/guardaproducto", {"id": "NOAUTH02", "nombre": "X", "precio": "1", "stock": "1", "foto": (BytesIO(b""), "")}),
        ("get", "/modificaproducto/NOAUTH02", None),
        ("post", "/actualizaproducto", {"id": "NOAUTH02", "nombre": "X", "precio": "1", "stock": "1", "foto": (BytesIO(b""), "")}),
        ("get", "/eliminaproducto/NOAUTH02", None),
        ("get", "/usuarios", None),
        ("get", "/agregausuario", None),
        ("post", "/guardausuario", {"usuario": "NOAUTH", "nombre": "X", "contrasena": "x", "rol": "o"}),
        ("get", "/modificausuario/NOAUTH", None),
        ("post", "/actualizausuario", {"usuario": "NOAUTH", "nombre": "X", "contrasena": "x", "rol": "o"}),
        ("get", "/eliminausuario/NOAUTH", None),
    ],
)
def test_it09_rutas_de_gestion_requieren_sesion(client, method, path, data):
    """Verifica que rutas de clientes, productos y usuarios rechacen sesiones ausentes."""
    response = getattr(client, method)(path, data=data)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


@pytest.mark.parametrize(
    ("path", "data"),
    [
        ("/detalleventa/1/agregar", {"id_producto": "101", "cantidad": "abc"}),
        ("/detalleventa/1/modificar", {"id_producto": "101", "cantidad": "abc"}),
    ],
)
def test_it10_cantidad_no_numerica_no_produce_error_500(
    authenticated_client, path, data
):
    """Comprueba que una cantidad no numérica se maneje como error de validación."""
    response = authenticated_client.post(path, data=data)
    assert response.status_code == 302
    assert "error=" in response.headers["Location"]



def test_it11_cliente_no_se_crea_sin_sesion(client, db):
    """Verifica que un POST anónimo no cree ni persista un cliente."""
    identificador = "AN" + uuid.uuid4().hex[:10].upper()
    response = client.post(
        "/guardacliente",
        data={"id": identificador, "nombre": "No autorizado", "cupo": "1000", "saldo": "0"},
    )
    assert response.status_code == 302
    cursor = db.cursor()
    try:
        cursor.execute(
            "SELECT COUNT(*) FROM clientes WHERE id_cliente = %s",
            (identificador,),
        )
        assert cursor.fetchone()[0] == 0
    finally:
        cursor.close()
