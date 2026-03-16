from database import mysql

class UsuarioModel:
    @staticmethod
    def get_by_email(email):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
        return cursor.fetchone()
    
    @staticmethod
    def get_by_id(id):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE id = %s", (id,))
        return cursor.fetchone()

class EstudianteModel:
    @staticmethod
    def get_all():
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT e.*, p.nombre as programa_nombre, f.nombre as facultad_nombre
            FROM estudiantes e
            INNER JOIN programas p ON e.programa_id = p.id
            INNER JOIN facultades f ON p.facultad_id = f.id
            ORDER BY e.nombre
        """)
        return cursor.fetchall()
    
    @staticmethod
    def get_by_programa(programa_id):
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM estudiantes WHERE programa_id = %s ORDER BY nombre", (programa_id,))
        return cursor.fetchall()

class AsistenciaModel:
    @staticmethod
    def get_by_asignatura_fecha(asignatura_id, fecha):
        cursor = mysql.connection.cursor()
        cursor.execute("""
            SELECT a.*, e.nombre, e.matricula
            FROM asistencias a
            INNER JOIN estudiantes e ON a.estudiante_id = e.id
            WHERE a.asignatura_id = %s AND a.fecha = %s
        """, (asignatura_id, fecha))
        return cursor.fetchall()