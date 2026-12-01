import db
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

load_dotenv()

def crear_usuarios_prueba():
    print("Creando usuarios...")
    
    hash_admin = generate_password_hash("admin123")
    if db.crear_usuario_db("admin", hash_admin, "admin"):
        print("Admin creado (user: admin, pass: admin123)")
    else:
        print("El admin ya existe o hubo un error.")

    hash_editor = generate_password_hash("editor123")
    if db.crear_usuario_db("editor", hash_editor, "editor"):
        print("Editor creado (user: editor, pass: editor123)")
    else:
        print("El editor ya existe o hubo un error.")

if __name__ == "__main__":
    crear_usuarios_prueba()