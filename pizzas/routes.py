from . import pizzas
from flask import render_template, request, redirect, url_for, flash, session
from models import db, Clientes, Pedidos, DetallePedido, Pizzas
import forms
from datetime import datetime

@pizzas.route('/', methods=['GET', 'POST'])
def ventas():
    form = forms.PizzaForm()
    if 'carrito' not in session:
        session['carrito'] = []

    if 'cliente_temp' not in session:
        session['cliente_temp'] = {}

    if request.method == "POST":
        # Actualizar datos del cliente en sesión con lo que viene del formulario
        session['cliente_temp'] = {
            'nombre': request.form.get('nombre', session['cliente_temp'].get('nombre', '')),
            'direccion': request.form.get('direccion', session['cliente_temp'].get('direccion', '')),
            'telefono': request.form.get('telefono', session['cliente_temp'].get('telefono', '')),
            'fecha': request.form.get('fecha', session['cliente_temp'].get('fecha', ''))
        }

    if request.method == "POST" and "btn_agregar" in request.form:
        if form.validate_on_submit():
            precios_base = {'Chica': 40, 'Mediana': 80, 'Grande': 120}
            costo_base = precios_base.get(form.tamano.data)
            
            ings = []
            if form.jamon.data: ings.append("Jamón")
            if form.pina.data: ings.append("Piña")
            if form.champi.data: ings.append("Champiñones")
            
            subtotal = (costo_base + (len(ings) * 10)) * form.num_pizzas.data
            
            nueva_pizza = {
                'tamano': form.tamano.data,
                'ingredientes': ", ".join(ings),
                'cantidad': form.num_pizzas.data,
                'subtotal': float(subtotal)
            }
            
            carrito = session['carrito']
            carrito.append(nueva_pizza)
            session['carrito'] = carrito
            flash("Pizza agregada a la lista", "success")
        else:
            flash("Error en el formulario. Revisa los datos.", "danger")
    
    # Restaurar datos del cliente si existen en sesión
    if session['cliente_temp']:
        form.nombre.data = session['cliente_temp'].get('nombre', '')
        form.direccion.data = session['cliente_temp'].get('direccion', '')
        form.telefono.data = session['cliente_temp'].get('telefono', '')
        if session['cliente_temp'].get('fecha'):
            try:
                # Intentar convertir la fecha si es string
                fecha_val = session['cliente_temp']['fecha']
                if fecha_val and isinstance(fecha_val, str):
                    form.fecha.data = datetime.strptime(fecha_val, '%Y-%m-%d').date()
                else:
                    form.fecha.data = fecha_val
            except:
                pass

    return render_template("pizzas/ventas.html", form=form, carrito=session['carrito'])

@pizzas.route('/quitar/<int:id>', methods=['GET'])
def quitar_pizza(id):
    carrito = session.get('carrito', [])
    if 0 <= id < len(carrito):
        carrito.pop(id)
        session['carrito'] = carrito
        flash("Pizza eliminada de la lista", "warning")
    return redirect(url_for('pizzas.ventas'))

@pizzas.route('/terminar', methods=['POST'])
def terminar():
    carrito = session.get('carrito', [])
    datos_cliente = session.get('cliente_temp', {})

    if not carrito:
        flash("El carrito está vacío", "warning")
        return redirect(url_for('pizzas.ventas'))
    
    if not datos_cliente or not datos_cliente.get('nombre'):
        flash("Datos del cliente no encontrados. Por favor, ingresa los datos del cliente.", "danger")
        return redirect(url_for('pizzas.ventas'))

    total_pedido = sum(item['subtotal'] for item in carrito)

    try:
        # Procesar fecha
        fecha_str = datos_cliente.get('fecha')
        if fecha_str:
            if isinstance(fecha_str, str):
                fecha_final = datetime.strptime(fecha_str, '%Y-%m-%d').date()
            else:
                fecha_final = fecha_str
        else:
            fecha_final = datetime.now().date()
        
        # Buscar/Crear Cliente
        cliente = Clientes.query.filter_by(telefono=datos_cliente['telefono']).first()
        if not cliente:
            cliente = Clientes(
                nombre=datos_cliente['nombre'],
                direccion=datos_cliente['direccion'],
                telefono=datos_cliente['telefono']
            )
            db.session.add(cliente)
            db.session.flush()

        # 2. Crear el Pedido
        nuevo_pedido = Pedidos(
            id_cliente=cliente.id_cliente,
            fecha=fecha_final,
            total=total_pedido
        )
        db.session.add(nuevo_pedido)
        db.session.flush()

        # 3. Guardar Pizzas y Detalles
        for item in carrito:
            nueva_pizza = Pizzas(
                tamano=item['tamano'],
                ingredientes=item['ingredientes'],
                precio=item['subtotal'] / item['cantidad']
            )
            db.session.add(nueva_pizza)
            db.session.flush()

            detalle = DetallePedido(
                id_pedido=nuevo_pedido.id_pedido,
                id_pizza=nueva_pizza.id_pizza,
                cantidad=item['cantidad'],
                subtotal=item['subtotal']
            )
            db.session.add(detalle)

        db.session.commit()
        session.pop('carrito', None)
        session.pop('cliente_temp', None)
        flash(f"Venta guardada con éxito por ${total_pedido}", "success")
        
    except Exception as e:
        db.session.rollback()
        flash(f"Error al guardar: {str(e)}", "danger")

    return redirect(url_for('pizzas.ventas'))