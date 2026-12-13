from flask import jsonify

from conexion import *
from models.clientes import mis_clientes

@app.route("/clientes")
@requiere_sesion
def clientes():
    """Muestra los clientes activos a un usuario autenticado."""
    if session.get('login')==True:
        resultado = mis_clientes.consultar()
        return render_template("clientes.html", clt = resultado)
    else:
        return redirect("/")

@app.route("/agregacliente")
@requiere_sesion
def agregacliente():
    """Presenta el formulario de alta de clientes."""
     datos = ["","",0,0]
     return render_template("agregacliente.html", datos=datos)

@app.route("/guardacliente", methods=["POST"])
@requiere_sesion
def guardacliente():
    """Valida y registra un cliente nuevo."""
    id = request.form["id"]
    nombre = request.form["nombre"]
    cupo = request.form["cupo"]
    saldo = request.form["saldo"]
    resultado = mis_clientes.consultar_id(id)
    if len(resultado)==0:
        mis_clientes.agregar([id,nombre,cupo,saldo])
        return redirect("/clientes")
    else:
        datos = ["Id ya existe",nombre,cupo,saldo]
        return render_template("agregacliente.html", datos=datos)

@app.route("/modificacliente/<id>")
@requiere_sesion
def modificacliente(id):
    """Presenta el formulario de edición del cliente indicado."""
    resultado = mis_clientes.consultar_id(id)[0]
    return render_template("modificacliente.html",datos=resultado)

@app.route("/actualizacliente", methods=["POST"])
@requiere_sesion
def actualizacliente():
    """Actualiza los datos del cliente recibidos por formulario."""
    id = request.form["id"]
    nombre = request.form["nombre"]
    cupo = request.form["cupo"]
    saldo = request.form["saldo"]
    mis_clientes.modificar([id,nombre,cupo,saldo])
    return redirect("/clientes")

@app.route("/eliminacliente/<id>")
@requiere_sesion
def eliminacliente(id):
    """Desactiva lógicamente el cliente indicado."""
    mis_clientes.eliminar(id)
    return redirect("/clientes")

@app.route("/consulta_id/<id>")
@requiere_sesion
def consulta_id(id):
    """Devuelve en JSON la existencia y datos básicos del cliente."""
    cliente = mis_clientes.consultar_id(id)
    if len(cliente)==0:
        return jsonify({"mensaje":"No Existe"})
    else:
        return jsonify({"mensaje":"Existe","nombre":cliente[0][1],"cupo":cliente[0][2]})
    