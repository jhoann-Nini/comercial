"""Fixtures compartidos; exigen una base de datos desechable y aislada."""
import os
import sys
import uuid
from pathlib import Path

import pytest

# Pytest puede iniciar la importación desde tests/; agrega la raíz del proyecto
# para que app.py, conexion.py, models y routes sean importables.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

if os.getenv("COMERCIAL_TESTING") != "1":
    raise RuntimeError("Define COMERCIAL_TESTING=1 y una base exclusiva de pruebas.")

_db_name = os.getenv("COMERCIAL_TEST_DB_NAME", "")
if "test" not in _db_name.lower():
    raise RuntimeError("COMERCIAL_TEST_DB_NAME debe contener 'test' (ej. tienda_test).")

from app import app
from conexion import mi_db


@pytest.fixture
def db():
    """Proporciona la conexión MySQL compartida y confirma operaciones del caso."""
    if not mi_db.is_connected():
        mi_db.reconnect(attempts=2, delay=1)
    yield mi_db
    mi_db.commit()


@pytest.fixture
def registro_pruebas(db):
    """Registra IDs temporales y elimina ventas, detalles, productos y clientes al finalizar."""
    registro = {"clientes": set(), "productos": set(), "ventas": set()}
    yield registro
    cursor = db.cursor()
    try:
        for numero in registro["ventas"]:
            cursor.execute("DELETE FROM detalle_venta WHERE num_venta = %s", (numero,))
            cursor.execute("DELETE FROM venta WHERE num_venta = %s", (numero,))
        for cliente in registro["clientes"]:
            cursor.execute("SELECT num_venta FROM venta WHERE id_cliente = %s", (cliente,))
            numeros = [fila[0] for fila in cursor.fetchall()]
            for numero in numeros:
                cursor.execute("DELETE FROM detalle_venta WHERE num_venta = %s", (numero,))
            cursor.execute("DELETE FROM venta WHERE id_cliente = %s", (cliente,))
        for producto in registro["productos"]:
            cursor.execute("DELETE FROM detalle_venta WHERE id_producto = %s", (producto,))
            cursor.execute("DELETE FROM productos WHERE id_producto = %s", (producto,))
        for cliente in registro["clientes"]:
            cursor.execute("DELETE FROM clientes WHERE id_cliente = %s", (cliente,))
        db.commit()
    finally:
        cursor.close()


@pytest.fixture
def datos_base(db, registro_pruebas):
    """Crea un cliente y producto únicos para el caso y devuelve sus identificadores."""
    sufijo = uuid.uuid4().hex[:9].upper()
    cliente, producto = f"CT{sufijo}"[:15], f"PT{sufijo}"[:15]
    registro_pruebas["clientes"].add(cliente)
    registro_pruebas["productos"].add(producto)
    cursor = db.cursor()
    try:
        cursor.execute(
            "INSERT INTO clientes (id_cliente,nombre,cupo_credito,saldo,activo) "
            "VALUES (%s,%s,%s,%s,1)",
            (cliente, "Cliente de prueba", 50000, 5000),
        )
        cursor.execute(
            "INSERT INTO productos (id_producto,nombre,precio,stock,foto,activo) "
            "VALUES (%s,%s,%s,%s,%s,1)",
            (producto, "Producto de prueba", 10000, 10, ""),
        )
        db.commit()
    finally:
        cursor.close()
    return {"id_cliente": cliente, "id_producto": producto}


@pytest.fixture
def client():
    """Crea un cliente HTTP de pruebas para la aplicación Flask."""
    app.config.update(TESTING=True)
    return app.test_client()


@pytest.fixture
def authenticated_client(client):
    """Devuelve el cliente HTTP con una sesión de prueba autenticada."""
    with client.session_transaction() as session:
        session.update({"login": True, "nombre": "Tester", "rol": "a"})
    return client
