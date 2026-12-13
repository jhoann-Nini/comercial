from datetime import timedelta
from functools import wraps
import hashlib
import os
from random import randint
from flask import Flask, redirect, render_template, request, send_from_directory, session
import mysql.connector

app = Flask(__name__)
app.secret_key = os.getenv("COMERCIAL_SECRET_KEY", str(randint(10000, 99999)))
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(seconds=300)
app.config["CARPETAU"] = os.path.join("uploads")


def _es_testing():
    """Indica si la aplicación se está ejecutando en modo de pruebas."""
    return os.getenv("COMERCIAL_TESTING", "").strip().lower() in ("1", "true", "yes")


def _obtener_config_bd():
    """Construye la configuración MySQL según el entorno y las variables disponibles.

    En modo de pruebas exige una base cuyo nombre incluya 'test' para evitar
    conectar accidentalmente con la base de datos de producción.
    """
    testing = _es_testing()
    database = (
        (os.getenv("COMERCIAL_TEST_DB_NAME") or "tienda_test")
        if testing
        else (os.getenv("COMERCIAL_DB_NAME") or "tienda")
    )

    if testing and "test" not in database.lower():
        raise RuntimeError(
            "COMERCIAL_TEST_DB_NAME debe identificar una base exclusiva de pruebas "
            "(por ejemplo, tienda_test)."
        )

    return {
        "host": os.getenv("COMERCIAL_DB_HOST") or "localhost",
        "port": int(os.getenv("COMERCIAL_DB_PORT") or 3306),
        "user": os.getenv("COMERCIAL_DB_USER") or "root",
        "password": os.getenv("COMERCIAL_DB_PASSWORD", ""),
        "database": database,
    }


mi_db = mysql.connector.connect(**_obtener_config_bd())
mi_cursor = mi_db.cursor()



def requiere_sesion(vista):
    """Protege una vista Flask y redirige a inicio cuando no hay sesión.

    Args:
        vista: Función de vista que requiere una sesión autenticada.

    Returns:
        function: Vista envuelta con la validación de sesión.
    """
    @wraps(vista)
    def vista_protegida(*args, **kwargs):
        """Ejecuta la vista únicamente cuando existe una sesión iniciada."""
        if session.get("login") is not True:
            return redirect("/")
        return vista(*args, **kwargs)

    return vista_protegida
