# -*- coding: utf-8 -*-
"""
Extracción de datos desde los PDF de notificaciones judiciales.

Combina dos fuentes:
- El NOMBRE del archivo, que ya trae fecha, tribunal, RIT y tipo de
  trámite en un formato fijo (así es como el Poder Judicial nombra
  las notificaciones descargadas).
- El CONTENIDO del PDF, del que se extrae el RUC (cuando aplica), el
  texto de la resolución (limpio de membrete y pie de página), y el
  tipo de documento (clasificado por palabras clave).
"""

import re
import pdfplumber

from config import (
    TIPOS_TRIBUNAL,
    CLASIFICADORES,
    TIPO_POR_DEFECTO,
    LINEAS_A_IGNORAR,
)

MESES = (
    "enero|febrero|marzo|abril|mayo|junio|julio|agosto|"
    "septiembre|octubre|noviembre|diciembre"
)

# Nombre de archivo esperado, ej:
# "_2026-07-23__4__JF_Stgo__C-4768-2026_Por_contestada_demanda.pdf"
PATRON_NOMBRE_1 = re.compile(
    r"^_?(?P<fecha>\d{4}-\d{2}-\d{2})_+"
    r"(?:(?P<num_juzgado>\d+)_+)?"
    r"(?P<tribunal>[A-Za-z]+)_Stgo_+"
    r"(?P<rit>[A-Za-z]?-?\d+-\d{4})_*"
    r"(?P<descripcion>.+?)\.pdf$",
    re.IGNORECASE,
)

PATRON_NOMBRE_2 = re.compile(
    r"^\((?P<fecha>\d{4}-\d{2}-\d{2})\)\s*"
    r"(?:(?P<num_juzgado>\d+)°?\s+)?"
    r"(?P<tribunal>[A-Za-z]+)\s+Stgo\.?\s+"
    r"(?P<rit>[A-Za-z]?-?\d+-\d{4})\s+"
    r"(?P<descripcion>.+?)(?:\.pdf)?$",
    re.IGNORECASE,
)

# Ancla el inicio del cuerpo real del documento, ej: "Santiago, 23 de julio de..."
PATRON_FECHA_CUERPO = re.compile(
    rf"Santiago,\s+[\wáéíóúñ]+(?:\s+[\wáéíóúñ]+)*\s+de\s+(?:{MESES})\s+de\s+[\wáéíóúñ]+",
    re.IGNORECASE,
)

PATRON_RUC = re.compile(r"RUC\s*:?\s*N?°?\s*([\d][\d\-\s]*\d)")


def extraer_texto_pdf(ruta_pdf):
    texto_completo = ""
    with pdfplumber.open(ruta_pdf) as pdf:
        for pagina in pdf.pages:
            texto_completo += (pagina.extract_text() or "") + "\n"
    return texto_completo

def parsear_nombre_archivo(nombre_archivo):
    # Intenta con el patrón original y si falla, con el nuevo
    m = PATRON_NOMBRE_1.match(nombre_archivo)
    if not m:
        m = PATRON_NOMBRE_2.match(nombre_archivo)

    if not m:
        return {
            "fecha": None,
            "num_juzgado": None,
            "tribunal": None,
            "rit": None,
            "descripcion": nombre_archivo.rsplit(".", 1)[0].replace("_", " ").strip(),
        }

    datos = m.groupdict()
    descripcion = datos["descripcion"].replace("_", " ").strip(" _")
    descripcion = re.sub(r"\s+", " ", descripcion)
    descripcion = re.sub(r"^[A-Z]\s+(?=\S)", "", descripcion)
    datos["descripcion"] = descripcion
    datos["rit"] = datos["rit"].replace(" ", "")
    return datos

def nombre_tribunal(codigo, num_juzgado):
    if not codigo:
        return "No identificado"
    base = TIPOS_TRIBUNAL.get(codigo.upper(), codigo)
    if num_juzgado:
        return f"{num_juzgado}° {base} de Santiago"
    return f"{base} de Santiago"


def extraer_cuerpo(texto):
    m = PATRON_FECHA_CUERPO.search(texto)
    cuerpo = texto[m.start():] if m else texto

    lineas = []
    for linea in cuerpo.split("\n"):
        linea_limpia = linea.strip()
        linea_lower = linea_limpia.lower()


        if any(frag in linea_lower for frag in LINEAS_A_IGNORAR):
            continue
        if re.match(r"^[A-Z]{8,14}$", linea_limpia):
            continue

        if linea_limpia: # Evita agregar líneas completamente en blanco
            lineas.append(linea_limpia)

    return "\n".join(lineas).strip()


def extraer_ruc(texto):
    m = PATRON_RUC.search(texto)
    if not m:
        return "No aplica / no encontrado"
    return re.sub(r"\s+", " ", m.group(1)).strip(" -")

def clasificar_documento(texto):
    for nombre_tipo, patrones in CLASIFICADORES:
        patron = "|".join(patrones)
        if re.search(patron, texto, re.IGNORECASE | re.DOTALL):
            return nombre_tipo
    return TIPO_POR_DEFECTO

def extraer_datos_documento(ruta_pdf, nombre_archivo):
    meta = parsear_nombre_archivo(nombre_archivo)
    texto_completo = extraer_texto_pdf(ruta_pdf)
    cuerpo = extraer_cuerpo(texto_completo)

    # Asegúrate de que este return tenga 4 espacios a la izquierda
    return {
        "archivo": nombre_archivo,
        "fecha": meta["fecha"],
        "tribunal": nombre_tribunal(meta["tribunal"], meta["num_juzgado"]),
        "rit": meta["rit"] or "No identificado",
        "tramite_archivo": meta["descripcion"],
        "ruc": extraer_ruc(texto_completo),
        "tipo_documento": clasificar_documento(cuerpo),
        "texto": cuerpo,
    }
