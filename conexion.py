from datetime import timedelta
import hashlib
import os
from random import randint
from flask import Flask, redirect, render_template, request, send_from_directory, session
import mysql.connector

app = Flask(__name__)
app.secret_key = os.getenv("COMERCIAL_SECRET_KEY", str(randint(10000, 99999)))
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(seconds=300)
app.config["CARPETAU"] = os.path.join("uploads")

# En pruebas solo se permite conectar a una base cuyo nombre identifique
# explícitamente un entorno de test. En ejecución normal se conservan los
# valores históricos para no alterar el despliegue existente.
_testing = os.getenv("COMERCIAL_TESTING") == "1"
_database = os.getenv("COMERCIAL_TEST_DB_NAME", "") if _testing else "tienda"
if _testing and "test" not in _database.lower():
    raise RuntimeError(
        "COMERCIAL_TEST_DB_NAME debe ser una base exclusiva de pruebas (p. ej. tienda_test)."
    )

mi_db = mysql.connector.connect(
    host=os.getenv("COMERCIAL_DB_HOST", "localhost"),
    port=int(os.getenv("COMERCIAL_DB_PORT", "3306")),
    user=os.getenv("COMERCIAL_DB_USER", "root"),
    password=os.getenv("COMERCIAL_DB_PASSWORD", ""),
    database=_database,
)
mi_cursor = mi_db.cursor()
