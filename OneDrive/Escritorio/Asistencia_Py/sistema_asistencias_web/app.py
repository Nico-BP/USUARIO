from flask import render_template, request, redirect, url_for, session, flash, jsonify
from database import app, mysql
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        password = generate_password_hash(request.form['password'])
        rol = request.form['rol']

        cursor = mysql.connection.cursor()
        try:
            cursor.execute("INSERT INTO usuarios (nombre, correo, password, rol) VALUES (%s,%s,%s,%s)", (nombre, correo, password, rol))
            mysql.connection.commit()
            flash('Usuario registrado correctamente', 'success')
            return redirect(url_for('login'))
        except:
            flash('Error: el correo ya existe', 'danger')
            return redirect(url_for('register'))
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        correo = request.form['correo']
        password = request.form['password']
        clave_admin = request.form.get('clave_admin')

        cursor = mysql.connection.cursor()
        cursor.execute("SELECT id, nombre, password, rol FROM usuarios WHERE correo=%s", (correo,))
        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            if user[3] == 'admin':
                if clave_admin != "abc123": 
                    flash('Clave de administrador incorrecta', 'danger')
                    return redirect(url_for('login'))
            session['id'] = user[0]
            session['nombre'] = user[1]
            session['rol'] = user[3]

            flash('Bienvenido ' + user[1], 'success')
            return redirect(url_for('dashboard'))

        else:
            flash('Credenciales incorrectas', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'id' not in session:
        return redirect(url_for('login'))
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT COUNT(*) FROM estudiantes")
    estudiantes_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM asistencias WHERE fecha = CURDATE() AND estado='presente'")
    asistencias_hoy = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM asistencias WHERE fecha = CURDATE() AND estado='ausente'")
    ausencias_hoy = cursor.fetchone()[0]
    return render_template(
        'dashboard.html',
        nombre=session['nombre'],
        rol=session['rol'],
        estudiantes_count=estudiantes_count,
        asistencias_hoy=asistencias_hoy,
        ausencias_hoy=ausencias_hoy
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# INICIO CRUD ########

@app.route('/estudiantes')
def estudiantes():
    if 'id' not in session:
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT e.id, e.nombre, e.matricula, e.email, p.nombre as programa, e.semestre_actual FROM estudiantes e INNER JOIN programas p ON e.programa_id = p.id ORDER BY e.nombre")
    estudiantes = cursor.fetchall()
    
    cursor.execute("SELECT id, nombre FROM facultades ORDER BY nombre")
    facultades = cursor.fetchall()
    
    return render_template('estudiantes.html', estudiantes=estudiantes, facultades=facultades)

@app.route('/estudiantes/add', methods=['POST'])
def add_estudiante():
    nombre = request.form['nombre']
    matricula = request.form['matricula']
    email = request.form['email']
    programa_id = request.form['programa_id']
    semestre = request.form['semestre_actual']

    cursor = mysql.connection.cursor()
    try:
        cursor.execute("INSERT INTO estudiantes (nombre, matricula, email, programa_id, semestre_actual) VALUES (%s, %s, %s, %s, %s)", (nombre, matricula, email, programa_id, semestre))
        mysql.connection.commit()
        flash('Estudiante agregado correctamente', 'success')
    except:
        flash('Error: La matrícula o email ya existen', 'danger')
    
    return redirect(url_for('estudiantes'))

@app.route('/estudiantes/update/<id>', methods=['GET', 'POST'])
def update_estudiante(id):
    if request.method == 'GET':
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT nombre, email FROM estudiantes WHERE id=%s", (id,))
        estudiante = cursor.fetchone()
        return render_template('update_estudiante.html', estudiante=estudiante, id=id)
    else:
        nombre = request.form['nombre']
        email = request.form['email']
        cursor = mysql.connection.cursor()
        cursor.execute("UPDATE estudiantes SET nombre=%s, email=%s WHERE id=%s", (nombre, email, id))
        mysql.connection.commit()
        flash('Actualizado correctamente', 'success')
        return redirect(url_for('estudiantes'))

@app.route('/estudiantes/delete/<id>')
def delete_estudiante(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM estudiantes WHERE id=%s", (id,))
    mysql.connection.commit()
    flash('Eliminado correctamente', 'success')
    return redirect(url_for('estudiantes'))

# FIN CRUD #######

# MOSTRAR DOCENTES #######
@app.route('/docentes')
def docentes():
    if 'id' not in session:
        return redirect(url_for('login'))
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre, correo FROM usuarios WHERE rol='docente'")
    docentes = cursor.fetchall()

    return render_template('docentes.html', docentes=docentes)


# INICIO ASISTENCIAS #######
@app.route('/tomar_asistencia')
def tomar_asistencia():
    if 'id' not in session:
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre FROM facultades ORDER BY nombre")
    facultades = cursor.fetchall()
    
    fecha_hoy = date.today().isoformat()
    
    return render_template('tomar_asistencia.html', facultades=facultades, fecha_hoy=fecha_hoy)

@app.route('/get_programas/<int:facultad_id>')
def get_programas(facultad_id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre FROM programas WHERE facultad_id = %s", (facultad_id,))
    programas = cursor.fetchall()
    
    programas_list = []
    for programa in programas:
        programas_list.append({
            'id': programa[0],
            'nombre': programa[1]
        })
    
    return jsonify(programas_list)

@app.route('/get_asignaturas/<int:programa_id>')
def get_asignaturas(programa_id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, nombre, semestre FROM asignaturas WHERE programa_id = %s", (programa_id,))
    asignaturas = cursor.fetchall()
    
    asignaturas_list = []
    for asignatura in asignaturas:
        asignaturas_list.append({
            'id': asignatura[0],
            'nombre': asignatura[1],
            'semestre': asignatura[2]
        })
    
    return jsonify(asignaturas_list)

@app.route('/get_estudiantes_asignatura/<int:asignatura_id>')
def get_estudiantes_asignatura(asignatura_id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT e.id, e.nombre, e.matricula, e.semestre_actual FROM estudiantes e INNER JOIN asignaturas a ON e.programa_id = a.programa_id WHERE a.id = %s ORDER BY e.nombre", (asignatura_id,))
    estudiantes = cursor.fetchall()
    
    estudiantes_list = []
    for est in estudiantes:
        estudiantes_list.append({
            'id': est[0],
            'nombre': est[1],
            'matricula': est[2],
            'semestre': est[3]
        })
    
    return jsonify(estudiantes_list)

@app.route('/guardar_asistencia', methods=['POST'])
def guardar_asistencia():
    if 'id' not in session:
        return redirect(url_for('login'))
    
    asignatura_id = request.form['asignatura_id']
    fecha = request.form['fecha']
    
    cursor = mysql.connection.cursor()
    
    for key in request.form:
        if key.startswith('estado_'):
            estudiante_id = key.replace('estado_', '')
            estado = request.form[key]
            cursor.execute("INSERT INTO asistencias (estudiante_id, asignatura_id, fecha, estado) VALUES (%s, %s, %s, %s) ON DUPLICATE KEY UPDATE estado = VALUES(estado)", (estudiante_id, asignatura_id, fecha, estado))
    
    mysql.connection.commit()
    flash('Asistencias guardadas correctamente', 'success')
    return redirect(url_for('dashboard'))

# FIN ASISTENCIAS ########

#ERROR 404 ########
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(debug=True)