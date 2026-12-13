from conexion import *
from models.productos import mis_productos

@app.route("/productos")
@requiere_sesion
def productos():
    """Muestra el catálogo de productos activos."""
    if session.get('login')==True:
        resultado = mis_productos.consultar()
        return render_template("productos.html", pds = resultado)
    else:
        return redirect("/")

@app.route("/agregaproducto")
@requiere_sesion
def agregaproducto():
    """Presenta el formulario de alta de productos."""
     datos = ["","",0,0]
     return render_template("agregaproducto.html", datos=datos)

@app.route("/guardaproducto", methods=["POST"])
@requiere_sesion
def guardaproducto():
    """Valida y registra un producto y su fotografía opcional."""
    id = request.form["id"]
    nombre = request.form["nombre"]
    precio = request.form["precio"]
    stock = request.form["stock"]
    foto = request.files["foto"]
    resultado = mis_productos.consultar_id(id)
    if len(resultado)==0:
        mis_productos.agregar([id,nombre,precio,stock,foto])
        return redirect("/productos")
    else:
        datos = ["Id ya existe",nombre,precio,stock]
        return render_template("agregaproducto.html", datos=datos)

@app.route("/modificaproducto/<id>")
@requiere_sesion
def modificaproducto(id):
    """Presenta el formulario de edición del producto."""
    resultado = mis_productos.consultar_id(id)[0]
    return render_template("modificaproducto.html",datos=resultado)

@app.route("/actualizaproducto", methods=["POST"])
@requiere_sesion
def actualizaproducto():
    """Actualiza los datos y la fotografía opcional del producto."""
    id = request.form["id"]
    nombre = request.form["nombre"]
    precio = request.form["precio"]
    stock = request.form["stock"]
    foto = request.files["foto"]
    mis_productos.modificar([id,nombre,precio,stock,foto])
    return redirect("/productos")

@app.route("/eliminaproducto/<id>")
@requiere_sesion
def eliminaproducto(id):
    """Desactiva lógicamente el producto indicado."""
    mis_productos.eliminar(id)
    return redirect("/productos")
