"""
(Login) 
"""

from db import get_connection, close_connection
from mysql.connector import Error


def login() -> dict | None:
    print("\n" + "═" * 50)
    print("        MEDICONNECT — Inicio de Sesión")
    print("═" * 50)

    intentos_max = 3
    intentos = 0

    while intentos < intentos_max:
        email    = input("  Email   : ").strip().lower()
        password = input("  Password: ").strip()

        if not email or not password:
            print("  Por favor ingrese sus credenciales.\n")
            intentos += 1
            continue

        conn   = None
        cursor = None
        try:
            conn   = get_connection()
            cursor = conn.cursor(dictionary=True)

            sql = """
                SELECT id_usuario, email, rol, activo
                FROM   usuarios
                WHERE  email = %s AND password = %s
            """
            cursor.execute(sql, (email, password))
            usuario = cursor.fetchone()

            if not usuario:
                intentos += 1
                restantes = intentos_max - intentos
                print(f"  x Credenciales incorrectas. Intentos restantes: {restantes}\n")
            elif not usuario["activo"]:
                print("  x Su cuenta está desactivada. Contacte al administrador.\n")
                return None
            else:
                print(f"\n Bienvenido/a  |  Rol: {usuario['rol'].upper()}")
                return usuario

        except Error as e:
            print(f"nNo se pudo verificar credenciales: {e}")
            return None
        finally:
            close_connection(conn, cursor)

    print("\n  x Número máximo de intentos alcanzado. Programa terminado.\n")
    return None
