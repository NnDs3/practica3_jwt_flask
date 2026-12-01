from flask import Flask, request, jsonify
from flask_jwt_extended import JWTManager, create_access_token
from werkzeug.security import check_password_hash
from dotenv import load_dotenv
import re
import os
import db
from auth import rol_requerido

load_dotenv()

app = Flask(__name__)

# Configuración de JWT
app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET")
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 1800 # 30 minutos
jwt = JWTManager(app)

# --- RUTA LOGIN ---
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"msg": "Faltan credenciales"}), 400

    usuario = db.obtener_usuario(data['username'])
    
    if usuario and check_password_hash(usuario['password_hash'], data['password']):
        token = create_access_token(
            identity=usuario['username'], 
            additional_claims={"rol": usuario['rol']}
        )
        return jsonify({"access_token": token}), 200
    
    return jsonify({"msg": "Usuario o contraseña incorrectos"}), 401

# --- CRUD ESTUDIANTES ---

@app.route('/api/estudiantes', methods=['GET'])
def listar_estudiantes():
    estudiantes = db.listar_estudiantes()
    return jsonify(estudiantes), 200

@app.route('/api/estudiantes', methods=['POST'])
@rol_requerido(['admin', 'editor'])
def crear_estudiante():
    data = request.get_json()
    nombre = data.get('nombre')
    apellido = data.get('apellido')
    correo = data.get('correo')
    carrera_id = data.get('carrera_id')

    if not nombre or not apellido or not correo or not carrera_id:
        return jsonify({"msg": "Todos los campos son obligatorios"}), 400
    if not re.match(r"[^@]+@[^@]+\.[^@]+", correo):
        return jsonify({"msg": "Formato de correo inválido"}), 400

    if db.crear_estudiante(nombre, apellido, correo, carrera_id):
        return jsonify({"msg": "Estudiante creado exitosamente"}), 201
    else:
        return jsonify({"msg": "Error: El correo ya existe o la carrera no es válida"}), 409

@app.route('/api/estudiantes/<int:id>', methods=['PUT'])
@rol_requerido(['admin', 'editor'])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    if not estudiante:
        return jsonify({"msg": "Estudiante no encontrado"}), 404

    data = request.get_json()
    nombre = data.get('nombre', estudiante['nombre'])
    apellido = data.get('apellido', estudiante['apellido'])
    correo = data.get('correo', estudiante['correo'])
    carrera_id = data.get('carrera_id', estudiante['carrera_id'])

    if not re.match(r"[^@]+@[^@]+\.[^@]+", correo):
        return jsonify({"msg": "Formato de correo inválido"}), 400

    if db.editar_estudiante(id, nombre, apellido, correo, carrera_id):
        return jsonify({"msg": "Estudiante actualizado"}), 200
    else:
        return jsonify({"msg": "Error al actualizar (posible correo duplicado)"}), 409

@app.route('/api/estudiantes/<int:id>', methods=['DELETE'])
@rol_requerido(['admin'])
def eliminar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    if not estudiante:
        return jsonify({"msg": "Estudiante no encontrado"}), 404

    if db.eliminar_estudiante(id):
        return jsonify({"msg": "Estudiante eliminado"}), 200
    else:
        return jsonify({"msg": "Error al eliminar"}), 500

if __name__ == '__main__':
    app.run(debug=True)