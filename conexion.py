from datetime import timedelta
import hashlib
import os
from random import randint
from flask import Flask, redirect, render_template, request, send_from_directory, session
import mysql.connector

app = Flask(__name__)
app.secret_key = str(randint(10000,99999))
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(seconds=300)
app.config['CARPETAU'] = os.path.join('uploads')

def _es_testing():
    return os.getenv("COMERCIAL_TESTING", "").strip().lower() in ("1", "true", "yes")

def _obtener_config_bd():
    database = (
        (os.getenv("COMERCIAL_TEST_DB_NAME") or "tienda_test")
        if _es_testing()
        else (os.getenv("COMERCIAL_DB_NAME") or "tienda")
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
