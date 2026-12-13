"""Acceso a datos y operaciones de negocio de clientes."""
from conexion import *


class Clientes:
    """Gestiona clientes y su información de crédito."""

    def consultar(self):
        """Obtiene los clientes activos.

        Returns:
            list[tuple]: Filas de clientes cuyo campo activo es 1.
        """
        mi_cursor.execute("SELECT * FROM clientes WHERE activo = %s", (1,))
        return mi_cursor.fetchall()

    def consultar_id(self, id_cliente):
        """Busca clientes por identificador sin interpretar el dato como SQL.

        Args:
            id_cliente: Identificador recibido para la búsqueda.

        Returns:
            list[tuple]: Filas coincidentes; lista vacía si no existe.
        """
        mi_cursor.execute(
            "SELECT * FROM clientes WHERE id_cliente = %s", (id_cliente,)
        )
        return mi_cursor.fetchall()

    def agregar(self, nuevo_cliente):
        """Inserta un cliente activo.

        Args:
            nuevo_cliente: Secuencia [id, nombre, cupo_credito, saldo].

        Efectos:
            Confirma la inserción en la base de datos.
        """
        sql = (
            "INSERT INTO clientes "
            "(id_cliente, nombre, cupo_credito, saldo, activo) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        mi_cursor.execute(sql, (*nuevo_cliente, 1))
        mi_db.commit()

    def modificar(self, nuevo_cliente):
        """Actualiza nombre, cupo y saldo del cliente indicado.

        Args:
            nuevo_cliente: Secuencia [id, nombre, cupo_credito, saldo].

        Efectos:
            Confirma los cambios en la base de datos.
        """
        sql = (
            "UPDATE clientes SET nombre = %s, cupo_credito = %s, saldo = %s "
            "WHERE id_cliente = %s"
        )
        mi_cursor.execute(
            sql,
            (nuevo_cliente[1], nuevo_cliente[2], nuevo_cliente[3], nuevo_cliente[0]),
        )
        mi_db.commit()

    def eliminar(self, id_cliente):
        """Realiza el borrado lógico de un cliente (activo = 0).

        Args:
            id_cliente: Identificador del cliente que se desactiva.

        Efectos:
            Confirma la actualización en la base de datos.
        """
        mi_cursor.execute(
            "UPDATE clientes SET activo = %s WHERE id_cliente = %s",
            (0, id_cliente),
        )
        mi_db.commit()


mis_clientes = Clientes()
