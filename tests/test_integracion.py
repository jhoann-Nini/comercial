import uuid
def test_it01_ruta_clientes_sin_sesion_redirige(client):
    response = client.get("/clientes")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_it02_ruta_clientes_con_sesion_renderiza(authenticated_client, datos_base):
    response = authenticated_client.get("/clientes")
    assert response.status_code == 200
    assert datos_base["id_cliente"].encode() in response.data


def test_it03_crear_cliente_desde_ruta_y_persistir(authenticated_client, db, registro_pruebas):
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
