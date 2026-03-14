from . import reportes
from flask import render_template, request
from models import db, Pedidos, Clientes, DetallePedido, Pizzas
from sqlalchemy import extract, func

@reportes.route('/')
def index():
    filtro_dia = request.args.get('dia', '').lower()
    filtro_mes = request.args.get('mes', '').lower()
    
    query = Pedidos.query
    
    dias = {'domingo': 1, 'lunes': 2, 'martes': 3, 'miercoles': 4, 'jueves': 5, 'viernes': 6, 'sabado': 7}
    meses = {'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6, 
             'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12}

    if filtro_dia in dias:
        query = query.filter(db.func.dayofweek(Pedidos.fecha) == dias[filtro_dia])
    
    if filtro_mes in meses:
        query = query.filter(extract('month', Pedidos.fecha) == meses[filtro_mes])

    resultados = query.all()
    total_acumulado = sum(p.total for p in resultados)

    return render_template('reportes/consultas.html', 
                           pedidos=resultados, 
                           total=total_acumulado,
                           busqueda=filtro_dia or filtro_mes)

@reportes.route('/detalle/<int:id>')
def detalle(id):
    pedido = Pedidos.query.get_or_404(id)
    # Obtenemos los detalles unidos con la info de la pizza
    detalles = DetallePedido.query.filter_by(id_pedido=id).all()
    return render_template('reportes/detalle.html', pedido=pedido, detalles=detalles)