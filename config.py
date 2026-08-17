# -*- coding: utf-8 -*-
"""
Configuración editable del Generador de Informes Judiciales.

Aquí se ajustan tres cosas:

1. TIPOS_TRIBUNAL — qué significa cada código de tribunal que aparece
   en el NOMBRE del archivo (ej. "JLT" -> "Juzgado de Letras del Trabajo").
   Si aparece un código nuevo que no está en esta lista, agrégalo aquí.

2. CLASIFICADORES — reglas para identificar el TIPO de cada resolución
   (sentencia, téngase presente, notificación de audiencia, etc.).
   Se evalúan en orden: la primera regla cuyo texto coincida gana.
   Cada regla es (nombre_para_el_informe, [palabras o frases a buscar]).
   Puedes agregar nuevas reglas o nuevas frases a una regla existente.

3. LINEAS_A_IGNORAR — fragmentos de texto que se eliminan del cuerpo
   del documento por ser membrete, pie de página legal o firma
   electrónica (no aportan información al informe).
"""

TIPOS_TRIBUNAL = {
    "JLT": "Juzgado de Letras del Trabajo",
    "JF": "Juzgado de Familia",
    "JG": "Juzgado de Garantía",
    "JC": "Juzgado Civil",
    "JPL": "Juzgado de Policía Local",
    "TOP": "Tribunal Oral en lo Penal",
    "ICA": "Corte de Apelaciones",
    "CS": "Corte Suprema",
    "JCLP": "Juzgado de Cobranza Laboral y Previsional",
}

CLASIFICADORES = [
    ("Resolución sobre recurso", [
        "recurso de nulidad", "recurso de apelaci", "recurso de queja",
        "recurso de protecci",
    ]),
    ("Resolución que admite a tramitación", [
        "se admite a tramitación", "admite a tramitacion",
    ]),
    ("Notificación de audiencia", [
        "se fija audiencia", "audiencia virtual",
        "link.*audiencia", "programada.*audiencia",
    ]),
    ("Providencia (Como se pide)", [
        "como se pide",
    ]),
    ("Téngase presente / Trámite", [
        "téngase presente", "tengase presente",
    ]),
    ("Sentencia / Resolución de fondo", [
        "vistos:.*se declara", "se declara.*vistos:",
    ]),
]

# Si ninguna regla de CLASIFICADORES coincide, se usa este nombre genérico.
TIPO_POR_DEFECTO = "Resolución judicial"

LINEAS_A_IGNORAR = [
    "código:",
    "firma electrónica",
    "verificadoc.pjud.cl",
    "a contar de las 23:00",
    "horario de invierno",
    "región de magallanes",
    "más información consulte",
    "isla de pascua",
    "este documento tiene",
    "estedocumentotienefirmaelectrónica",
    "proveyó don",
    "proveyó doña",
    "resolvió don",
    "resolvió magistrado",
    "pronunciado por",
    "en santiago, a",
    "en santiago a",
    "con esta fecha notifiqué",
    "pedro montt",
    "avda. general mackenna",
    "ruc:",
    "rit:",
    "ruc n°",
    "rit n°",
]
