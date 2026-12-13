import json
import pytest
from conexion import *
from models.clientes import Clientes, mis_clientes
from models.ventas import Ventas, mis_ventas
import routes.clientes
import routes.ventas

# ==============================================================================
# 1. CONFIGURACIÓN DE CLASE / FIXTURES (SETUP / TEARDOWN)
# ==============================================================================

class Test_ventas_y_clientes:
    """Pruebas de ejemplo del docente; no son descubiertas por pytest.ini."""

    def setup_class(self):
        """Prepara registros temporales y un cliente Flask autenticado para las pruebas de ejemplo."""
        # Preparación de datos base en la BD y cliente de pruebas de Flask
        self.url = "http://localhost:5080"
        self.id_cliente_prueba = "CLI-PYTEST-01"
        self.id_producto_prueba = "PRD-PYTEST-01"

        # Limpieza preventiva por si quedó basura de una ejecución anterior
        mi_cursor.execute("DELETE FROM detalle_venta WHERE id_producto=%s", (self.id_producto_prueba,))
        mi_cursor.execute("DELETE FROM venta WHERE id_cliente=%s", (self.id_cliente_prueba,))
        mi_cursor.execute("DELETE FROM productos WHERE id_producto=%s", (self.id_producto_prueba,))
        mi_cursor.execute("DELETE FROM clientes WHERE id_cliente=%s", (self.id_cliente_prueba,))
        mi_db.commit()

        # Inserta cliente de prueba con cupo de 50000 y saldo inicial de 5000
        mi_cursor.execute(
            "INSERT INTO clientes (id_cliente, nombre, cupo_credito, saldo, activo) "
            "VALUES (%s, %s, %s, %s, %s)",
            (self.id_cliente_prueba, "Cliente Pytest", 50000, 5000, 1),
        )
        # Inserta producto de prueba con precio 10000 y stock 10
        mi_cursor.execute(
            "INSERT INTO productos (id_producto, nombre, precio, stock, foto, activo) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (self.id_producto_prueba, "Producto Pytest", 10000, 10, "", 1),
        )
        mi_db.commit()

        # Cliente de pruebas de Flask con sesión iniciada para rutas protegidas
        app.config["TESTING"] = True
        self.cliente_flask = app.test_client()
        with self.cliente_flask.session_transaction() as sesion:
            sesion["login"] = True

    def teardown_class(self):
        """Elimina los registros temporales creados por la clase de pruebas."""
        # Limpia los registros creados durante las pruebas para dejar la BD limpia
        mi_cursor.execute("DELETE FROM detalle_venta WHERE id_producto=%s", (self.id_producto_prueba,))
        mi_cursor.execute("DELETE FROM venta WHERE id_cliente=%s", (self.id_cliente_prueba,))
        mi_cursor.execute("DELETE FROM productos WHERE id_producto=%s", (self.id_producto_prueba,))
        mi_cursor.execute("DELETE FROM clientes WHERE id_cliente=%s", (self.id_cliente_prueba,))
        mi_db.commit()

    @pytest.fixture
    def limpiar_ventas_prueba(self):
        """Fixture que revierte ventas, saldo y stock después de cada prueba."""
        # Fixture de apoyo para limpiar ventas creadas en cada prueba y no afectar las siguientes
        yield
        mi_cursor.execute("DELETE FROM detalle_venta WHERE id_producto=%s", (self.id_producto_prueba,))
        mi_cursor.execute("DELETE FROM venta WHERE id_cliente=%s", (self.id_cliente_prueba,))
        mi_cursor.execute(
            "UPDATE clientes SET saldo=%s, cupo_credito=%s WHERE id_cliente=%s",
            (5000, 50000, self.id_cliente_prueba)
        )
        mi_cursor.execute(
            "UPDATE productos SET stock=%s, precio=%s WHERE id_producto=%s",
            (10, 10000, self.id_producto_prueba)
        )
        mi_db.commit()

    # ==========================================================================
    # 2. PRUEBAS UNITARIAS (LÓGICA DE MODELOS Y VALIDACIONES DIRECTAS)
    # ==========================================================================

    def test_consultar_cliente_por_id(self):
        """Comprueba la consulta de un cliente por su identificador."""
        # Prueba unitaria: verifica que Clientes.consultar_id retorne el cliente creado en setup_class
        modelo_clientes = Clientes()
        resultado = modelo_clientes.consultar_id(self.id_cliente_prueba)

        assert len(resultado) == 1
        assert resultado[0][0] == self.id_cliente_prueba
        assert resultado[0][1] == "Cliente Pytest"

    @pytest.mark.parametrize(
        ["deuda_requerida", "debe_fallar"],
        [
            (10000, False),  # Cupo disponible es 45000 (50000 - 5000), 10000 es válido
            (45000, False),  # Usa exactamente todo el cupo disponible
            (45001, True),   # Supera el cupo disponible en 1 peso, debe lanzar ValueError
        ]
    )
    def test_verificar_cupo_cliente_parametrizado(self, deuda_requerida, debe_fallar):
        """Verifica valores válidos y límites excedidos de cupo de crédito."""
        # Prueba unitaria parametrizada: valida la regla de cupo disponible (cupo - saldo)
        modelo_ventas = Ventas()

        if debe_fallar:
            with pytest.raises(ValueError):
                modelo_ventas._verificar_cupo_cliente(self.id_cliente_prueba, deuda_requerida)
        else:
            modelo_ventas._verificar_cupo_cliente(self.id_cliente_prueba, deuda_requerida)
            assert True

    def test_registrar_cabecera_sin_cupo_disponible_lanza_error(self, limpiar_ventas_prueba):
        """Comprueba que una cabecera a crédito falle cuando no hay cupo."""
        # Prueba unitaria: verifica que no se permita registrar una venta a crédito si cupo == saldo
        mi_cursor.execute(
            "UPDATE clientes SET saldo=%s WHERE id_cliente=%s", (50000, self.id_cliente_prueba)
        )
        mi_db.commit()

        with pytest.raises(ValueError) as exc_info:
            mis_ventas.registrar_cabecera(self.id_cliente_prueba, "2026-11-25", 1)

        assert "no tiene cupo de crédito disponible" in str(exc_info.value)

    # ==========================================================================
    # 3. PRUEBAS DE INTEGRACIÓN (RUTAS FLASK + MODELOS + BASE DE DATOS)
    # ==========================================================================

    def test_integracion_crear_venta_y_agregar_detalle_por_rutas(self, limpiar_ventas_prueba):
        """Verifica el flujo HTTP de creación de venta y agregado de detalle."""
        # Prueba de integración: envía POST a /guardaventa y luego POST a /detalleventa/<num>/agregar,
        # verificando la respuesta HTTP, la actualización de stock del producto y el saldo del cliente
        resp_venta = self.cliente_flask.post(
            "/guardaventa",
            data={
                "id_cliente": self.id_cliente_prueba,
                "fecha": "2026-11-25",
                "credito": "1"
            }
        )
        assert resp_venta.status_code == 302
        assert resp_venta.headers["Location"].endswith("/ventas")

        # Obtiene el número de venta recién creado para este cliente de prueba
        mi_cursor.execute(
            "SELECT MAX(num_venta) FROM venta WHERE id_cliente=%s", (self.id_cliente_prueba,)
        )
        num_venta = mi_cursor.fetchone()[0]
        assert num_venta is not None

        # Agrega 2 unidades del producto de prueba (2 * 10000 = 20000)
        resp_detalle = self.cliente_flask.post(
            f"/detalleventa/{num_venta}/agregar",
            data={
                "id_producto": self.id_producto_prueba,
                "cantidad": "2"
            }
        )
        assert resp_detalle.status_code == 302
        assert resp_detalle.headers["Location"].endswith(f"/detalleventa/{num_venta}")

        # Verifica el total de la venta en la BD
        mi_cursor.execute("SELECT total, valor_pagado FROM venta WHERE num_venta=%s", (num_venta,))
        venta_bd = mi_cursor.fetchone()
        assert int(venta_bd[0]) == 20000

        # Verifica que el stock haya bajado de 10 a 8
        mi_cursor.execute("SELECT stock FROM productos WHERE id_producto=%s", (self.id_producto_prueba,))
        stock_bd = mi_cursor.fetchone()[0]
        assert int(stock_bd) == 8

        # Verifica que el saldo del cliente haya subido de 5000 a 25000
        mi_cursor.execute("SELECT saldo FROM clientes WHERE id_cliente=%s", (self.id_cliente_prueba,))
        saldo_bd = mi_cursor.fetchone()[0]
        assert int(saldo_bd) == 25000
