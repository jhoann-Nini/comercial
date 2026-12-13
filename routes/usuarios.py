from conexion import *
from models.usuarios import mis_usuarios

@app.route("/login", methods=["POST"])
def login():
    """Valida credenciales y establece los datos de sesión del usuario."""
    usuario = request.form["usuario"]
    contrasena = request.form["contrasena"]
    resultado = mis_usuarios.login(usuario,contrasena)
    if resultado[0]:
        session["login"] = True
        session["usuario"] = resultado[1]
        session["nombre"] = resultado[2]
        session["rol"] = resultado[3]
        return redirect("/principal")
    else:
        return render_template("index.html",msg=resultado[1])

@app.route("/usuarios")
@requiere_sesion
def usuarios():
    """Muestra el listado de usuarios activos."""
    if session.get('login')==True:
        resultado = mis_usuarios.consultar()
        return render_template("usuarios.html", usr = resultado)
    else:
        return redirect("/")

@app.route("/agregausuario")
@requiere_sesion
def agregausuario():
    """Presenta el formulario de alta de usuarios."""
    datos = ["","","","o"]
    return render_template("agregausuario.html", datos=datos)

@app.route("/guardausuario", methods=["POST"])
@requiere_sesion
def guardausuario():
    """Valida y registra un usuario nuevo."""
    usuario = request.form["usuario"]
    nombre = request.form["nombre"]
    contrasena = request.form["contrasena"]
    rol = request.form["rol"]
    resultado = mis_usuarios.consultar_id(usuario)
    if len(resultado)==0:
        mis_usuarios.agregar([usuario,nombre,contrasena,rol])
        return redirect("/usuarios")
    else:
        datos = ["Usuario ya existe",nombre,contrasena,rol]
        return render_template("agregausuario.html", datos=datos)

@app.route("/modificausuario/<usuario>")
@requiere_sesion
def modificausuario(usuario):
    """Presenta el formulario de edición del usuario."""
    resultado = mis_usuarios.consultar_id(usuario)[0]
    return render_template("modificausuario.html",datos=resultado)

@app.route("/actualizausuario", methods=["POST"])
@requiere_sesion
def actualizausuario():
    """Actualiza nombre, contraseña y rol del usuario."""
    usuario = request.form["usuario"]
    nombre = request.form["nombre"]
    contrasena = request.form["contrasena"]
    rol = request.form["rol"]
    mis_usuarios.modificar([usuario,nombre,contrasena,rol])
    return redirect("/usuarios")

@app.route("/eliminausuario/<id>")
@requiere_sesion
def eliminausuario(id):
    """Desactiva lógicamente el usuario indicado."""
    mis_usuarios.eliminar(id)
    return redirect("/usuarios")
