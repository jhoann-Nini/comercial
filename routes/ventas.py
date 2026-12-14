from datetime import date
import json
from conexion import *
from models.ventas import mis_ventas
from models.clientes import mis_clientes
from models.productos import mis_productos

@app.route("/ventas")
@requiere_sesion
def ventas():
    """Muestra las ventas registradas."""
    if session.get('login') == True:
        resultado = mis_ventas.consultar()
        return render_template("ventas.html", vts=resultado)
    else:
        return redirect("/")

@app.route("/agregaventa")
@requiere_sesion
def agregaventa():
    """Presenta el formulario para crear una cabecera de venta."""
    if session.get('login') == True:
        clientes = mis_clientes.consultar()
        fecha_hoy = date.today().strftime("%Y-%m-%d")
        num_venta = mis_ventas.obtener_siguiente_numero()
        return render_template(
            "agregaventa.html",
            clientes=clientes,
            fecha_hoy=fecha_hoy,
            num_venta=num_venta,
            error=""
        )
    else:
        return redirect("/")

@app.route("/guardaventa", methods=["POST"])
@requiere_sesion
def guardaventa():
    """Valida y registra la cabecera de una venta."""
    if session.get('login') == True:
        id_cliente = request.form["id_cliente"]
        fecha = request.form["fecha"]
        credito = request.form.get("credito", "0")

        try:
            mis_ventas.registrar_cabecera(id_cliente, fecha, credito)
            return redirect("/ventas")
        except ValueError as err:
            clientes = mis_clientes.consultar()
            num_venta = mis_ventas.obtener_siguiente_numero()
            return render_template(
                "agregaventa.html",
                clientes=clientes,
                fecha_hoy=fecha,
                num_venta=num_venta,
                error=str(err)
            )
    else:
        return redirect("/")
            
@app.route("/modificaventa/<int:num_venta>")
@requiere_sesion
def modificaventa(num_venta):
    """Carga los datos y detalles de una venta para editarla."""
    if session.get('login') == True:
        cabecera = mis_ventas.consultar_venta_id(num_venta)
        detalles = mis_ventas.consultar_detalle(num_venta)
        clientes = mis_clientes.consultar()
        productos = mis_productos.consultar()

        items_iniciales = [
            {
                "id_producto": d[0],
                "nombre": d[1],
                "cantidad": int(d[2]),
                "precio": int(d[3])
            }
            for d in detalles
        ]

        return render_template(
            "modificaventa.html",
            venta=cabecera[0],
            items_iniciales=json.dumps(items_iniciales),
            clientes=clientes,
            productos=productos,
            error=""
        )
    else:
        return redirect("/")

@app.route("/actualizaventa", methods=["POST"])
@requiere_sesion
def actualizaventa():
    """Valida y guarda los cambios de una venta y sus ítems."""
    if session.get('login') == True:
        num_venta = int(request.form["num_venta"])
        id_cliente = request.form["id_cliente"]
        fecha = request.form["fecha"]
        credito = request.form.get("credito", "0")
        valor_pagado = request.form.get("valor_pagado", "0")
        items_raw = request.form.get("items_json", "").strip()
        items = json.loads(items_raw) if items_raw else []

        try:
            if not items:
                raise ValueError("La venta debe tener al menos un producto en el detalle.")
            mis_ventas.modificar(num_venta, id_cliente, fecha, credito, valor_pagado, items)
            return redirect("/ventas")
        except ValueError as err:
            cabecera = mis_ventas.consultar_venta_id(num_venta)
            clientes = mis_clientes.consultar()
            productos = mis_productos.consultar()
            return render_template(
                "modificaventa.html",
                venta=cabecera[0],
                items_iniciales=json.dumps(items),
                clientes=clientes,
                productos=productos,
                error=str(err)
            )
    else:
        return redirect("/")

@app.route("/eliminaventa/<int:num_venta>")
@requiere_sesion
def eliminaventa(num_venta):
    """Elimina la venta y revierte sus efectos en stock y saldo."""
    if session.get('login') == True:
        mis_ventas.eliminar(num_venta)
        return redirect("/ventas")
    else:
        return redirect("/")

# --- RUTAS PARA DETALLE DE VENTA ---

@app.route("/detalleventa/<int:num_venta>")
@requiere_sesion
def detalleventa(num_venta):
    """Muestra la cabecera, los detalles y los productos disponibles."""
    if session.get('login') == True:
        cabecera = mis_ventas.consultar_venta_id(num_venta)
        detalles = mis_ventas.consultar_detalle(num_venta)
        productos = mis_productos.consultar()
        error = request.args.get("error", "")
        return render_template(
            "detalleventa.html",
            venta=cabecera[0],
            detalles=detalles,
            productos=productos,
            error=error
        )
    else:
        return redirect("/")

@app.route("/detalleventa/<int:num_venta>/agregar", methods=["POST"])
@requiere_sesion
def agregardetalleventa(num_venta):
    """Agrega un producto al detalle y recalcula los valores relacionados."""
    if session.get('login') == True:
        id_producto = request.form.get("id_producto", "")
        try:
            cantidad = int(request.form.get("cantidad", ""))
        except (TypeError, ValueError):
            return redirect(
                f"/detalleventa/{num_venta}?error=La cantidad debe ser un número entero."
            )
        try:
            mis_ventas.agregar_item_detalle(num_venta, id_producto, cantidad)
            return redirect(f"/detalleventa/{num_venta}")
        except ValueError as err:
            return redirect(f"/detalleventa/{num_venta}?error={err}")
    else:
        return redirect("/")

@app.route("/detalleventa/<int:num_venta>/modificar", methods=["POST"])
@requiere_sesion
def modificardetalleventa(num_venta):
    """Modifica la cantidad de un ítem y recalcula la venta."""
    if session.get('login') == True:
        id_producto = request.form.get("id_producto", "")
        try:
            cantidad = int(request.form.get("cantidad", ""))
        except (TypeError, ValueError):
            return redirect(
                f"/detalleventa/{num_venta}?error=La cantidad debe ser un número entero."
            )
        try:
            mis_ventas.modificar_item_detalle(num_venta, id_producto, cantidad)
            return redirect(f"/detalleventa/{num_venta}")
        except ValueError as err:
            return redirect(f"/detalleventa/{num_venta}?error={err}")
    else:
        return redirect("/")

@app.route("/detalleventa/<int:num_venta>/eliminar/<id_producto>")
@requiere_sesion
def eliminardetalleventa(num_venta, id_producto):
    """Elimina un ítem y restaura el stock y saldo correspondientes."""
    if session.get('login') == True:
        mis_ventas.eliminar_item_detalle(num_venta, id_producto)
        return redirect(f"/detalleventa/{num_venta}")
    else:
        return redirect("/")