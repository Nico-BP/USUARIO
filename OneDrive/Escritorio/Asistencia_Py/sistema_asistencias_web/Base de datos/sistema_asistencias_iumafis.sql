CREATE DATABASE sistema_asistencias_iumafis;
USE sistema_asistencias_iumafis;

-- =========================
-- FACULTADES
-- =========================
CREATE TABLE facultades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) UNIQUE NOT NULL,
    decano VARCHAR(100)
);

-- =========================
-- PROGRAMAS
-- =========================
CREATE TABLE programas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    facultad_id INT NOT NULL,
    nivel ENUM('Tecnico Laboral','Tecnologico','Profesional','Especializacion') NOT NULL,

    FOREIGN KEY (facultad_id) REFERENCES facultades(id) ON DELETE CASCADE
);

-- =========================
-- USUARIOS
-- =========================
CREATE TABLE usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    correo VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    rol ENUM('admin','coordinador','docente') NOT NULL,
    facultad_id INT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- ESTUDIANTES
-- =========================
CREATE TABLE estudiantes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    matricula VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    programa_id INT NOT NULL,
    semestre_actual INT NOT NULL,

    FOREIGN KEY (programa_id) REFERENCES programas(id) ON DELETE CASCADE
);

-- =========================
-- ASIGNATURAS
-- =========================
CREATE TABLE asignaturas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    semestre INT NOT NULL,
    programa_id INT NOT NULL,
    docente_id INT NOT NULL,
    horario VARCHAR(100),
    periodo_academico VARCHAR(20) NOT NULL,

    FOREIGN KEY (programa_id) REFERENCES programas(id) ON DELETE CASCADE,
    FOREIGN KEY (docente_id) REFERENCES usuarios(id) ON DELETE CASCADE
);

-- =========================
-- ASISTENCIAS
-- =========================
CREATE TABLE asistencias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    estudiante_id INT NOT NULL,
    asignatura_id INT NOT NULL,
    fecha DATE NOT NULL,
    estado ENUM('presente','ausente','justificado') DEFAULT 'presente',
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (estudiante_id, asignatura_id, fecha),

    FOREIGN KEY (estudiante_id) REFERENCES estudiantes(id) ON DELETE CASCADE,
    FOREIGN KEY (asignatura_id) REFERENCES asignaturas(id) ON DELETE CASCADE
);

-- =========================
-- DATOS DE PRUEBA
-- =========================

INSERT INTO facultades (nombre, decano) VALUES
('Facultad de Ingeniería', 'Dr. Carlos Mendoza'),
('Facultad de Ciencias Empresariales', 'Dra. Laura Torres'),
('Facultad de Ciencias Sociales y Educación', 'Dr. Andrés Silva');

INSERT INTO programas (nombre, facultad_id, nivel) VALUES
('Ingeniería de Software', 1, 'Profesional'),
('Ingeniería Electrónica', 1, 'Profesional'),
('Ingeniería Mecánica', 1, 'Profesional'),
('Administración de Empresas', 2, 'Profesional'),
('Contaduría Pública', 2, 'Profesional');

INSERT INTO usuarios (nombre, correo, password, rol, facultad_id) VALUES
('Admin General','admin@iumafis.edu.co','123456','admin',NULL),
('Coordinador Ingeniería','coordinador.ingenieria@iumafis.edu.co','123456','coordinador',1),
('Profesor Juan Pérez','juan.perez@iumafis.edu.co','123456','docente',NULL),
('Profesora Ana Gómez','ana.gomez@iumafis.edu.co','123456','docente',NULL),
('Profesor Luis Martínez','luis.martinez@iumafis.edu.co','123456','docente',NULL);

INSERT INTO estudiantes (nombre, matricula, email, programa_id, semestre_actual) VALUES
('Ana Sofía López','2024001','ana.lopez@est.iumafis.edu.co',1,2),
('Carlos Andrés Pérez','2024002','carlos.perez@est.iumafis.edu.co',1,2),
('Laura María Torres','2024003','laura.torres@est.iumafis.edu.co',1,2),
('Miguel Ángel Ríos','2024004','miguel.rios@est.iumafis.edu.co',1,3),
('Valentina Castro','2024005','valentina.castro@est.iumafis.edu.co',1,1);

INSERT INTO asignaturas (nombre, semestre, programa_id, docente_id, horario, periodo_academico) VALUES
('Programación I',1,1,3,'Lunes y Miércoles 7-9 AM','2024-1'),
('Programación II',2,1,3,'Lunes y Miércoles 9-11 AM','2024-1'),
('Bases de Datos',2,1,4,'Martes y Jueves 7-9 AM','2024-1'),
('Estructuras de Datos',3,1,3,'Viernes 2-6 PM','2024-1');
