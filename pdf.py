"""
Generación de reportes PDF desde datos de la base de datos
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from datetime import datetime
import os

from db import get_connection, close_connection


def _obtener_pacientes():
    """Obtiene lista de pacientes desde BD"""
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_paciente, nombres, apellidos, documento, 
                   telefono, alergias, fecha_registro
            FROM pacientes
            ORDER BY apellidos, nombres
        """)
        return cursor.fetchall()
    finally:
        close_connection(conn, cursor)


def _obtener_odontologos():
    """Obtiene lista de odontologos desde BD"""
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_odontologo, nombres, apellidos, especialidad, 
                   telefono
            FROM odontologos
            ORDER BY apellidos, nombres
        """)
        return cursor.fetchall()
    finally:
        close_connection(conn, cursor)


def _obtener_tratamientos():
    """Obtiene lista de tratamientos desde BD"""
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT id_tratamiento, nombre, descripcion, 
                   duracion, precio
            FROM tratamientos
            ORDER BY nombre
        """)
        return cursor.fetchall()
    finally:
        close_connection(conn, cursor)


def _obtener_citas():
    """Obtiene lista de citas con información completa desde BD"""
    conn = cursor = None
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT c.id_cita, 
                   CONCAT(p.nombres, ' ', p.apellidos) as paciente,
                   CONCAT(o.nombres, ' ', o.apellidos) as odontologo,
                   o.especialidad,
                   t.nombre as tratamiento,
                   c.fecha, c.hora, c.estado, 
                   c.observaciones, t.precio
            FROM citas c
            JOIN pacientes p ON c.id_paciente = p.id_paciente
            JOIN odontologos o ON c.id_odontologo = o.id_odontologo
            JOIN tratamientos t ON c.id_tratamiento = t.id_tratamiento
            ORDER BY c.fecha DESC, c.hora DESC
        """)
        return cursor.fetchall()
    finally:
        close_connection(conn, cursor)


def generar_pdf_pacientes(nombre_archivo="reporte_pacientes.pdf"):
    """Genera PDF con lista de pacientes"""
    try:
        pacientes = _obtener_pacientes()
        
        if not pacientes:
            print("⚠  No hay pacientes registrados.")
            return False

        # Crear documento
        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elements = []
        
        # Estilos
        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            'Titulo',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=30,
            alignment=1  # Center
        )
        
        # Título
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph(f"REPORTE DE PACIENTES", titulo_style))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Generado:</b> {fecha_reporte}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # Tabla de pacientes
        datos_tabla = [['ID', 'Nombres', 'Apellidos', 'Documento', 'Teléfono', 'Alergias']]
        for p in pacientes:
            datos_tabla.append([
                str(p['id_paciente']),
                p['nombres'],
                p['apellidos'],
                p['documento'],
                p['telefono'] or '-',
                p['alergias'][:30] + '...' if p['alergias'] and len(p['alergias']) > 30 else (p['alergias'] or '-')
            ])
        
        tabla = Table(datos_tabla, colWidths=[0.6*inch, 1.2*inch, 1.2*inch, 1*inch, 1*inch, 1.4*inch])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
        ]))
        elements.append(tabla)
        
        # Generar PDF
        doc.build(elements)
        print(f"✓ PDF generado exitosamente: {nombre_archivo}")
        return True
        
    except Exception as e:
        print(f"✗ Error al generar PDF de pacientes: {e}")
        return False


def generar_pdf_odontologos(nombre_archivo="reporte_odontologos.pdf"):
    """Genera PDF con lista de odontologos"""
    try:
        odontologos = _obtener_odontologos()
        
        if not odontologos:
            print("⚠  No hay odontologos registrados.")
            return False

        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            'Titulo',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=30,
            alignment=1
        )
        
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph(f"REPORTE DE ODONTOLOGOS", titulo_style))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Generado:</b> {fecha_reporte}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        datos_tabla = [['ID', 'Nombres', 'Apellidos', 'Especialidad', 'Teléfono']]
        for o in odontologos:
            datos_tabla.append([
                str(o['id_odontologo']),
                o['nombres'],
                o['apellidos'],
                o['especialidad'] or '-',
                o['telefono'] or '-'
            ])
        
        tabla = Table(datos_tabla, colWidths=[0.6*inch, 1.3*inch, 1.3*inch, 1.5*inch, 1.4*inch])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#13C14D")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.lightgreen),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
        ]))
        elements.append(tabla)
        
        doc.build(elements)
        print(f"✓ PDF generado exitosamente: {nombre_archivo}")
        return True
        
    except Exception as e:
        print(f"✗ Error al generar PDF de odontologos: {e}")
        return False


def generar_pdf_tratamientos(nombre_archivo="reporte_tratamientos.pdf"):
    """Genera PDF con lista de tratamientos"""
    try:
        tratamientos = _obtener_tratamientos()
        
        if not tratamientos:
            print("⚠  No hay tratamientos registrados.")
            return False

        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            'Titulo',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=30,
            alignment=1
        )
        
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph(f"REPORTE DE TRATAMIENTOS", titulo_style))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Generado:</b> {fecha_reporte}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        datos_tabla = [['ID', 'Nombre', 'Descripción', 'Duración (min)', 'Precio ($)']]
        for t in tratamientos:
            datos_tabla.append([
                str(t['id_tratamiento']),
                t['nombre'],
                t['descripcion'][:30] + '...' if t['descripcion'] and len(t['descripcion']) > 30 else (t['descripcion'] or '-'),
                str(t['duracion']) if t['duracion'] else '-',
                f"{t['precio']:,.0f}" if t['precio'] else '-'
            ])
        
        tabla = Table(datos_tabla, colWidths=[0.5*inch, 1.2*inch, 1.8*inch, 1.2*inch, 1.3*inch])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cc6600')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffe6cc')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
        ]))
        elements.append(tabla)
        
        doc.build(elements)
        print(f"✓ PDF generado exitosamente: {nombre_archivo}")
        return True
        
    except Exception as e:
        print(f"✗ Error al generar PDF de tratamientos: {e}")
        return False


def generar_pdf_citas(nombre_archivo="reporte_citas.pdf"):
    """Genera PDF con lista de citas"""
    try:
        citas = _obtener_citas()
        
        if not citas:
            print("⚠  No hay citas registradas.")
            return False

        doc = SimpleDocTemplate(nombre_archivo, pagesize=A4)
        elements = []
        
        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            'Titulo',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#cc0000'),
            spaceAfter=30,
            alignment=1
        )
        
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph(f"REPORTE DE CITAS", titulo_style))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Generado:</b> {fecha_reporte}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        datos_tabla = [['ID', 'Paciente', 'Odontólogo', 'Especialidad', 'Tratamiento', 'Fecha', 'Hora', 'Estado']]
        for c in citas:
            datos_tabla.append([
                str(c['id_cita']),
                c['paciente'],
                c['odontologo'],
                c['especialidad'] or '-',
                c['tratamiento'],
                str(c['fecha']),
                str(c['hora']),
                c['estado'].upper()
            ])
        
        tabla = Table(datos_tabla, colWidths=[0.5*inch, 1.1*inch, 1.1*inch, 0.9*inch, 1*inch, 0.8*inch, 0.7*inch, 0.9*inch])
        tabla.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cc0000')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ffe0e0')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
        ]))
        elements.append(tabla)
        
        doc.build(elements)
        print(f"✓ PDF generado exitosamente: {nombre_archivo}")
        return True
        
    except Exception as e:
        print(f"✗ Error al generar PDF de citas: {e}")
        return False


def generar_pdf_completo(nombre_archivo="reporte_completo_mediconnect.pdf"):
    """Genera PDF con todos los reportes en un solo archivo"""
    try:
        pacientes = _obtener_pacientes()
        odontologos = _obtener_odontologos()
        tratamientos = _obtener_tratamientos()
        citas = _obtener_citas()
        
        if not any([pacientes, odontologos, tratamientos, citas]):
            print("⚠  No hay datos para generar el reporte.")
            return False

        doc = SimpleDocTemplate(nombre_archivo, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        titulo_style = ParagraphStyle(
            'Titulo',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=30,
            alignment=1
        )
        subtitulo_style = ParagraphStyle(
            'Subtitulo',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=15,
            spaceBefore=20
        )
        
        fecha_reporte = datetime.now().strftime("%d/%m/%Y %H:%M")
        elements.append(Paragraph("REPORTE GENERAL MEDICONNECT", titulo_style))
        elements.append(Spacer(1, 0.2*inch))
        elements.append(Paragraph(f"<b>Generado:</b> {fecha_reporte}", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))
        
        # PACIENTES
        if pacientes:
            elements.append(Paragraph("PACIENTES", subtitulo_style))
            datos_tabla = [['a', 'b', 'c', 'd', 'e']]
            for p in pacientes[:10]:  # Primeros 10 para no saturar
                datos_tabla.append([
                    str(p['id_paciente']),
                    p['nombres'],
                    p['apellidos'],
                    p['documento'],
                    p['telefono'] or '-'
                ])
            
            tabla = Table(datos_tabla, colWidths=[0.6*inch, 1.3*inch, 1.3*inch, 1.2*inch, 1.2*inch])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            elements.append(tabla)
            if len(pacientes) > 10:
                elements.append(Paragraph(f"<i>(Se muestran los primeros 10 de {len(pacientes)} pacientes)</i>", styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        # ODONTOLOGOS
        if odontologos:
            elements.append(Paragraph("ODONTOLOGOS", subtitulo_style))
            datos_tabla = [['ID', 'Nombres', 'Apellidos', 'Especialidad']]
            for o in odontologos[:10]:
                datos_tabla.append([
                    str(o['id_odontologo']),
                    o['nombres'],
                    o['apellidos'],
                    o['especialidad'] or '-'
                ])
            
            tabla = Table(datos_tabla, colWidths=[0.6*inch, 1.4*inch, 1.4*inch, 2*inch])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#009933')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            elements.append(tabla)
            if len(odontologos) > 10:
                elements.append(Paragraph(f"<i>(Se muestran los primeros 10 de {len(odontologos)} odontologos)</i>", styles['Normal']))
            elements.append(Spacer(1, 0.2*inch))
        
        # TRATAMIENTOS
        if tratamientos:
            elements.append(Paragraph("TRATAMIENTOS", subtitulo_style))
            datos_tabla = [['ID', 'Nombre', 'Duración (min)', 'Precio ($)']]
            for t in tratamientos[:10]:
                datos_tabla.append([
                    str(t['id_tratamiento']),
                    t['nombre'],
                    str(t['duracion']) if t['duracion'] else '-',
                    f"{t['precio']:,.0f}" if t['precio'] else '-'
                ])
            
            tabla = Table(datos_tabla, colWidths=[0.6*inch, 2*inch, 1.2*inch, 1.6*inch])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cc6600')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            elements.append(tabla)
            if len(tratamientos) > 10:
                elements.append(Paragraph(f"<i>(Se muestran los primeros 10 de {len(tratamientos)} tratamientos)</i>", styles['Normal']))
            
            # Nueva página para citas si hay muchas
            if citas:
                elements.append(PageBreak())
        
        # CITAS
        if citas:
            elements.append(Paragraph("CITAS", subtitulo_style))
            datos_tabla = [['ID', 'Paciente', 'Odontólogo', 'Tratamiento', 'Fecha', 'Hora', 'Estado']]
            for c in citas[:15]:
                datos_tabla.append([
                    str(c['id_cita']),
                    c['paciente'][:15],
                    c['odontologo'][:15],
                    c['tratamiento'][:15],
                    str(c['fecha']),
                    str(c['hora']),
                    c['estado'].upper()
                ])
            
            tabla = Table(datos_tabla, colWidths=[0.5*inch, 1.2*inch, 1.2*inch, 1.2*inch, 0.9*inch, 0.7*inch, 0.9*inch])
            tabla.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#cc0000')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTSIZE', (0, 0), (-1, -1), 7),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            elements.append(tabla)
            if len(citas) > 15:
                elements.append(Paragraph(f"<i>(Se muestran las primeras 15 de {len(citas)} citas)</i>", styles['Normal']))
        
        doc.build(elements)
        print(f"✓ PDF completo generado exitosamente: {nombre_archivo}")
        return True
        
    except Exception as e:
        print(f"✗ Error al generar PDF completo: {e}")
        return False
