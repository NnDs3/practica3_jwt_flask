from flask import Flask, render_template, request, redirect, url_for, flash
import db
import re
import math

app = Flask(__name__)
app.secret_key = 'super_secret_key'

@app.route('/')
def index():
    return redirect(url_for('listar_carreras'))

# --- RUTAS CARRERAS ---
@app.route('/carreras')
def listar_carreras():
    carreras = db.listar_carreras()
    return render_template('carreras/lista.html', carreras=carreras)

@app.route('/carreras/nueva', methods=['GET', 'POST'])
def crear_carrera():
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        
        if not nombre:
            flash('El nombre es obligatorio', 'danger')
            return render_template('carreras/form.html')
            
        if db.crear_carrera(nombre, descripcion):
            flash('Carrera creada con éxito', 'success')
            return redirect(url_for('listar_carreras'))
        else:
            flash('Error: El nombre de la carrera ya está registrado.', 'danger')
            return render_template('carreras/form.html')
            
    return render_template('carreras/form.html')

@app.route('/carreras/<int:id>/editar', methods=['GET', 'POST'])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)
    if not carrera:
        return render_template('404.html'), 404
        
    if request.method == 'POST':
        nombre = request.form['nombre']
        descripcion = request.form['descripcion']
        
        if db.editar_carrera(id, nombre, descripcion):
            flash('Carrera actualizada exitosamente', 'success')
            return redirect(url_for('listar_carreras'))
        else:
            flash('Error: Ya existe otra carrera con ese nombre.', 'danger')
            return render_template('carreras/form.html', carrera=carrera)
            
    return render_template('carreras/form.html', carrera=carrera)

@app.route('/carreras/<int:id>/eliminar', methods=['POST'])
def eliminar_carrera(id):
    exito, mensaje = db.eliminar_carrera(id)
    if exito:
        flash(mensaje, 'success')
    else:
        flash(mensaje, 'warning')
    return redirect(url_for('listar_carreras'))

@app.route('/carreras/<int:id>')
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)
    if not carrera:
        return render_template('404.html'), 404
    estudiantes, _ = db.listar_estudiantes(filtro_carrera=id, por_pagina=1000)
    return render_template('carreras/detalle.html', carrera=carrera, estudiantes=estudiantes)

# --- RUTAS ESTUDIANTES ---
@app.route('/estudiantes')
def listar_estudiantes():
    buscar = request.args.get('buscar', '')
    filtro = request.args.get('filtro', '')
    pagina = int(request.args.get('pagina', 1))
    
    estudiantes, total = db.listar_estudiantes(buscar, filtro, pagina)
    carreras = db.listar_carreras()
    total_paginas = math.ceil(total / 5)
    
    return render_template('estudiantes/lista.html', 
                           estudiantes=estudiantes, 
                           carreras=carreras, 
                           buscar=buscar, 
                           filtro=filtro, 
                           pagina=pagina, 
                           total_paginas=total_paginas)

@app.route('/estudiantes/nuevo', methods=['GET', 'POST'])
def crear_estudiante():
    carreras = db.listar_carreras()
    
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        correo = request.form['correo']
        carrera_id = request.form['carrera_id']
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", correo):
            flash('Error: El formato del correo es inválido.', 'danger')
            return render_template('estudiantes/form.html', carreras=carreras)
            
        if db.crear_estudiante(nombre, apellido, correo, carrera_id):
            flash('Estudiante creado exitosamente', 'success')
            return redirect(url_for('listar_estudiantes'))
        else:
            flash('Error: El correo ya está registrado en el sistema.', 'danger')
            return render_template('estudiantes/form.html', carreras=carreras)
 
    return render_template('estudiantes/form.html', carreras=carreras)

@app.route('/estudiantes/<int:id>/editar', methods=['GET', 'POST'])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)
    carreras = db.listar_carreras()
    
    if not estudiante:
        return render_template('404.html'), 404
        
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellido = request.form['apellido']
        correo = request.form['correo']
        carrera_id = request.form['carrera_id']
        
        if not re.match(r"[^@]+@[^@]+\.[^@]+", correo):
            flash('Error: El formato del correo es inválido.', 'danger')
            return render_template('estudiantes/form.html', estudiante=estudiante, carreras=carreras)
            
        if db.editar_estudiante(id, nombre, apellido, correo, carrera_id):
            flash('Estudiante actualizado exitosamente', 'success')
            # Mantiene la página actual al redirigir
            pagina_actual = request.args.get('pagina', 1)
            return redirect(url_for('listar_estudiantes', pagina=pagina_actual))
        else:
            flash('Error: El correo ya le pertenece a otro estudiante.', 'danger')
            return render_template('estudiantes/form.html', estudiante=estudiante, carreras=carreras)
            
    return render_template('estudiantes/form.html', estudiante=estudiante, carreras=carreras)

@app.route('/estudiantes/<int:id>/eliminar', methods=['POST'])
def eliminar_estudiante(id):
    if db.eliminar_estudiante(id):
        flash('Estudiante eliminado', 'success')
    else:
        flash('Error al eliminar', 'danger')
    return redirect(url_for('listar_estudiantes'))

if __name__ == '__main__':
    app.run(debug=True)