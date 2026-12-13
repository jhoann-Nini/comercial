from io import BytesIO
import uuid

import pytest
from werkzeug.datastructures import FileStorage

from models.clientes import Clientes
from models.productos import Productos
from models.ventas import Ventas
from models.usuarios import Usuarios


def foto_vacia():
    """Construye un archivo vacío simulado para probar productos sin fotografía."""
    return FileStorage(stream=BytesIO(b""), filename="")


def test_ut01_consultar_cliente_existente(db, datos_base):
    """Verifica la consulta de un cliente existente por su identificador."""
    fila = Clientes().consultar_id(datos_base["id_cliente"])[0]
    assert fila[0] == datos_base["id_cliente"]
    assert fila[1] == "Cliente de prueba"


def test_ut02_consultar_clientes_solo_activos(db, datos_base):
    """Comprueba que el listado excluya clientes inactivos."""
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE clientes SET activo=0 WHERE id_cliente=%s", (datos_base["id_cliente"],))
        db.commit()
    finally:
        cursor.close()
    assert datos_base["id_cliente"] not in [r[0] for r in Clientes().consultar()]


def test_ut03_agregar_cliente(db, registro_pruebas):
    """Comprueba la inserción y persistencia de un cliente nuevo."""
    identificador = "CT" + uuid.uuid4().hex[:9].upper()
    registro_pruebas["clientes"].add(identificador)
    Clientes().agregar([identificador, "Cliente nuevo", 30000, 0])
    fila = Clientes().consultar_id(identificador)[0]
    assert fila[1] == "Cliente nuevo" and int(fila[4]) == 1


def test_ut04_modificar_cliente(db, datos_base):
    """Verifica la actualización de nombre, cupo y saldo."""
    Clientes().modificar([datos_base["id_cliente"], "Actualizado", 70000, 12000])
    fila = Clientes().consultar_id(datos_base["id_cliente"])[0]
    assert (fila[1], int(fila[2]), int(fila[3])) == ("Actualizado", 70000, 12000)


def test_ut05_eliminar_cliente_logicamente(db, datos_base):
    """Comprueba que eliminar un cliente cambie activo a cero."""
    Clientes().eliminar(datos_base["id_cliente"])
    assert int(Clientes().consultar_id(datos_base["id_cliente"])[0][4]) == 0


def test_ut06_consultar_producto_existente(db, datos_base):
    """Verifica la consulta de precio y stock de un producto."""
    fila = Productos().consultar_id(datos_base["id_producto"])[0]
    assert fila[0] == datos_base["id_producto"]
    assert (int(fila[2]), int(fila[3])) == (10000, 10)


def test_ut07_consultar_productos_solo_activos(db, datos_base):
    """Comprueba que el listado excluya productos inactivos."""
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE productos SET activo=0 WHERE id_producto=%s", (datos_base["id_producto"],))
        db.commit()
    finally:
        cursor.close()
    assert datos_base["id_producto"] not in [r[0] for r in Productos().consultar()]


def test_ut08_agregar_producto_sin_fotografia(db, registro_pruebas):
    """Verifica la creación de un producto sin fotografía."""
    identificador = "PT" + uuid.uuid4().hex[:9].upper()
    registro_pruebas["productos"].add(identificador)
    Productos().agregar([identificador, "Producto nuevo", 2500, 6, foto_vacia()])
    fila = Productos().consultar_id(identificador)[0]
    assert fila[1] == "Producto nuevo" and fila[4] == "" and int(fila[5]) == 1


def test_ut09_modificar_producto_sin_cambiar_fotografia(db, datos_base):
    """Comprueba la actualización de datos sin reemplazar la fotografía."""
    Productos().modificar([datos_base["id_producto"], "Editado", 15000, 8, foto_vacia()])
    fila = Productos().consultar_id(datos_base["id_producto"])[0]
    assert (fila[1], int(fila[2]), int(fila[3])) == ("Editado", 15000, 8)


def test_ut10_eliminar_producto_logicamente(db, datos_base):
    """Comprueba el borrado lógico de un producto."""
    Productos().eliminar(datos_base["id_producto"])
    assert int(Productos().consultar_id(datos_base["id_producto"])[0][5]) == 0


def test_ut11_obtener_precio_stock_y_nombre_desde_bd(db, datos_base):
    """Verifica que precio, stock y nombre se lean desde la base de datos."""
    assert Ventas()._obtener_precio_y_stock_bd(datos_base["id_producto"]) == (
        10000, 10, "Producto de prueba"
    )


def test_ut12_producto_inexistente_o_inactivo_lanza_error(db, datos_base):
    """Comprueba el error al solicitar un producto no disponible."""
    Productos().eliminar(datos_base["id_producto"])
    with pytest.raises(ValueError, match="no existe o está inactivo"):
        Ventas()._obtener_precio_y_stock_bd(datos_base["id_producto"])


def test_ut13_cupo_exactamente_disponible_es_valido(db, datos_base):
    """Verifica que el importe igual al cupo disponible sea permitido."""
    Ventas()._verificar_cupo_cliente(datos_base["id_cliente"], 45000)


def test_ut14_credito_superior_al_cupo_disponible_falla(db, datos_base):
    """Comprueba el rechazo de una operación que excede el cupo."""
    with pytest.raises(ValueError, match="Cupo insuficiente"):
        Ventas()._verificar_cupo_cliente(datos_base["id_cliente"], 45001)


def test_ut15_cliente_inexistente_no_registra_cabecera(db):
    """Verifica que no se registre una venta para un cliente inexistente."""
    with pytest.raises(ValueError, match="no existe o está inactivo"):
        Ventas().registrar_cabecera("CLIENTE_NO_EXISTE", "2026-12-01", 1)


# --- Casos adicionales: stock, cantidades inválidas y cupo en el detalle ---

def _crear_venta(registro_pruebas, id_cliente, credito=1):
    """Crea una cabecera de venta temporal y registra su ID para limpieza."""
    from models.ventas import mis_ventas
    numero = mis_ventas.registrar_cabecera(id_cliente, "2026-12-01", credito)
    registro_pruebas["ventas"].add(numero)
    return numero


def _valor(db, sql, parametros):
    """Ejecuta una consulta escalar parametrizada y devuelve su resultado entero."""
    cursor = db.cursor()
    try:
        cursor.execute(sql, parametros)
        return int(cursor.fetchone()[0])
    finally:
        cursor.close()


def test_ut16_cantidad_superior_al_stock_falla(db, datos_base, registro_pruebas):
    """Comprueba el rechazo de cantidades superiores al inventario."""
    numero = _crear_venta(registro_pruebas, datos_base["id_cliente"])
    with pytest.raises(ValueError, match="Stock insuficiente"):
        Ventas().agregar_item_detalle(numero, datos_base["id_producto"], 11)
    stock = _valor(db, "SELECT stock FROM productos WHERE id_producto=%s", (datos_base["id_producto"],))
    assert stock == 10


@pytest.mark.parametrize("cantidad", [0, -3])
def test_ut17_cantidad_cero_o_negativa_falla(db, datos_base, registro_pruebas, cantidad):
    """Verifica el rechazo de cantidades iguales o inferiores a cero."""
    numero = _crear_venta(registro_pruebas, datos_base["id_cliente"])
    with pytest.raises(ValueError, match="mayor a cero"):
        Ventas().agregar_item_detalle(numero, datos_base["id_producto"], cantidad)


def test_ut18_item_que_supera_el_cupo_falla(db, datos_base, registro_pruebas):
    """Comprueba que el exceso de cupo no modifique saldo ni stock."""
    # 5 unidades x 10000 = 50000 > cupo disponible de 45000
    numero = _crear_venta(registro_pruebas, datos_base["id_cliente"])
    with pytest.raises(ValueError, match="Cupo insuficiente"):
        Ventas().agregar_item_detalle(numero, datos_base["id_producto"], 5)
    saldo = _valor(db, "SELECT saldo FROM clientes WHERE id_cliente=%s", (datos_base["id_cliente"],))
    stock = _valor(db, "SELECT stock FROM productos WHERE id_producto=%s", (datos_base["id_producto"],))
    assert (saldo, stock) == (5000, 10)


def test_ut19_cabecera_credito_sin_cupo_falla(db, datos_base):
    """Verifica que no se cree una cabecera a crédito sin cupo disponible."""
    Clientes().modificar([datos_base["id_cliente"], "Cliente de prueba", 50000, 50000])
    with pytest.raises(ValueError, match="no tiene cupo de crédito disponible"):
        Ventas().registrar_cabecera(datos_base["id_cliente"], "2026-12-01", 1)



@pytest.mark.parametrize(
    ("consulta", "identificador"),
    [
        (Clientes().consultar_id, "' OR '1'='1"),
        (Productos().consultar_id, "' OR '1'='1"),
        (Usuarios().consultar_id, "' OR '1'='1"),
    ],
)
def test_ut20_identificadores_sql_maliciosos_no_alteran_consultas(db, consulta, identificador):
    """Verifica que los identificadores se traten como valores y no como SQL."""
    assert consulta(identificador) == []
