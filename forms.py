from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, RadioField, BooleanField, DateField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length
from datetime import date

class PizzaForm(FlaskForm):
    # --- Datos del Cliente ---
    nombre = StringField('Nombre completo', validators=[
        DataRequired(message="El nombre es obligatorio"),
        Length(min=3, max=100)
    ])
    direccion = StringField('Dirección', validators=[
        DataRequired(message="La dirección es necesaria")
    ])
    telefono = StringField('Teléfono', validators=[
        DataRequired(message="El teléfono es obligatorio"),
        Length(min=10, max=15)
    ])
    fecha = DateField('Fecha de compra', default=date.today, validators=[DataRequired()])

    # --- Detalles de la Pizza ---
    tamano = RadioField('Tamaño de Pizza', choices=[
        ('Chica', 'Chica ($40)'),
        ('Mediana', 'Mediana ($80)'),
        ('Grande', 'Grande ($120)')
    ], validators=[DataRequired(message="Selecciona un tamaño")])

    # Ingredientes (Booleanos para que Flowbite los pinte como Checkboxes individuales)
    jamon = BooleanField('Jamón ($10)')
    pina = BooleanField('Piña ($10)')
    champi = BooleanField('Champiñones ($10)')

    num_pizzas = IntegerField('Número de Pizzas', validators=[
        DataRequired(message="¿Cuántas pizzas quieres?"),
        NumberRange(min=1, message="Debe ser al menos 1 pizza")
    ])

    # Botón para la lista temporal
    btn_agregar = SubmitField('Agregar')
    
    # Botón para procesar toda la venta
    btn_terminar = SubmitField('Terminar')