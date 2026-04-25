# MediConnect – Sistema de Gestión de citas odontológicas

---

## Descripción del proyecto
MediConnect es una aplicación de consola desarrollada en **Python** que se conecta a una base de datos **MySQL**. Permite gestionar citas odontológicas en consultorios de pequeña escala, resolviendo la problemática de agendamiento manual mediante llamadas o mensajería informal.

---

### Instalar dependencias
```bash
pip install -r requirements.txt
```

---

## Estructura del proyecto
```
mediconnect/
├── main.py              # Punto de entrada – menús principales
├── auth.py              # Sistema de login y autenticación
├── crud_citas.py        # CRUD de citas
├── crud_pacientes.py    # CRUD de pacientes 
├── validaciones.py      # Todas las validaciones reutilizables
├── db.py                # Conexión a MySQL
├── mediconnect.sql      # Script DDL + datos de prueba
└── requirements.txt     # Dependencias Python
```

---

## Cómo ejecutar
```bash
python main.py
```

---

## Credenciales de prueba
| Email | Contraseña | Rol |
|---|---|---|
| admin@mediconnect.com | Admin123 | admin |
| dra.gomez@mediconnect.com | Doctor456 | odontologo |
| juan.perez@gmail.com | Paciente789 | paciente |

---

## Funcionalidades implementadas

### Autenticación (Login)
- El usuario debe ingresar email y contraseña.
- Máximo **3 intentos** antes de bloquear el acceso.
- El menú se adapta según el **rol** del usuario autenticado.

## Validaciones implementadas

### En Python (validaciones.py)
| Campo | Validación |
|---|---|
| Email | Formato `usuario@dominio.com`, máximo 100 caracteres |
| Contraseña | Mínimo 6 caracteres |
| Nombres / Apellidos | Solo letras y espacios, sin números |
| Documento | 5-20 caracteres alfanuméricos |
| Teléfono | 7-20 caracteres, solo dígitos, +, -, espacios |
| Fecha de cita | Formato AAAA-MM-DD |
| Hora de cita | Formato HH:MM, entre 07:00 y 20:00 |
| Precio | Número positivo |
| Duración | Entero positivo en minutos |

## Descripción de las tablas

### `usuarios`
Tabla central de login. Gestiona el acceso al sistema.

### `odontologos`
Vinculada a `usuarios` (rol odontologo). Almacena datos profesionales.

### `pacientes`
Vinculada a `usuarios` (rol paciente). Incluye historial de alergias.

### `tratamientos`
Catálogo de servicios ofrecidos (duración en minutos y precio).

### `citas`
Tabla principal de operación. Relaciona paciente + odontólogo + tratamiento con fecha, hora y estado. Tiene restricción UNIQUE para evitar doble reserva.

---
