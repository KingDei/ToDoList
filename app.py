# app.py - VERSIÓN FINAL
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

# --- CONFIGURACIÓN ---
basedir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
app.config['SECRET_KEY'] = 'una-clave-secreta-muy-dificil-de-adivinar'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'todo.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# --- MODELOS ---
class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    tareas = db.relationship('Tarea', backref='autor', lazy=True)
    def set_password(self, password): self.password_hash = generate_password_hash(password)
    def check_password(self, password): return check_password_hash(self.password_hash, password)

class Tarea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    texto = db.Column(db.String(200), nullable=False)
    completada = db.Column(db.Boolean, default=False)
    fecha_vencimiento = db.Column(db.Date, nullable=True)
    prioridad = db.Column(db.String(10), default='Media')
    user_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

# --- RUTAS DE AUTENTICACIÓN ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        usuario = Usuario.query.filter_by(username=request.form.get('username')).first()
        if usuario and usuario.check_password(request.form.get('password')):
            session['user_id'], session['username'] = usuario.id, usuario.username
            return redirect(url_for('index'))
        flash('Usuario o contraseña incorrectos.')
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        username, password = request.form.get('username'), request.form.get('password')
        if not username or not password:
            flash('Se requiere usuario y contraseña.')
            return redirect(url_for('registro'))
        if Usuario.query.filter_by(username=username).first():
            flash('El nombre de usuario ya existe.')
            return redirect(url_for('registro'))
        nuevo_usuario = Usuario(username=username); nuevo_usuario.set_password(password)
        db.session.add(nuevo_usuario); db.session.commit()
        flash('¡Registro exitoso! Por favor, inicia sesión.')
        return redirect(url_for('login'))
    return render_template('registro.html')

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('login'))

# --- RUTAS DE LA APP PRINCIPAL Y API (PROTEGIDAS) ---
@app.route('/')
def index():
    if 'user_id' not in session: return redirect(url_for('login'))
    return render_template('index.html', username=session.get('username'))

def tareas_a_json(query):
    return jsonify(tareas=[{
        'id': t.id, 'texto': t.texto, 'completada': t.completada,
        'fecha_vencimiento': t.fecha_vencimiento.strftime('%Y-%m-%d') if t.fecha_vencimiento else None,
        'prioridad': t.prioridad
    } for t in query])

@app.route('/api/tareas')
def obtener_tareas():
    if 'user_id' not in session: return jsonify(error="No autorizado"), 401
    
    base_query = Tarea.query.filter_by(user_id=session['user_id'])
    
    # Filtrado
    filtro = request.args.get('filtro')
    if filtro == 'completadas': base_query = base_query.filter_by(completada=True)
    elif filtro == 'pendientes': base_query = base_query.filter_by(completada=False)
    
    # Ordenamiento
    orden = request.args.get('orden')
    if orden == 'prioridad': base_query = base_query.order_by(db.case(
        {'Alta': 1, 'Media': 2, 'Baja': 3}, value=Tarea.prioridad
    ))
    elif orden == 'fecha': base_query = base_query.order_by(Tarea.fecha_vencimiento.asc())
    else: base_query = base_query.order_by(Tarea.id.desc())

    return tareas_a_json(base_query.all())

@app.route('/api/agregar', methods=['POST'])
def agregar():
    if 'user_id' not in session: return jsonify(error="No autorizado"), 401
    data = request.get_json()
    fecha_venc = datetime.strptime(data.get('fecha'), '%Y-%m-%d').date() if data.get('fecha') else None
    nueva_tarea = Tarea(
        texto=data.get('tarea'),
        user_id=session['user_id'],
        fecha_vencimiento=fecha_venc,
        prioridad=data.get('prioridad')
    )
    db.session.add(nueva_tarea); db.session.commit()
    return obtener_tareas() # Devuelve la lista actualizada y ordenada por defecto

# El resto de las rutas API necesitan ser protegidas también
@app.route('/api/completar/<int:id>', methods=['POST'])
def completar(id):
    if 'user_id' not in session: return jsonify(error="No autorizado"), 401
    tarea = Tarea.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    tarea.completada = not tarea.completada
    db.session.commit()
    return obtener_tareas()

@app.route('/api/eliminar/<int:id>', methods=['POST'])
def eliminar(id):
    if 'user_id' not in session: return jsonify(error="No autorizado"), 401
    tarea = Tarea.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    db.session.delete(tarea)
    db.session.commit()
    return obtener_tareas()

@app.route('/api/editar/<int:id>', methods=['POST'])
def editar(id):
    if 'user_id' not in session: return jsonify(error="No autorizado"), 401
    tarea = Tarea.query.filter_by(id=id, user_id=session['user_id']).first_or_404()
    data = request.get_json()
    tarea.texto, tarea.prioridad = data.get('texto'), data.get('prioridad')
    tarea.fecha_vencimiento = datetime.strptime(data.get('fecha'), '%Y-%m-%d').date() if data.get('fecha') else None
    db.session.commit()
    return obtener_tareas()

if __name__ == '__main__':
    app.run(debug=True)