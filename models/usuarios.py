"""Autenticación y acceso a datos de usuarios."""
from conexion import *


class Usuarios:
    """Gestiona credenciales, perfiles y estado de los usuarios."""

    def login(self, usuario, contrasena):
        """Comprueba las credenciales de un usuario activo.

        Args:
            usuario: Nombre de usuario.
            contrasena: Contraseña en texto recibida del formulario.

        Returns:
            list: [True, usuario, nombre, rol] si coincide; en otro caso,
            [False, mensaje].
        """
        sql = (
            "SELECT nombre, contrasena, rol FROM usuarios "
            "WHERE usuario = %s AND activo = %s"
        )
        mi_cursor.execute(sql, (usuario, 1))
        resultado = mi_cursor.fetchone()
        if not resultado:
            return [False, "Credenciales incorrectas"]

        cifrada = hashlib.sha512(contrasena.encode("UTF-8")).hexdigest()
        if cifrada == resultado[1]:
            return [True, usuario, resultado[0], resultado[2]]
        return [False, "Credenciales incorrectas"]

    def consultar(self):
        """Lista los usuarios activos.

        Returns:
            list[tuple]: Filas de usuarios activos.
        """
        mi_cursor.execute("SELECT * FROM usuarios WHERE activo = %s", (1,))
        return mi_cursor.fetchall()

    def consultar_id(self, usuario):
        """Busca un usuario por su identificador mediante SQL parametrizado.

        Args:
            usuario: Nombre de usuario que se desea consultar.

        Returns:
            list[tuple]: Filas coincidentes o lista vacía.
        """
        mi_cursor.execute(
            "SELECT * FROM usuarios WHERE usuario = %s", (usuario,)
        )
        return mi_cursor.fetchall()

    def agregar(self, nuevo_usuario):
        """Crea un usuario almacenando el hash SHA-512 de su contraseña.

        Args:
            nuevo_usuario: Secuencia [usuario, nombre, contraseña, rol].

        Efectos:
            Confirma la inserción en la base de datos.
        """
        cifrada = hashlib.sha512(nuevo_usuario[2].encode("UTF-8")).hexdigest()
        sql = (
            "INSERT INTO usuarios "
            "(usuario, nombre, contrasena, rol, activo) "
            "VALUES (%s, %s, %s, %s, %s)"
        )
        mi_cursor.execute(
            sql, (nuevo_usuario[0], nuevo_usuario[1], cifrada, nuevo_usuario[3], 1)
        )
        mi_db.commit()

    def modificar(self, nuevo_usuario):
        """Actualiza nombre, contraseña y rol de un usuario.

        Args:
            nuevo_usuario: Secuencia [usuario, nombre, contraseña, rol].

        Efectos:
            Calcula el hash de la nueva contraseña y confirma el cambio.
        """
        cifrada = hashlib.sha512(nuevo_usuario[2].encode("UTF-8")).hexdigest()
        sql = (
            "UPDATE usuarios SET nombre = %s, contrasena = %s, rol = %s "
            "WHERE usuario = %s"
        )
        mi_cursor.execute(
            sql, (nuevo_usuario[1], cifrada, nuevo_usuario[3], nuevo_usuario[0])
        )
        mi_db.commit()

    def eliminar(self, usuario):
        """Desactiva lógicamente un usuario.

        Args:
            usuario: Identificador de usuario que se desactiva.

        Efectos:
            Confirma activo = 0 en la base de datos.
        """
        mi_cursor.execute(
            "UPDATE usuarios SET activo = %s WHERE usuario = %s", (0, usuario)
        )
        mi_db.commit()


mis_usuarios = Usuarios()
