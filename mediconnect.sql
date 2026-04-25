CREATE DATABASE IF NOT EXISTS mediconnect;
USE mediconnect;

-- usuarios
CREATE TABLE usuarios (
    id_usuario     INT PRIMARY KEY AUTO_INCREMENT,
    email          VARCHAR(100) UNIQUE NOT NULL,
    password       VARCHAR(255) NOT NULL,
    rol            ENUM('admin', 'odontologo', 'paciente') NOT NULL,
    activo         BOOLEAN DEFAULT TRUE,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- odontologos
CREATE TABLE odontologos (
    id_odontologo INT PRIMARY KEY AUTO_INCREMENT,
    id_usuario    INT UNIQUE,
    nombres       VARCHAR(100) NOT NULL,
    apellidos     VARCHAR(100) NOT NULL,
    especialidad  VARCHAR(100),
    telefono      VARCHAR(20),
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- pacientes
CREATE TABLE pacientes (
    id_paciente    INT PRIMARY KEY AUTO_INCREMENT,
    id_usuario     INT UNIQUE,
    nombres        VARCHAR(100) NOT NULL,
    apellidos      VARCHAR(100) NOT NULL,
    documento      VARCHAR(20) UNIQUE NOT NULL,
    telefono       VARCHAR(20),
    alergias       TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- tratamientos
CREATE TABLE tratamientos (
    id_tratamiento INT PRIMARY KEY AUTO_INCREMENT,
    nombre         VARCHAR(100) NOT NULL,
    descripcion    TEXT,
    duracion       INT,
    precio         DECIMAL(10, 2)
);

-- citas
CREATE TABLE citas (
    id_cita        INT PRIMARY KEY AUTO_INCREMENT,
    id_paciente    INT NOT NULL,
    id_odontologo  INT NOT NULL,
    id_tratamiento INT NOT NULL,
    fecha          DATE NOT NULL,
    hora           TIME NOT NULL,
    estado         ENUM('pendiente', 'confirmada', 'completada', 'cancelada') DEFAULT 'pendiente',
    observaciones  TEXT,
    FOREIGN KEY (id_paciente)    REFERENCES pacientes(id_paciente),
    FOREIGN KEY (id_odontologo)  REFERENCES odontologos(id_odontologo),
    FOREIGN KEY (id_tratamiento) REFERENCES tratamientos(id_tratamiento),
    UNIQUE (id_odontologo, fecha, hora)
);


INSERT INTO usuarios (email, password, rol) VALUES
('admin@mediconnect.com',     'admin123',    'admin'),
('dra.gomez@mediconnect.com', 'doctor456',   'odontologo'),
('juan.perez@gmail.com',      'paciente789', 'paciente');

INSERT INTO odontologos (id_usuario, nombres, apellidos, especialidad, telefono)
VALUES (2, 'Ana', 'Gomez', 'Ortodoncia', '3009876543');

INSERT INTO pacientes (id_usuario, nombres, apellidos, documento, telefono)
VALUES (3, 'Juan', 'Perez', '123456789', '3001234567');

INSERT INTO tratamientos (nombre, descripcion, duracion, precio) VALUES
('Consulta general',  'Revision bucal de rutina',         30,  50000),
('Limpieza dental',   'Profilaxis y detartraje',           60,  80000),
('Extraccion simple', 'Extraccion de pieza dental simple', 45, 120000),
('Blanqueamiento',    'Blanqueamiento dental con luz LED', 90, 250000);
