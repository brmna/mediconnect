"""
CRUD de personal (odontologos y admins)
"""

from db import get_connection, close_connection
from validaciones import (
    pedir, validar_solo_letras, validar_telefono,
    validar_email, validar_password, validar_entero_positivo
)
from mysql.connector import Error, IntegrityError


def _imprimir_odontologo(o: dict):
    print()
    print(f"  {'ID':<22}: {o['id_odontologo']}")
    print(f"  {'Nombres':<22}: {o['nombres']} {o['apellidos']}")
    print(f"  {'Especialidad':<22}: {o['especialidad'] or '-'}")
    print(f"  {'Telefono':<22}: {o['telefono'] or '-'}")
    print(f"  {'Email (usuario)':<22}: {o['email']}")
    print(f"  {'Estado cuenta':<22}: {'Activo' if o['activo'] else 'Inactivo'}")


def _imprimir_admin(u: dict):
    print()
    print(f"  {'ID usuario':<22}: {u['id_usuario']}")
    print(f"  {'Email':<22}: {u['email']}")
    print(f"  {'Rol':<22}: {u['rol'].upper()}")
    print(f"  {'Estado cuenta':<22}: {'Activo' if u['activo'] else 'Inactivo'}")
    print(f"  {'Registrado':<22}: {u['fecha_registro']}")


#  CREAR

def crear_personal(usuario: dict):
    print("\n" + "-" * 50)
    print("  REGISTRAR NUEVO PERSONAL")
    print("-" * 50)
    print("\n  Tipo de personal:")
    print("  [1] Odontologo")
    print("  [2] Administrador")
    print("  [0] Cancelar")

    opcion = input("\n  Seleccione: ").strip()

    if opcion == "0":
        return
    elif opcion == "1":
        _crear_odontologo()
    elif opcion == "2":
        _crear_admin()
    else:
        print("  Opcion invalida.")


def _crear_odontologo():
    print("\n" + "-" * 50)
    print("  NUEVO ODONTOLOGO")
    print("-" * 50)

    conn = cursor = None
    try:
        print("\n  -- Datos de acceso al sistema --")
        email    = pedir("  Email      : ", validar_email)
        password = pedir("  Contrasena : ", validar_password)

        print("\n  -- Datos profesionales --")
        nombres      = pedir("  Nombres      : ", lambda v: validar_solo_letras(v, "Nombres"))
        apellidos    = pedir("  Apellidos    : ", lambda v: validar_solo_letras(v, "Apellidos"))
        especialidad = input("  Especialidad (Enter para omitir): ").strip() or None
        telefono     = pedir("  Telefono (Enter para omitir): ",
                             lambda v: validar_telefono(v), opcional=True)

        conn   = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO usuarios (email, password, rol)
            VALUES (%s, %s, 'odontologo')
        """, (email, password))
        id_nuevo_usuario = cursor.lastrowid

        cursor.execute("""
            INSERT INTO odontologos (id_usuario, nombres, apellidos, especialidad, telefono)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_nuevo_usuario, nombres, apellidos, especialidad, telefono))

        conn.commit()
        print(f"\n  Odontologo registrado correctamente.")
        print(f"  ID usuario    : {id_nuevo_usuario}")
        print(f"  ID odontologo : {cursor.lastrowid}")
        print(f"  Email         : {email}")

    except IntegrityError as e:
        if "email" in str(e):
            print("\n  Error: ya existe un usuario con ese email.")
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


def _crear_admin():
    print("\n" + "-" * 50)
    print("  NUEVO ADMINISTRADOR")
    print("  (El admin solo necesita usuario, no tiene ficha adicional)")
    print("-" * 50)

    conn = cursor = None
    try:
        print("\n  -- Datos de acceso al sistema --")
        email    = pedir("  Email      : ", validar_email)
        password = pedir("  Contrasena : ", validar_password)

        conn   = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO usuarios (email, password, rol)
            VALUES (%s, %s, 'admin')
        """, (email, password))

        conn.commit()
        print(f"\n  Administrador registrado correctamente.")
        print(f"  ID usuario : {cursor.lastrowid}")
        print(f"  Email      : {email}")

    except IntegrityError as e:
        if "email" in str(e):
            print("\n  Error: ya existe un usuario con ese email.")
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


#  LEER

def listar_personal(usuario: dict):
    print("\n" + "-" * 50)
    print("  LISTADO DE PERSONAL")
    print("-" * 50)
    print("\n  Ver:")
    print("  [1] Odontologos")
    print("  [2] Administradores")
    opcion = input("\n  Seleccione: ").strip()

    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        if opcion == "1":
            cursor.execute("""
                SELECT o.id_odontologo, o.nombres, o.apellidos,
                       o.especialidad, o.telefono,
                       u.email, u.activo
                FROM   odontologos o
                JOIN   usuarios u ON u.id_usuario = o.id_usuario
                ORDER BY o.apellidos
            """)
            filas = cursor.fetchall()
            if not filas:
                print("  No hay odontologos registrados.")
                return
            print(f"\n  Total: {len(filas)}\n")
            for o in filas:
                _imprimir_odontologo(o)
                print("  " + "." * 48)

        elif opcion == "2":
            cursor.execute("""
                SELECT id_usuario, email, rol, activo, fecha_registro
                FROM   usuarios
                WHERE  rol = 'admin'
                ORDER BY fecha_registro
            """)
            filas = cursor.fetchall()
            if not filas:
                print("  No hay administradores registrados.")
                return
            print(f"\n  Total: {len(filas)}\n")
            for u in filas:
                _imprimir_admin(u)
                print("  " + "." * 48)
        else:
            print("  Opcion invalida.")

    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


#  ACTUALIZAR

def actualizar_personal(usuario: dict):
    print("\n" + "-" * 50)
    print("  ACTUALIZAR PERSONAL")
    print("-" * 50)
    print("\n  Actualizar:")
    print("  [1] Odontologo")
    print("  [2] Administrador / cualquier usuario")
    opcion = input("\n  Seleccione: ").strip()

    if opcion == "1":
        _actualizar_odontologo(usuario)
    elif opcion == "2":
        _actualizar_usuario()
    else:
        print("  Opcion invalida.")


def _actualizar_odontologo(usuario_sesion: dict):
    conn = cursor = None
    try:
        id_odon = pedir("  ID del odontologo: ",
                        lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT o.id_odontologo, o.nombres, o.apellidos,
                   o.especialidad, o.telefono,
                   u.id_usuario, u.email, u.activo
            FROM   odontologos o
            JOIN   usuarios u ON u.id_usuario = o.id_usuario
            WHERE  o.id_odontologo = %s
        """, (id_odon,))
        o = cursor.fetchone()

        if not o:
            print(f"  No existe odontologo con ID {id_odon}.")
            return

        print("\n  Deje vacio para conservar el valor actual.\n")

        # Datos personales
        nombres_in      = input(f"  Nombres      [{o['nombres']}] -> ").strip()
        apellidos_in    = input(f"  Apellidos    [{o['apellidos']}] -> ").strip()
        especialidad_in = input(f"  Especialidad [{o['especialidad'] or '-'}] -> ").strip()
        telefono_in     = input(f"  Telefono     [{o['telefono'] or '-'}] -> ").strip()

        # Datos de acceso
        print("\n  -- Datos de acceso (Enter para conservar) --")
        email_in    = input(f"  Email        [{o['email']}] -> ").strip()
        password_in = input(f"  Contrasena   [****] -> ").strip()
        activo_in   = input(f"  Activo       [{'si' if o['activo'] else 'no'}] (si/no) -> ").strip().lower()

        nuevos_nombres      = validar_solo_letras(nombres_in, "Nombres")    if nombres_in      else o["nombres"]
        nuevos_apellidos    = validar_solo_letras(apellidos_in, "Apellidos") if apellidos_in    else o["apellidos"]
        nueva_especialidad  = especialidad_in if especialidad_in else o["especialidad"]
        nuevo_telefono      = validar_telefono(telefono_in) if telefono_in else o["telefono"]
        nuevo_email         = validar_email(email_in)       if email_in    else o["email"]
        nuevo_password      = validar_password(password_in) if password_in else None
        nuevo_activo        = True if activo_in == "si" else (False if activo_in == "no" else o["activo"])

        # Actualizar tabla odontologos
        cursor.execute("""
            UPDATE odontologos
            SET nombres = %s, apellidos = %s, especialidad = %s, telefono = %s
            WHERE id_odontologo = %s
        """, (nuevos_nombres, nuevos_apellidos, nueva_especialidad, nuevo_telefono, id_odon))

        # Actualizar tabla usuarios
        if nuevo_password:
            cursor.execute("""
                UPDATE usuarios
                SET email = %s, password = %s, activo = %s
                WHERE id_usuario = %s
            """, (nuevo_email, nuevo_password, nuevo_activo, o["id_usuario"]))
        else:
            cursor.execute("""
                UPDATE usuarios
                SET email = %s, activo = %s
                WHERE id_usuario = %s
            """, (nuevo_email, nuevo_activo, o["id_usuario"]))

        conn.commit()
        print(f"\n  Odontologo ID {id_odon} actualizado correctamente.")

    except IntegrityError as e:
        if "email" in str(e):
            print("\n  Error: ese email ya esta en uso.")
        else:
            print(f"\n  Error: {e}")
    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


def _actualizar_usuario():
    """Actualiza email, contrasena y estado activo de cualquier usuario por su ID."""
    conn = cursor = None
    try:
        id_usu = pedir("  ID del usuario: ",
                       lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM usuarios WHERE id_usuario = %s", (id_usu,))
        u = cursor.fetchone()

        if not u:
            print(f"  No existe usuario con ID {id_usu}.")
            return

        print(f"\n  Usuario: {u['email']} | Rol: {u['rol']} | Activo: {'si' if u['activo'] else 'no'}")
        print("\n  Deje vacio para conservar el valor actual.\n")

        email_in    = input(f"  Email      [{u['email']}] -> ").strip()
        password_in = input(f"  Contrasena [****] -> ").strip()
        activo_in   = input(f"  Activo     [{'si' if u['activo'] else 'no'}] (si/no) -> ").strip().lower()

        nuevo_email    = validar_email(email_in)       if email_in    else u["email"]
        nuevo_password = validar_password(password_in) if password_in else None
        nuevo_activo   = True if activo_in == "si" else (False if activo_in == "no" else u["activo"])

        if nuevo_password:
            cursor.execute("""
                UPDATE usuarios SET email = %s, password = %s, activo = %s
                WHERE id_usuario = %s
            """, (nuevo_email, nuevo_password, nuevo_activo, id_usu))
        else:
            cursor.execute("""
                UPDATE usuarios SET email = %s, activo = %s
                WHERE id_usuario = %s
            """, (nuevo_email, nuevo_activo, id_usu))

        conn.commit()
        print(f"\n  Usuario ID {id_usu} actualizado correctamente.")

    except IntegrityError as e:
        if "email" in str(e):
            print("\n  Error: ese email ya esta en uso.")
        else:
            print(f"\n  Error: {e}")
    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


#  ELIMINAR

def eliminar_personal(usuario: dict):
    print("\n" + "-" * 50)
    print("  ELIMINAR PERSONAL")
    print("-" * 50)
    print("\n  Eliminar:")
    print("  [1] Odontologo")
    print("  [2] Administrador")
    opcion = input("\n  Seleccione: ").strip()

    if opcion == "1":
        _eliminar_odontologo(usuario)
    elif opcion == "2":
        _eliminar_admin(usuario)
    else:
        print("  Opcion invalida.")


def _eliminar_odontologo(usuario_sesion: dict):
    conn = cursor = None
    try:
        id_odon = pedir("  ID del odontologo: ",
                        lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT o.id_odontologo, o.nombres, o.apellidos,
                   o.especialidad, o.telefono,
                   u.id_usuario, u.email, u.activo
            FROM   odontologos o
            JOIN   usuarios u ON u.id_usuario = o.id_usuario
            WHERE  o.id_odontologo = %s
        """, (id_odon,))
        o = cursor.fetchone()

        if not o:
            print(f"  No existe odontologo con ID {id_odon}.")
            return

        _imprimir_odontologo(o)

        # Verificar citas activas
        cursor.execute("""
            SELECT COUNT(*) AS total FROM citas
            WHERE id_odontologo = %s AND estado IN ('pendiente', 'confirmada')
        """, (id_odon,))
        activas = cursor.fetchone()["total"]
        if activas > 0:
            print(f"\n  Este odontologo tiene {activas} cita(s) activa(s).")
            print("  Cancele o complete las citas primero.")
            return

        conf = input("\n  Confirma la eliminacion? (s/N): ").strip().lower()
        if conf != "s":
            print("  Operacion cancelada.")
            return

        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (o["id_usuario"],))
        conn.commit()
        print(f"\n  Odontologo ID {id_odon} y su usuario eliminados correctamente.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


def _eliminar_admin(usuario_sesion: dict):
    conn = cursor = None
    try:
        id_usu = pedir("  ID del administrador (usuario): ",
                       lambda v: validar_entero_positivo(v, "ID"))

        # No permitir que el admin se elimine a si mismo
        if id_usu == usuario_sesion["id_usuario"]:
            print("  No puedes eliminar tu propia cuenta.")
            return

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT * FROM usuarios WHERE id_usuario = %s AND rol = 'admin'
        """, (id_usu,))
        u = cursor.fetchone()

        if not u:
            print(f"  No existe administrador con ID {id_usu}.")
            return

        _imprimir_admin(u)

        conf = input("\n  Confirma la eliminacion? (s/N): ").strip().lower()
        if conf != "s":
            print("  Operacion cancelada.")
            return

        cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usu,))
        conn.commit()
        print(f"\n  Administrador ID {id_usu} eliminado correctamente.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)