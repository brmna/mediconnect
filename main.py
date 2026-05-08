import os
import sys

sys.path.insert(0, os.path.dirname(__file__))

from auth import login
from crud_citas import (
    crear_cita, listar_citas, buscar_cita_por_id,
    actualizar_cita, eliminar_cita
)
from crud_pacientes import (
    crear_paciente, listar_pacientes, buscar_paciente,
    actualizar_paciente, eliminar_paciente
)
from crud_personal import (
    crear_personal, listar_personal, actualizar_personal,
    eliminar_personal
)
from pdf import (
    generar_pdf_pacientes, generar_pdf_odontologos,
    generar_pdf_tratamientos, generar_pdf_citas,
    generar_pdf_completo
)

def limpiar_pantalla():
    os.system("cls" if os.name == "nt" else "clear")


def encabezado(titulo: str):
    print("\n" + "═" * 50)
    print(f"  {titulo}")
    print("═" * 50)


def pausar():
    input("\n  Presione Enter para continuar...")

#  MENÚS

def menu_citas(usuario: dict):
    """Sub-menú CRUD de Citas (disponible para todos los roles)."""
    while True:
        limpiar_pantalla()
        encabezado("GESTIÓN DE CITAS")
        print("  [1] Crear nueva cita")
        print("  [2] Listar todas las citas")
        print("  [3] Buscar cita por ID")
        print("  [4] Actualizar cita")
        print("  [5] Eliminar cita")
        print("  [0] Volver al menú principal")
        print()

        opcion = input("  Seleccione: ").strip()
        limpiar_pantalla()

        if   opcion == "1": crear_cita(usuario);          pausar()
        elif opcion == "2": listar_citas(usuario);        pausar()
        elif opcion == "3": buscar_cita_por_id(usuario);  pausar()
        elif opcion == "4": actualizar_cita(usuario);     pausar()
        elif opcion == "5": eliminar_cita(usuario);       pausar()
        elif opcion == "0": break
        else:
            print("  ⚠  Opción no válida.")
            pausar()


def menu_pacientes(usuario: dict):
    """Sub-menú CRUD de Pacientes (solo admin)."""
    while True:
        limpiar_pantalla()
        encabezado("GESTIÓN DE PACIENTES  [Admin]")
        print("  [1] Registrar nuevo paciente")
        print("  [2] Listar pacientes")
        print("  [3] Buscar paciente")
        print("  [4] Actualizar paciente")
        print("  [5] Eliminar paciente")
        print("  [0] Volver al menú principal")
        print()

        opcion = input("  Seleccione: ").strip()
        limpiar_pantalla()

        if   opcion == "1": crear_paciente(usuario);     pausar()
        elif opcion == "2": listar_pacientes(usuario);   pausar()
        elif opcion == "3": buscar_paciente(usuario);    pausar()
        elif opcion == "4": actualizar_paciente(usuario);pausar()
        elif opcion == "5": eliminar_paciente(usuario);  pausar()
        elif opcion == "0": break
        else:
            print("  ⚠  Opción no válida.")
            pausar()

def menu_personal(usuario: dict):
    """Sub-menú CRUD de Personal (solo admin)."""
    while True:
        limpiar_pantalla()
        encabezado("GESTIÓN DEL PERSONAL [Admin]")
        print("  [1] Crear nuevo personal")
        print("  [2] Listar todo el personal")
        print("  [3] Buscar personal por ID")
        print("  [4] Actualizar personal")
        print("  [5] Eliminar personal")
        print("  [0] Volver al menú principal")
        print()

        opcion = input("  Seleccione: ").strip()
        limpiar_pantalla()

        if   opcion == "1": crear_personal(usuario);          pausar()
        elif opcion == "2": listar_personal(usuario);        pausar()
        elif opcion == "3": actualizar_personal(usuario);     pausar()
        elif opcion == "4": eliminar_personal(usuario);       pausar()
        elif opcion == "0": break
        else:
            print("  ⚠  Opción no válida.")
            pausar()


def menu_reportes(usuario: dict):
    """Sub-menú de Reportes en PDF (solo admin)."""
    while True:
        limpiar_pantalla()
        encabezado("GENERACIÓN DE REPORTES [Admin]")
        print("  [1] Reporte de Pacientes")
        print("  [2] Reporte de Odontologos")
        print("  [3] Reporte de Tratamientos")
        print("  [4] Reporte de Citas")
        print("  [5] Reporte Completo")
        print("  [0] Volver al menú principal")
        print()

        opcion = input("  Seleccione: ").strip()
        limpiar_pantalla()

        if opcion == "1":
            generar_pdf_pacientes()
            pausar()
        elif opcion == "2":
            generar_pdf_odontologos()
            pausar()
        elif opcion == "3":
            generar_pdf_tratamientos()
            pausar()
        elif opcion == "4":
            generar_pdf_citas()
            pausar()
        elif opcion == "5":
            generar_pdf_completo()
            pausar()
        elif opcion == "0":
            break
        else:
            print("  ⚠  Opción no válida.")
            pausar()



def menu_principal(usuario: dict):
    """Menú principal adaptado al rol del usuario."""
    while True:
        limpiar_pantalla()
        rol = usuario["rol"]
        encabezado(f"MENÚ PRINCIPAL  |  {usuario['email']}  [{rol.upper()}]")

        opciones_validas = []

        print("  [1] Gestión de Citas  (CRUD completo)")
        opciones_validas.append("1")

        if rol == "admin":
            print("  [2] Gestión de Pacientes  (CRUD completo)")
            opciones_validas.append("2")
            print("  [3] Gestión del Personal  (CRUD completo)")
            opciones_validas.append("3")
            print("  [4] Generación de Reportes  (PDF)")
            opciones_validas.append("4")

        print("  [0] Cerrar sesión")
        opciones_validas.append("0")
        print()

        opcion = input("  Seleccione: ").strip()

        if opcion == "1":
            menu_citas(usuario)
        elif opcion == "2" and rol == "admin":
            menu_pacientes(usuario)
        elif opcion == "3" and rol == "admin":
            menu_personal(usuario)
        elif opcion == "4" and rol == "admin":
            menu_reportes(usuario)
        elif opcion == "0":
            print("\n  Sesión cerrada. ¡Hasta luego!\n")
            break
        else:
            limpiar_pantalla()
            print("  ⚠  Opción no válida.")
            pausar()


#  INICIO

def main():
    limpiar_pantalla()
    print("""
  ╔══════════════════════════════════════════════╗
  ║          M E D I C O N N E C T               ║
  ║   Sistema de gestión de citas odontológicas  ║
  ╚══════════════════════════════════════════════╝
    """)

    usuario = login()

    if usuario is None:
        sys.exit(1)

    menu_principal(usuario)


if __name__ == "__main__":
    main()
