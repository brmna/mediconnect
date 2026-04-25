"""
Operaciones CRUD sobre la tabla citas
"""

from db import get_connection, close_connection
from validaciones import (
    pedir, pedir_opcion_menu,
    validar_entero_positivo, validar_fecha, validar_hora
)
from mysql.connector import Error, IntegrityError

def _listar_pacientes(cursor) -> list:
    cursor.execute(
        "SELECT id_paciente, nombres, apellidos, documento FROM pacientes ORDER BY apellidos"
    )
    return cursor.fetchall()


def _listar_odontologos(cursor) -> list:
    cursor.execute(
        "SELECT id_odontologo, nombres, apellidos, especialidad FROM odontologos ORDER BY apellidos"
    )
    return cursor.fetchall()


def _listar_tratamientos(cursor) -> list:
    cursor.execute(
        "SELECT id_tratamiento, nombre, duracion, precio FROM tratamientos ORDER BY id_tratamiento"
    )
    return cursor.fetchall()

def _mostrar_lista(filas: list, columnas: list, titulo: str):
    print(f"\n  {titulo}")
    print("  " + "-" * 60)
    anchos = [max(len(str(f[c])) for f in filas + [dict(zip(columnas, columnas))]) for c in columnas]
    print("  " + "  ".join(str(c).ljust(a) for c, a in zip(columnas, anchos)))
    print("  " + "-" * 60)
    for fila in filas:
        print("  " + "  ".join(str(fila[c]).ljust(a) for c, a in zip(columnas, anchos)))
    print()


def _seleccionar_id(cursor, lista_func, col_id: str, columnas: list, titulo: str, prompt: str) -> int:
    filas = lista_func(cursor)
    if not filas:
        raise ValueError(f"No hay registros disponibles en {titulo}.")
    _mostrar_lista(filas, columnas, titulo)
    ids_validos = [str(f[col_id]) for f in filas]
    while True:
        valor = input(f"  {prompt}: ").strip()
        if valor in ids_validos:
            return int(valor)
        print(f"  Opcion invalida. Elija entre: {', '.join(ids_validos)}")


def _imprimir_cita(cita: dict):
    print()
    print(f"  {'ID Cita':<22}: {cita['id_cita']}")
    print(f"  {'Paciente':<22}: {cita['paciente']}")
    print(f"  {'Odontologo':<22}: {cita['odontologo']} ({cita['especialidad']})")
    print(f"  {'Tratamiento':<22}: {cita['tratamiento']} (${cita['precio']:,.0f})")
    print(f"  {'Fecha':<22}: {cita['fecha']}")
    print(f"  {'Hora':<22}: {cita['hora']}")
    print(f"  {'Estado':<22}: {cita['estado'].upper()}")
    print(f"  {'Observaciones':<22}: {cita['observaciones'] or '-'}")


#  CREAR

def crear_cita(usuario: dict):
    print("\n" + "-" * 50)
    print("  NUEVA CITA")
    print("-" * 50)

    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)
        if usuario["rol"] == "paciente":
            cursor.execute(
                "SELECT id_paciente, nombres, apellidos FROM pacientes WHERE id_usuario = %s",
                (usuario["id_usuario"],)
            )
            paciente_sesion = cursor.fetchone()
            if not paciente_sesion:
                print("\n  Error: no se encontro su registro de paciente. Contacte al administrador.")
                return
            id_paciente = paciente_sesion["id_paciente"]
            print(f"\n  Paciente: {paciente_sesion['nombres']} {paciente_sesion['apellidos']} (asignado automaticamente)")
        else:
            id_paciente = _seleccionar_id(
                cursor, _listar_pacientes, "id_paciente",
                ["id_paciente", "nombres", "apellidos", "documento"],
                "Pacientes disponibles", "Ingrese ID del paciente"
            )

        id_odontologo = _seleccionar_id(
            cursor, _listar_odontologos, "id_odontologo",
            ["id_odontologo", "nombres", "apellidos", "especialidad"],
            "Odontologos disponibles", "Ingrese ID del odontologo"
        )

        id_tratamiento = _seleccionar_id(
            cursor, _listar_tratamientos, "id_tratamiento",
            ["id_tratamiento", "nombre", "duracion", "precio"],
            "Tratamientos disponibles", "Ingrese ID del tratamiento"
        )

        fecha = pedir("  Fecha (AAAA-MM-DD): ", validar_fecha)
        hora  = pedir("  Hora  (HH:MM)     : ", validar_hora)

        print("  Estados disponibles: pendiente | confirmada | completada | cancelada")
        estado = pedir_opcion_menu(["pendiente", "confirmada", "completada", "cancelada"])

        obs_raw = input("  Observaciones (Enter para omitir): ").strip()
        observaciones = obs_raw if obs_raw else None

        sql = """
            INSERT INTO citas (id_paciente, id_odontologo, id_tratamiento, fecha, hora, estado, observaciones)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(sql, (id_paciente, id_odontologo, id_tratamiento,
                             fecha, hora, estado, observaciones))
        conn.commit()
        print(f"\n  Cita creada correctamente (ID: {cursor.lastrowid}).")

    except IntegrityError as e:
        if "uq_odontologo_fecha_hora" in str(e) or "Duplicate" in str(e):
            print("\n  Error: ese odontologo ya tiene una cita en esa fecha y hora.")
        else:
            print(f"\n  Error de integridad: {e}")
    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)

#  LEER

def listar_citas(usuario: dict):
    print("\n" + "-" * 50)
    print("  LISTADO DE CITAS")
    print("-" * 50)

    conn = cursor = None
    try:
        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Paciente solo ve sus propias citas
        if usuario["rol"] == "paciente":
            sql = """
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                WHERE  p.id_usuario = %s
                ORDER BY c.fecha, c.hora
            """
            cursor.execute(sql, (usuario["id_usuario"],))
        else:
            sql = """
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                ORDER BY c.fecha, c.hora
            """
            cursor.execute(sql)

        citas = cursor.fetchall()

        if not citas:
            print("  No hay citas registradas.\n")
            return

        print(f"\n  Total: {len(citas)}\n")
        for cita in citas:
            _imprimir_cita(cita)
            print("  " + "." * 48)

    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


def buscar_cita_por_id(usuario: dict):
    print("\n" + "-" * 50)
    print("  BUSCAR CITA POR ID")
    print("-" * 50)

    conn = cursor = None
    try:
        id_cita = pedir("  ID de la cita: ", lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        if usuario["rol"] == "paciente":
            sql = """
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                WHERE  c.id_cita = %s AND p.id_usuario = %s
            """
            cursor.execute(sql, (id_cita, usuario["id_usuario"]))
        else:
            sql = """
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                WHERE  c.id_cita = %s
            """
            cursor.execute(sql, (id_cita,))

        cita = cursor.fetchone()

        if cita:
            _imprimir_cita(cita)
        else:
            print(f"  No se encontro ninguna cita con ID {id_cita}.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


#  ACTUALIZAR

def actualizar_cita(usuario: dict):
    print("\n" + "-" * 50)
    print("  ACTUALIZAR CITA")
    print("-" * 50)

    conn = cursor = None
    try:
        id_cita = pedir("  ID de la cita a actualizar: ",
                        lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        if usuario["rol"] == "paciente":
            cursor.execute("""
                SELECT c.* FROM citas c
                JOIN pacientes p ON p.id_paciente = c.id_paciente
                WHERE c.id_cita = %s AND p.id_usuario = %s
            """, (id_cita, usuario["id_usuario"]))
        else:
            cursor.execute("SELECT * FROM citas WHERE id_cita = %s", (id_cita,))

        cita = cursor.fetchone()
        if not cita:
            print(f"  No existe ninguna cita con ID {id_cita}.")
            return

        print("\n  Deje el campo vacio para conservar el valor actual.\n")

        fecha_str = input(f"  Fecha actual [{cita['fecha']}] -> ").strip()
        nueva_fecha = validar_fecha(fecha_str) if fecha_str else cita["fecha"]

        hora_str = input(f"  Hora actual  [{cita['hora']}] -> ").strip()
        nueva_hora = validar_hora(hora_str) if hora_str else str(cita["hora"])

        print(f"  Estado actual: {cita['estado']}")
        print("  Opciones: pendiente | confirmada | completada | cancelada")
        estado_input = input("  Nuevo estado (Enter para conservar): ").strip()
        nuevo_estado = estado_input if estado_input in [
            "pendiente", "confirmada", "completada", "cancelada"
        ] else cita["estado"]

        obs_input = input(f"  Observaciones [{cita['observaciones'] or '-'}] -> ").strip()
        nuevas_obs = obs_input if obs_input else cita["observaciones"]

        cursor.execute("""
            UPDATE citas
            SET fecha = %s, hora = %s, estado = %s, observaciones = %s
            WHERE id_cita = %s
        """, (nueva_fecha, nueva_hora, nuevo_estado, nuevas_obs, id_cita))
        conn.commit()

        if cursor.rowcount > 0:
            print(f"\n  Cita ID {id_cita} actualizada correctamente.")
        else:
            print(f"\n  No se realizaron cambios.")

    except IntegrityError as e:
        if "Duplicate" in str(e):
            print("\n  Error: ese odontologo ya tiene una cita en esa fecha y hora.")
        else:
            print(f"\n  Error de integridad: {e}")
    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)


#  ELIMINAR

def eliminar_cita(usuario: dict):
    print("\n" + "-" * 50)
    print("  ELIMINAR CITA")
    print("-" * 50)

    conn = cursor = None
    try:
        id_cita = pedir("  ID de la cita a eliminar: ",
                        lambda v: validar_entero_positivo(v, "ID"))

        conn   = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Paciente solo puede eliminar sus propias citas
        if usuario["rol"] == "paciente":
            cursor.execute("""
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                WHERE  c.id_cita = %s AND p.id_usuario = %s
            """, (id_cita, usuario["id_usuario"]))
        else:
            cursor.execute("""
                SELECT c.id_cita,
                       CONCAT(p.nombres, ' ', p.apellidos) AS paciente,
                       CONCAT(o.nombres, ' ', o.apellidos) AS odontologo,
                       o.especialidad,
                       t.nombre AS tratamiento, t.precio,
                       c.fecha, c.hora, c.estado, c.observaciones
                FROM   citas c
                JOIN   pacientes    p ON p.id_paciente   = c.id_paciente
                JOIN   odontologos  o ON o.id_odontologo = c.id_odontologo
                JOIN   tratamientos t ON t.id_tratamiento = c.id_tratamiento
                WHERE  c.id_cita = %s
            """, (id_cita,))

        cita = cursor.fetchone()
        if not cita:
            print(f"  No existe ninguna cita con ID {id_cita}.")
            return

        print("\n  Cita encontrada:")
        _imprimir_cita(cita)

        confirmacion = input("\n  Confirma la eliminacion? (s/N): ").strip().lower()
        if confirmacion != "s":
            print("  Operacion cancelada.")
            return

        cursor.execute("DELETE FROM citas WHERE id_cita = %s", (id_cita,))
        conn.commit()
        print(f"\n  Cita ID {id_cita} eliminada correctamente.")

    except ValueError as e:
        print(f"\n  {e}")
    except Error as e:
        print(f"\n  [ERROR] {e}")
    finally:
        close_connection(conn, cursor)
