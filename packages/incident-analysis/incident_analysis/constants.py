"""Valores permitidos y reglas, tal como los define el company-BRIEFING de Brasaland.

Si el BRIEFING cambia (una sede nueva, otra categoría), se cambia AQUÍ y en ningún
otro sitio.
"""

from __future__ import annotations

from dataclasses import dataclass

COMPANY_NAME = "Brasaland"

# Sedes: COL-01 a COL-10 y FLA-01 a FLA-04 (14 en total).
VALID_LOCATIONS = frozenset(
    [f"COL-{n:02d}" for n in range(1, 11)] + [f"FLA-{n:02d}" for n in range(1, 5)]
)

# El orden de estas tuplas es el orden en el que se muestran los resultados.
CATEGORIES = (
    "CUSTOMER_COMPLAINT",
    "EQUIPMENT",
    "SUPPLY",
    "FOOD_QUALITY",
    "STAFF",
)
STATUSES = ("OPEN", "CLOSED", "DISCARDED")

SCORE_MIN = 1
SCORE_MAX = 5
SCORE_LABELS = {
    1: "Very dissatisfied",
    2: "Dissatisfied",
    3: "Neutral",
    4: "Satisfied",
    5: "Very satisfied",
}

DESCRIPTION_MIN_CHARS = 5

# Columnas que el análisis necesita. `customer_id` es opcional en el BRIEFING y no
# se usa, así que su ausencia no impide analizar el archivo.
REQUIRED_COLUMNS = (
    "incident_id",
    "date",
    "location_id",
    "category",
    "description",
    "status",
    "satisfaction_score",
    "reporter_id",
)

# Cuántos registros inválidos se guardan como ejemplo (línea + problema).
MAX_INVALID_EXAMPLES = 20


@dataclass(frozen=True)
class Rule:
    key: str          # identificador estable (sale en el JSON y en el CSV exportado)
    console_label: str  # texto de la consola (igual que la salida esperada del BRIEFING)
    description: str  # explicación en español para la interfaz
    in_briefing_output: bool  # True: se muestra siempre en consola, aunque valga 0


# Las cuatro primeras son las que aparecen en la salida esperada del BRIEFING.
# Las demás también son reglas del BRIEFING o del enunciado del ejercicio; en consola
# solo se muestran si ocurren (en el CSV exportado y en el JSON salen siempre).
RULES = (
    Rule("missing_location_id", "Missing location_id",
         "Falta location_id o no es una de las 14 sedes válidas", True),
    Rule("invalid_category", "Invalid or missing category",
         "Categoría vacía o fuera de las 5 categorías válidas", True),
    Rule("empty_description", "Empty description",
         "Descripción vacía o de menos de 5 caracteres", True),
    Rule("closed_no_score", "Closed case, no score",
         "Caso CLOSED sin puntaje de satisfacción", True),
    Rule("score_out_of_range", "Score out of range (1-5)",
         "Puntaje de satisfacción que no es un entero entre 1 y 5", False),
    Rule("missing_reporter_id", "Missing reporter_id",
         "Falta reporter_id", False),
    Rule("invalid_status", "Invalid or missing status",
         "Estado vacío o distinto de OPEN, CLOSED o DISCARDED", False),
    Rule("missing_incident_id", "Missing incident_id",
         "Falta incident_id", False),
    Rule("missing_date", "Missing date",
         "Falta date", False),
)
RULE_KEYS = tuple(r.key for r in RULES)
RULES_BY_KEY = {r.key: r for r in RULES}
