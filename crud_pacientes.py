"""
CRUD de pacientes
"""

from db import get_connection, close_connection
from validaciones import (
    pedir, validar_solo_letras, validar_documento,
    validar_telefono, validar_email, validar_password,
    validar_entero_positivo
)
from mysql.connector import Error, IntegrityError


def _imprimir_paciente(p: dict):
    print()
    print(f"  {'ID':<20}: {p['id_paciente']}")
    print(f"  {'Nombres':<20}: {p['nombres']} {p['apellidos']}")
    print(f"  {'Documento':<20}: {p['documento']}")
    print(f"  {'Telefono':<20}: {p['telefono'] or '-'}")
    print(f"  {'Alergias':<20}: {p['alergias'] or '-'}")
    print(f"  {'Registrado':<20}: {p['fecha_registro']}")


# CREAR 

def crear_paciente(usuario: dict):
    print("\n" + "-" * 50)
    print("  REGISTRAR NUEVO PACIENTE")
    print("  (Se creara el usuario de acceso y su ficha de paciente)")
    print("-" * 50)

    conn = cursor = None
    try:
        # Datos para usuarios
        print("\n  -- Datos de acceso al sistema --")
        email    = pedir("  Email      : ", validar_email)
        password = pedir("  Contrasena : ", validar_password)
        # Datos para pacientes
        print("\n  -- Datos personales --")
        nombres   = pedir("  Nombres    : ", lambda v: validar_solo_letras(v, "Nombres"))
        apellidos = pedir("  Apellidos  : ", lambda v: validar_solo_letras(v, "Apellidos"))
        documento = pedir("  Documento  : ", validar_documento)
        telefono  = pedir("  Telefono (Enter para omitir): ",
                          lambda v: validar_telefono(v), opcional=True)
        alergias_raw = input("  Alergias  (Enter para omitir): ").strip()
        alergias = alergias_raw if alergias_raw else None

        conn   = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO usuarios (email, password, rol)
            VALUES (%s, %s, 'paciente')
        """, (email, password))

        id_nuevo_usuario = cursor.lastrowid

        cursor.execute("""
            INSERT INTO pacientes (id_usuario, nombres, apellidos, documento, telefono, alergias)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (id_nuevo_usuario, nombres, apellidos, documento, telefono, alergias))

        conn.commit()

        print(f"\n  Paciente registrado correctamente.")
        print(f"  ID usuario  : {id_nuevo_usuario}")
        print(f"  ID paciente : {cursor.lastrowid}")
        print(f"  Email       : {email}")

    except IntegrityError as e:
        if "email" in str(e):
            print("\n  Error: ya existe un usuario con ese email.")
        elif "documento" in str(e):
            print("\n  Error: ya existe un paciente con ese documento.")
        else:
            print(f"\n  Error de integridad: {e}")
        if conn:
            conn.rollback()
    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
        if conn:
            conn.rollback()
    finally:
        close_connection(conn, cursor)

# LEER

def listar_pacientes(usuario: dict):
    print("\n" + "-" * 50)
    print("  LISTADO DE PACIENTES")
    print("-" * 50)

    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM pacientes ORDER BY apellidos, nombres"
        )
        pacientes = cursor.fetchall()

        if not pacientes:
            print("  No hay pacientes registrados.\n")
            return

        print(f"\n  Total: {len(pacientes)}\n")
        for p in pacientes:
            _imprimir_paciente(p)
            print("  " + "." * 48)

    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


def buscar_paciente(usuario: dict):
    print("\n" + "-" * 50)
    print("  BUSCAR PACIENTE")
    print("-" * 50)

    termino = input("  Ingrese nombre, apellido o documento: ").strip()
    if not termino:
        print("  Ingrese un termino de busqueda.")
        return

    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        like   = f"%{termino}%"
        cursor.execute("""
            SELECT * FROM pacientes
            WHERE nombres   LIKE %s
               OR apellidos LIKE %s
               OR documento LIKE %s
            ORDER BY apellidos
        """, (like, like, like))
        resultados = cursor.fetchall()

        if not resultados:
            print("  No se encontraron resultados.")
            return

        for p in resultados:
            _imprimir_paciente(p)
            print("  " + "." * 48)

    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


# ACTUALIZAR 

def actualizar_paciente(usuario: dict):
    print("\n" + "-" * 50)
    print("  ACTUALIZAR PACIENTE")
    print("-" * 50)

    conn = cursor = None
    try:
        id_pac = pedir("  ID del paciente: ",
                       lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pacientes WHERE id_paciente = %s", (id_pac,))
        p = cursor.fetchone()

        if not p:
            print(f"  No existe paciente con ID {id_pac}.")
            return

        print("\n  Deje vacio para conservar el valor actual.\n")
        nombres_in   = input(f"  Nombres   [{p['nombres']}] -> ").strip()
        apellidos_in = input(f"  Apellidos [{p['apellidos']}] -> ").strip()
        documento_in = input(f"  Documento [{p['documento']}] -> ").strip()
        telefono_in  = input(f"  Telefono  [{p['telefono'] or '-'}] -> ").strip()
        alergias_in  = input(f"  Alergias  [{p['alergias'] or '-'}] -> ").strip()

        nuevos_nombres   = validar_solo_letras(nombres_in, "Nombres")    if nombres_in   else p["nombres"]
        nuevos_apellidos = validar_solo_letras(apellidos_in, "Apellidos") if apellidos_in else p["apellidos"]
        nuevo_documento  = documento_in if documento_in else p["documento"]
        nuevo_telefono   = validar_telefono(telefono_in)                  if telefono_in  else p["telefono"]
        nuevas_alergias  = alergias_in if alergias_in else p["alergias"]

        cursor.execute("""
            UPDATE pacientes
            SET nombres = %s, apellidos = %s, documento = %s, telefono = %s, alergias = %s
            WHERE id_paciente = %s
        """, (nuevos_nombres, nuevos_apellidos, nuevo_documento, nuevo_telefono, nuevas_alergias, id_pac))
        conn.commit()
        print(f"\n  Paciente ID {id_pac} actualizado correctamente.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


# ELIMINAR 

def eliminar_paciente(usuario: dict):
    print("\n" + "-" * 50)
    print("  ELIMINAR PACIENTE")
    print("  (Tambien se eliminara su usuario de acceso al sistema)")
    print("-" * 50)

    conn = cursor = None
    try:
        id_pac = pedir("  ID del paciente: ",
                       lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pacientes WHERE id_paciente = %s", (id_pac,))
        p = cursor.fetchone()

        if not p:
            print(f"  No existe paciente con ID {id_pac}.")
            return

        _imprimir_paciente(p)

        # Verificar citas activas antes de eliminar
        cursor.execute("""
            SELECT COUNT(*) AS total FROM citas
            WHERE id_paciente = %s AND estado IN ('pendiente', 'confirmada')
        """, (id_pac,))
        activas = cursor.fetchone()["total"]
        if activas > 0:
            print(f"\n  Este paciente tiene {activas} cita(s) activa(s).")
            print("  Cancele o complete las citas primero.")
            return

        conf = input("\n  Confirma la eliminacion? (s/N): ").strip().lower()
        if conf != "s":
            print("  Operacion cancelada.")
            return

        # Al eliminar el usuario, el ON DELETE CASCADE elimina el paciente automaticamente
        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (p["id_usuario"],))
        conn.commit()
        print(f"\n  Paciente ID {id_pac} y su usuario eliminados correctamente.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)
