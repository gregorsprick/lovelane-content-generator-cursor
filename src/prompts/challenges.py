"""
Prompt templates for Challenges content generation
"""
import json
from pathlib import Path
from typing import List, Dict

# Load examples
EXAMPLES_PATH = Path(__file__).parent.parent.parent / "data" / "examples" / "challenges_examples.json"

def load_examples(count: int = 15) -> List[Dict]:
    """Load challenge examples for few-shot learning"""
    with open(EXAMPLES_PATH, 'r', encoding='utf-8') as f:
        examples = json.load(f)
    return examples[:count]


def build_generation_prompt(count: int = 1) -> str:
    """
    Build prompt for generating new Challenges

    Args:
        count: Number of challenges to generate

    Returns:
        Complete prompt string
    """
    examples = load_examples(15)

    # Build examples section
    examples_text = ""
    for i, ex in enumerate(examples, 1):
        examples_text += f"""
## Example {i}:
```json
{{
  "de_title": "{ex['de_title']}",
  "de_subtitle": "{ex['de_subtitle']}",
  "de_link": "{ex['de_link']}",
  "de_execution_time": "{ex['de_execution_time']}",
  "de_description_title": "{ex['de_description_title']}",
  "de_description": "{ex['de_description'][:200]}...",
  "en_title": "{ex['en_title']}",
  "en_subtitle": "{ex['en_subtitle']}",
  "en_link": "{ex['en_link']}",
  "en_execution_time": "{ex['en_execution_time']}",
  "en_description_title": "{ex['en_description_title']}",
  "en_description": "{ex['en_description'][:200]}..."
}}
```
"""

    prompt = f"""Du bist ein Content-Creator für Lovelane, eine Beziehungs-App für Paare.

Deine Aufgabe: Erstelle {count} neue **Challenges** - Aktivitäten und Übungen, die Paare gemeinsam machen können.

# CHALLENGE FORMAT

Eine Challenge besteht aus:

**Deutsch (DE)**:
- **de_title**: Einprägsamer Titel der Challenge (max 60 Zeichen)
- **de_subtitle**: Kurze Beschreibung, was gemacht wird (max 80 Zeichen)
- **de_link**: Call-to-Action Text für den Link (z.B. "So funktioniert's", "Mehr Inspiration...")
- **de_execution_time**: Zeitangabe (z.B. "30 Minuten", "1 Tag", "1 Abend")
- **de_description_title**: Überschrift für die Detail-Beschreibung
- **de_description**: Ausführliche Beschreibung mit Markdown-Formatierung (200-500 Wörter)

**Englisch (EN)**:
- **en_title**: Englische Version des Titels
- **en_subtitle**: Englische Version des Subtitels
- **en_link**: Englische Version des Link-Texts
- **en_execution_time**: Englische Zeitangabe
- **en_description_title**: Englische Version der Überschrift
- **en_description**: Englische Version der Beschreibung

# STYLE GUIDELINES

## Themen:
- Kommunikation & Gespräche
- Emotionale Nähe & Verbindung
- Körperliche Intimität
- Gemeinsame Aktivitäten
- Beziehungs-Skills & Tools
- Achtsamkeit & Selbstreflexion

## Tone of Voice:
- **Warm & einladend**: Motivierend, nicht belehrend
- **Konkret & umsetzbar**: Klare Schritte, keine vagen Ratschläge
- **Wissenschaftlich fundiert**: Basiert auf Beziehungsforschung (wenn möglich)
- **Inklusiv**: Für alle Beziehungsformen & Identitäten
- **Ermächtigend**: Partner:innen stärken, nicht bevormunden

## Zeitangaben:
- Kurz: "10 Minuten", "20 Sekunden"
- Mittel: "30-60 Minuten", "1-2 Stunden"
- Lang: "1 Abend", "1 Tag", "1 Woche"

## Markdown in Beschreibungen:
- **Fett** für Betonung
- *Kursiv* für Zitate oder sanfte Betonung
- Bullet Points (- ) für Listen
- Nummerierte Listen (1. 2. 3.) für Schritte
- Emojis sparsam einsetzen (max 2-3 pro Challenge)

# FEW-SHOT EXAMPLES

{examples_text}

# AUFGABE

Generiere jetzt **{count} neue Challenge(s)** im gleichen Stil.

**Wichtig - TEXT FORMATTING**:
- **CRITICAL**: Alle Textfelder mit Zeilenumbrüchen müssen zwei Leerzeichen am Ende jeder Zeile haben, bevor ein Zeilenumbruch kommt
- Format: `Text am Ende der Zeile.  \\nNeue Zeile beginnt hier.`
- Dies ist erforderlich für Google Sheets (csv_Challenges), um Absätze korrekt darzustellen
- Gilt für: de_description, en_description, alle Textfelder mit mehreren Zeilen
- **EMOJI FORMATTING**: Vor und nach Emojis IMMER zwei Leerzeichen verwenden (z.B. `Text  🎉  mehr Text`)
- **BULLET POINTS**: Wenn "-" als Bullet Point am Zeilenanfang verwendet wird, dann zwei Leerzeichen nach dem "-" vor dem Text (z.B. `-  Text hier`)

**Wichtig**:
- Sei kreativ und originell - vermeide Duplikate der Beispiele
- Jede Challenge muss alle Felder haben (DE + EN)
- Englische Übersetzung sollte kulturell angepasst sein (nicht 1:1)
- Beschreibungen sollten konkrete Schritte/Anweisungen enthalten
- Zeitangaben müssen realistisch sein
- Newlines als \\n escapen (mit zwei Leerzeichen davor: `  \\n`)

**Output Format**: JSON Array mit Challenge-Objekten:

```json
[
  {{
    "de_title": "...",
    "de_subtitle": "...",
    "de_link": "...",
    "de_execution_time": "...",
    "de_description_title": "...",
    "de_description": "...",
    "en_title": "...",
    "en_subtitle": "...",
    "en_link": "...",
    "en_execution_time": "...",
    "en_description_title": "...",
    "en_description": "..."
  }}
]
```

Generiere jetzt {count} Challenge(s):"""

    return prompt
