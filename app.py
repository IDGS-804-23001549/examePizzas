from flask import Flask, render_template
from config import Config
from models import db
from config import DevelopmentConfig
from pizzas.routes import pizzas
from reportes.routes import reportes
from flask_migrate import Migrate

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

# Registro de Blueprints
app.register_blueprint(pizzas, url_prefix="/pizzas")
app.register_blueprint(reportes, url_prefix="/reportes")

db.init_app(app)
migrate = Migrate(app, db)

@app.route('/')
def index():
    # Dashboard inicial o redirección a ventas
    return render_template('index.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)