import mysql.connector
from mysql.connector import Error
import os

def get_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
    except Error as e:
        print(f"Error de conexión: {e}")
        return None

# --- CRUD ESTUDIANTES ---
def listar_estudiantes():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT e.*, c.nombre as carrera_nombre 
        FROM estudiantes e 
        JOIN carreras c ON e.carrera_id = c.id
    """)
    res = cursor.fetchall()
    conn.close()
    return res

def obtener_estudiante(id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM estudiantes WHERE id = %s", (id,))
    res = cursor.fetchone()
    conn.close()
    return res

def crear_estudiante(nombre, apellido, correo, carrera_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO estudiantes (nombre, apellido, correo, carrera_id) VALUES (%s, %s, %s, %s)", 
                       (nombre, apellido, correo, carrera_id))
        conn.commit()
        return True
    except Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def editar_estudiante(id, nombre, apellido, correo, carrera_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE estudiantes SET nombre=%s, apellido=%s, correo=%s, carrera_id=%s WHERE id=%s", 
                       (nombre, apellido, correo, carrera_id, id))
        conn.commit()
        return True
    except Error:
        conn.rollback()
        return False
    finally:
        conn.close()

def eliminar_estudiante(id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM estudiantes WHERE id=%s", (id,))
        conn.commit()
        return True
    except Error:
        conn.rollback()
        return False
    finally:
        conn.close()

# --- USUARIOS ---
def obtener_usuario(username):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM usuarios WHERE username = %s", (username,))
    res = cursor.fetchone()
    conn.close()
    return res

def crear_usuario_db(username, password_hash, rol):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)", 
                       (username, password_hash, rol))
        conn.commit()
        return True
    except Error:
        conn.rollback()
        return False
    finally:
        conn.close()