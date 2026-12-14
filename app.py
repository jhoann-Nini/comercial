from conexion import *
import routes.productos
import routes.usuarios
import routes.clientes
import routes.ventas

@app.route("/uploads/<nombre>")
def uploads(nombre):
    """Sirve un archivo solicitado desde la carpeta pública de cargas."""
    return send_from_directory(app.config['CARPETAU'],nombre)

@app.route("/")
def raiz():
    """Renderiza la página inicial de acceso."""
    return render_template("index.html")

@app.route("/principal")
def principal():
    """Muestra el panel principal de la sesión autenticada."""
    if session.get('login')==True:
        nombre = session.get('nombre')
        rol = session.get("rol")
        return render_template("principal.html", nombre=nombre, rol=rol)
    else:
        return redirect("/")

if __name__=="__main__":
    """Inicia el servidor Flask para ejecución local."""
    app.run(host="0.0.0.0",port="5080",debug=True)