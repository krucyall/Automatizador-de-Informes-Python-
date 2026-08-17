# -*- coding: utf-8 -*-
"""
Genera el informe final en Word, agrupado por causa (RIT) y ordenado
cronológicamente (año-mes-día) dentro de cada causa.
"""

import datetime
from collections import defaultdict

from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def agrupar_por_causa(documentos):
    grupos = defaultdict(list)
    for doc in documentos:
        grupos[doc["rit"]].append(doc)

    for rit in grupos:
        grupos[rit].sort(key=lambda d: d["fecha"] or "")

    causas_ordenadas = sorted(
        grupos.items(),
        key=lambda item: max(d["fecha"] or "" for d in item[1]),
        reverse=True,
    )
    return causas_ordenadas


def crear_informe(documentos, ruta_salida):
    doc = Document()

    titulo = doc.add_heading("Informe de Causas", level=0)
    titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER

    subtitulo = doc.add_paragraph()
    subtitulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    n_causas = len({d["rit"] for d in documentos})
    run = subtitulo.add_run(
        f"Generado el {datetime.date.today().strftime('%d-%m-%Y')} · "
        f"{len(documentos)} documento(s) en {n_causas} causa(s)"
    )
    run.italic = True
    doc.add_page_break()

    causas = agrupar_por_causa(documentos)

    for idx, (rit, docs_causa) in enumerate(causas):
        primero = docs_causa[0]

        # Mueve el RUC al título junto al RIT
        rucs = {d["ruc"] for d in docs_causa if d["ruc"] != "No aplica / no encontrado"}
        texto_ruc = f" - RUC: {', '.join(rucs)}" if rucs else ""
        doc.add_heading(f"Causa RIT {rit}{texto_ruc}", level=1)

        info = doc.add_paragraph()
        info.add_run("Tribunal: ").bold = True
        info.add_run(f"{primero['tribunal']}\n")

        tabla = doc.add_table(rows=0, cols=3)
        tabla.style = "Light Grid Accent 1"

        encabezado = tabla.add_row().cells
        for celda, texto in zip(encabezado, ["Fecha", "Tipo de documento", "Trámite"]):
            celda.text = texto
            celda.paragraphs[0].runs[0].bold = True

        for d in docs_causa:
            fila = tabla.add_row().cells
            fila[0].text = d["fecha"] or "No identificada"
            fila[1].text = d["tipo_documento"]
            fila[2].text = d["tramite_archivo"]
            fila[0].width = Cm(2.5)
            fila[1].width = Cm(5)
            fila[2].width = Cm(8.5)

        doc.add_paragraph()

        for d in docs_causa:
            doc.add_heading(f"{d['fecha'] or 's/f'} — {d['tipo_documento']}", level=2)
            p = doc.add_paragraph(d["texto"])
            p.paragraph_format.space_after = Pt(12)

        if idx < len(causas) - 1:
            doc.add_page_break()

    doc.save(ruta_salida)
