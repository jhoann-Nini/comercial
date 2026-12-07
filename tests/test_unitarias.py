from io import BytesIO
import uuid

import pytest
from werkzeug.datastructures import FileStorage

from models.clientes import Clientes
from models.productos import Productos
from models.ventas import Ventas


def foto_vacia():
    return FileStorage(stream=BytesIO(b""), filename="")


def test_ut01_consultar_cliente_existente(db, datos_base):
    fila = Clientes().consultar_id(datos_base["id_cliente"])[0]
    assert fila[0] == datos_base["id_cliente"]
    assert fila[1] == "Cliente de prueba"


def test_ut02_consultar_clientes_solo_activos(db, datos_base):
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE clientes SET activo=0 WHERE id_cliente=%s", (datos_base["id_cliente"],))
        db.commit()
    finally:
        cursor.close()
    assert datos_base["id_cliente"] not in [r[0] for r in Clientes().consultar()]


def test_ut03_agregar_cliente(db, registro_pruebas):
    identificador = "CT" + uuid.uuid4().hex[:9].upper()
    registro_pruebas["clientes"].add(identificador)
    Clientes().agregar([identificador, "Cliente nuevo", 30000, 0])
    fila = Clientes().consultar_id(identificador)[0]
    assert fila[1] == "Cliente nuevo" and int(fila[4]) == 1


def test_ut04_modificar_cliente(db, datos_base):
    Clientes().modificar([datos_base["id_cliente"], "Actualizado", 70000, 12000])
    fila = Clientes().consultar_id(datos_base["id_cliente"])[0]
    assert (fila[1], int(fila[2]), int(fila[3])) == ("Actualizado", 70000, 12000)


def test_ut05_eliminar_cliente_logicamente(db, datos_base):
    Clientes().eliminar(datos_base["id_cliente"])
    assert int(Clientes().consultar_id(datos_base["id_cliente"])[0][4]) == 0


def test_ut06_consultar_producto_existente(db, datos_base):
    fila = Productos().consultar_id(datos_base["id_producto"])[0]
    assert fila[0] == datos_base["id_producto"]
    assert (int(fila[2]), int(fila[3])) == (10000, 10)


def test_ut07_consultar_productos_solo_activos(db, datos_base):
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE productos SET activo=0 WHERE id_producto=%s", (datos_base["id_producto"],))
        db.commit()
    finally:
        cursor.close()
    assert datos_base["id_producto"] not in [r[0] for r in Productos().consultar()]


def test_ut08_agregar_producto_sin_fotografia(db, registro_pruebas):
    identificador = "PT" + uuid.uuid4().hex[:9].upper()
    registro_pruebas["productos"].add(identificador)
    Productos().agregar([identificador, "Producto nuevo", 2500, 6, foto_vacia()])
    fila = Productos().consultar_id(identificador)[0]
    assert fila[1] == "Producto nuevo" and fila[4] == "" and int(fila[5]) == 1


def test_ut09_modificar_producto_sin_cambiar_fotografia(db, datos_base):
    Productos().modificar([datos_base["id_producto"], "Editado", 15000, 8, foto_vacia()])
    fila = Productos().consultar_id(datos_base["id_producto"])[0]
    assert (fila[1], int(fila[2]), int(fila[3])) == ("Editado", 15000, 8)


def test_ut10_eliminar_producto_logicamente(db, datos_base):
    Productos().eliminar(datos_base["id_producto"])
    assert int(Productos().consultar_id(datos_base["id_producto"])[0][5]) == 0


def test_ut11_obtener_precio_stock_y_nombre_desde_bd(db, datos_base):
    assert Ventas()._obtener_precio_y_stock_bd(datos_base["id_producto"]) == (
        10000, 10, "Producto de prueba"
    )


def test_ut12_producto_inexistente_o_inactivo_lanza_error(db, datos_base):
    Productos().eliminar(datos_base["id_producto"])
    with pytest.raises(ValueError, match="no existe o está inactivo"):
        Ventas()._obtener_precio_y_stock_bd(datos_base["id_producto"])


def test_ut13_cupo_exactamente_disponible_es_valido(db, datos_base):
    Ventas()._verificar_cupo_cliente(datos_base["id_cliente"], 45000)


def test_ut14_credito_superior_al_cupo_disponible_falla(db, datos_base):
    with pytest.raises(ValueError, match="Cupo insuficiente"):
        Ventas()._verificar_cupo_cliente(datos_base["id_cliente"], 45001)


def test_ut15_cliente_inexistente_no_registra_cabecera(db):
    with pytest.raises(ValueError, match="no existe o está inactivo"):
        Ventas().registrar_cabecera("CLIENTE_NO_EXISTE", "2026-12-01", 1)
