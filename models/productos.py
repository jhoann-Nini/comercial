"""Acceso a datos y operaciones de negocio de productos."""
from conexion import *


class Productos:
    """Administra el catálogo, inventario y fotografías de productos."""

    def consultar(self):
        """Obtiene los productos activos.

        Returns:
            list[tuple]: Filas de productos con activo igual a 1.
        """
        mi_cursor.execute("SELECT * FROM productos WHERE activo = %s", (1,))
        return mi_cursor.fetchall()

    def consultar_id(self, id_producto):
        """Busca un producto por su identificador usando parámetros SQL.

        Args:
            id_producto: Identificador del producto.

        Returns:
            list[tuple]: Filas coincidentes o lista vacía.
        """
        mi_cursor.execute(
            "SELECT * FROM productos WHERE id_producto = %s", (id_producto,)
        )
        return mi_cursor.fetchall()

    def agregar(self, nuevo_producto):
        """Inserta un producto y guarda su fotografía si fue suministrada.

        Args:
            nuevo_producto: Secuencia [id, nombre, precio, stock, archivo].

        Efectos:
            Puede guardar un archivo en uploads/ y confirma la inserción SQL.
        """
        nuevo_nombre = ""
        if nuevo_producto[4].filename:
            _, extension = os.path.splitext(nuevo_producto[4].filename)
            nuevo_nombre = "P" + nuevo_producto[0] + extension
            nuevo_producto[4].save(os.path.join(app.config["CARPETAU"], nuevo_nombre))

        sql = (
            "INSERT INTO productos "
            "(id_producto, nombre, precio, stock, foto, activo) "
            "VALUES (%s, %s, %s, %s, %s, %s)"
        )
        mi_cursor.execute(
            sql,
            (nuevo_producto[0], nuevo_producto[1], nuevo_producto[2],
             nuevo_producto[3], nuevo_nombre, 1),
        )
        mi_db.commit()

    def modificar(self, nuevo_producto):
        """Actualiza datos del producto y reemplaza su foto si se adjunta otra.

        Args:
            nuevo_producto: Secuencia [id, nombre, precio, stock, archivo].

        Efectos:
            Actualiza la base de datos y, si hay foto nueva, elimina la anterior
            y guarda el nuevo archivo en la carpeta configurada.
        """
        sql = (
            "UPDATE productos SET nombre = %s, precio = %s, stock = %s "
            "WHERE id_producto = %s"
        )
        mi_cursor.execute(
            sql,
            (nuevo_producto[1], nuevo_producto[2], nuevo_producto[3], nuevo_producto[0]),
        )
        mi_db.commit()

        if nuevo_producto[4].filename:
            mi_cursor.execute(
                "SELECT foto FROM productos WHERE id_producto = %s",
                (nuevo_producto[0],),
            )
            fila = mi_cursor.fetchone()
            foto_anterior = fila[0] if fila else ""
            if foto_anterior:
                ruta_anterior = os.path.join(app.config["CARPETAU"], foto_anterior)
                if os.path.exists(ruta_anterior):
                    os.remove(ruta_anterior)

            _, extension = os.path.splitext(nuevo_producto[4].filename)
            nuevo_nombre = "P" + nuevo_producto[0] + extension
            nuevo_producto[4].save(
                os.path.join(app.config["CARPETAU"], nuevo_nombre)
            )
            mi_cursor.execute(
                "UPDATE productos SET foto = %s WHERE id_producto = %s",
                (nuevo_nombre, nuevo_producto[0]),
            )
            mi_db.commit()

    def eliminar(self, id_producto):
        """Desactiva lógicamente un producto sin borrar su registro.

        Args:
            id_producto: Identificador del producto.

        Efectos:
            Confirma activo = 0 en la base de datos.
        """
        mi_cursor.execute(
            "UPDATE productos SET activo = %s WHERE id_producto = %s",
            (0, id_producto),
        )
        mi_db.commit()


mis_productos = Productos()
