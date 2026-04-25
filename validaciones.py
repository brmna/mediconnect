import re
from datetime import datetime, date


def validar_no_vacio(valor: str, campo: str = "Campo") -> str:
    """Lanza ValueError si el valor está vacío."""
    valor = valor.strip()
    if not valor:
        raise ValueError(f"{campo} no puede estar vacío.")
    return valor


def validar_longitud(valor: str, campo: str, minimo: int = 1, maximo: int = 100) -> str:
    valor = validar_no_vacio(valor, campo)
    if not (minimo <= len(valor) <= maximo):
        raise ValueError(f"{campo} debe tener entre {minimo} y {maximo} caracteres.")
    return valor


def validar_solo_letras(valor: str, campo: str) -> str:
    valor = validar_no_vacio(valor, campo)
    if not re.match(r"^[A-Za-záéíóúÁÉÍÓÚüÜñÑ\s\-']+$", valor):
        raise ValueError(f"{campo} solo puede contener letras y espacios.")
    return valor.strip()


def validar_email(email: str) -> str:
    email = validar_no_vacio(email, "Email")
    patron = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    if not re.match(patron, email):
        raise ValueError("El email no tiene un formato válido. Ejemplo: usuario@dominio.com")
    if len(email) > 100:
        raise ValueError("El email no puede superar los 100 caracteres.")
    return email.lower()


def validar_password(password: str) -> str:
    if len(password) < 6:
        raise ValueError("La contraseña debe tener al menos 6 caracteres.")
    return password


def validar_telefono(telefono: str, requerido: bool = False) -> str:
    telefono = telefono.strip()
    if not telefono:
        if requerido:
            raise ValueError("El teléfono es obligatorio.")
        return None
    patron = r"^[0-9+\-\s]{7,20}$"
    if not re.match(patron, telefono):
        raise ValueError("Teléfono inválido. Use solo dígitos, +, - o espacios (7-20 caracteres).")
    return telefono


def validar_documento(documento: str) -> str:
    documento = validar_no_vacio(documento, "Documento")
    documento = documento.strip()
    if not re.match(r"^[A-Za-z0-9\-]{5,20}$", documento):
        raise ValueError("Documento inválido. Use letras, números o guiones (5-20 caracteres).")
    return documento

def validar_entero_positivo(valor: str, campo: str) -> int:
    try:
        n = int(valor)
        if n <= 0:
            raise ValueError()
        return n
    except (ValueError, TypeError):
        raise ValueError(f"{campo} debe ser un número entero positivo.")


def validar_decimal_positivo(valor: str, campo: str) -> float:
    try:
        n = float(valor.replace(",", "."))
        if n < 0:
            raise ValueError()
        return round(n, 2)
    except (ValueError, TypeError):
        raise ValueError(f"{campo} debe ser un número positivo (ej: 150000 o 150000.50).")

def validar_fecha(fecha_str: str) -> date:
    """Acepta formato YYYY-MM-DD y verifica que sea hoy o en el futuro."""
    fecha_str = fecha_str.strip()
    try:
        fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Fecha inválida. Use el formato AAAA-MM-DD (ej: 2025-08-15).")
    if fecha < date.today():
        raise ValueError("La fecha de la cita no puede ser en el pasado.")
    return fecha


def validar_hora(hora_str: str) -> str:
    """Acepta formato HH:MM y verifica que esté en horario de atención (07:00-20:00)."""
    hora_str = hora_str.strip()
    try:
        hora = datetime.strptime(hora_str, "%H:%M").time()
    except ValueError:
        raise ValueError("Hora inválida. Use el formato HH:MM (ej: 09:30).")
    hora_inicio = datetime.strptime("07:00", "%H:%M").time()
    hora_fin    = datetime.strptime("20:00", "%H:%M").time()
    if not (hora_inicio <= hora <= hora_fin):
        raise ValueError("La hora debe estar en el horario de atención: 07:00 – 20:00.")
    return hora.strftime("%H:%M")

def pedir(prompt: str, validador=None, opcional: bool = False):
    """
    Solicita un valor al usuario con reintentos.
    Si opcional=True y el usuario presiona Enter, retorna None.
    """
    while True:
        try:
            valor = input(prompt).strip()
            if opcional and valor == "":
                return None
            if validador:
                return validador(valor)
            return valor
        except ValueError as e:
            print(f"  ⚠  {e}")

def pedir_opcion_menu(opciones_validas: list) -> str:
    """Pide al usuario que elija una opción del menú."""
    while True:
        opcion = input("  Seleccione una opción: ").strip()
        if opcion in opciones_validas:
            return opcion
        print(f"  Opción no válida. Ingrese una de: {', '.join(opciones_validas)}")
