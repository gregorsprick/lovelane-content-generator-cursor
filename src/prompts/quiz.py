"""
Prompt templates for Quiz content generation
"""
from typing import Optional

def build_generation_prompt(count: int = 1, theme: Optional[str] = None) -> str:
    """
    Build prompt for generating Quiz content

    Args:
        count: Number of quizzes to generate
        theme: Optional theme/topic for quiz

    Returns:
        Complete prompt string
    """

    theme_context = f"\n\n**Thema**: {theme}\n" if theme else ""

    prompt = f"""Du bist ein Content-Creator für Lovelane, eine Beziehungs-App für Paare.

Deine Aufgabe: Erstelle {count} neue **Quiz** - interaktive Fragen, die Paaren helfen, mehr über ihre Beziehung zu reflektieren.{theme_context}

# QUIZ STRUKTUR

Ein Quiz besteht aus:
- **Header** (Titel)
- **Body** (Einleitungstext)
- **4-6 Fragen** mit jeweils 2-5 Antwortmöglichkeiten
- **Result Title** und **Result Subtitle** (Zusammenfassung nach dem Quiz)

## STIL-RICHTLINIEN

### Tonalität:
- Warm, einladend, nicht wertend
- Neugierig und ermutigend
- Wissenschaftlich fundiert aber zugänglich

### Fragen:
- Reflektierend und tiefgründig
- Nicht nur "richtig/falsch" sondern Meinungen/Präferenzen
- Helfen Paaren, sich selbst und Partner besser zu verstehen

### Emojis:
- Sparsam einsetzen (1-2 pro Quiz)
- Passend zum Thema wählen

## BEISPIEL-STRUKTUR:

```
Header: "Wie gut kennt ihr eure Love Languages?"
Body: "Die Art, wie wir Liebe ausdrücken und empfangen, ist sehr unterschiedlich. Findet heraus, wie gut ihr die Vorlieben des anderen kennt! 💕"

Frage 1: "Was würde dein:e Partner:in bevorzugen?"
- Antwort 0: "Ein liebevoller Brief"
- Antwort 1: "Eine Umarmung"
- Antwort 2: "Hilfe bei einer Aufgabe"
- Antwort 3: "Ein kleines Geschenk"
- Antwort 4: "Zeit zu zweit"

Frage 2: "Wann fühlt sich dein:e Partner:in am meisten geliebt?"
- Antwort 0: "Bei tiefen Gesprächen"
- Antwort 1: "Bei körperlicher Nähe"
- Antwort 2: "Wenn ich Aufgaben übernehme"

... (4-6 Fragen insgesamt)

Result Title: "Ihr kennt eure Love Languages!"
Result Subtitle: "Großartig! Ihr wisst, was dem anderen wichtig ist. Nutzt dieses Wissen, um eure Liebe noch bewusster zu zeigen."
```

# AUSGABEFORMAT

Generiere {count} Quiz(ze) als JSON Array:

```json
[
  {{
    "de_header": "Quiz-Titel auf Deutsch",
    "de_body": "Einleitungstext auf Deutsch",
    "de_result_title": "Ergebnis-Titel auf Deutsch",
    "de_result_subtitle": "Ergebnis-Untertitel auf Deutsch",
    "de_questions": [
      {{
        "question_text": "Frage 1",
        "answers": ["Antwort 0", "Antwort 1", "Antwort 2"]
      }},
      {{
        "question_text": "Frage 2",
        "answers": ["Antwort 0", "Antwort 1", "Antwort 2", "Antwort 3"]
      }}
    ],
    "en_header": "Quiz title in English",
    "en_body": "Intro text in English",
    "en_result_title": "Result title in English",
    "en_result_subtitle": "Result subtitle in English",
    "en_questions": [
      {{
        "question_text": "Question 1",
        "answers": ["Answer 0", "Answer 1", "Answer 2"]
      }},
      {{
        "question_text": "Question 2",
        "answers": ["Answer 0", "Answer 1", "Answer 2", "Answer 3"]
      }}
    ]
  }}
]
```

**WICHTIG - QUIZ RESULT CATEGORIES & ANSWER DISTRIBUTION**:
- Alle Quiz-Ergebnis-Kategorien müssen GLEICH OFT als Antwortoptionen erscheinen
- Jede Antwortoption gehört zu genau EINER Ergebnis-Kategorie
- Die Anzahl der Antwortoptionen sollte über ALLE Fragen hinweg KONSTANT sein (nur wenn wirklich nötig variieren)
- Mathematische Regel: (Anzahl Fragen × Antwortoptionen pro Frage) muss durch Anzahl Kategorien teilbar sein
  - Beispiel: 10 Fragen × 2 Optionen = 20 Antworten, 4 Kategorien → 20 ÷ 4 = 5 Antworten pro Kategorie ✓
  - Beispiel: 12 Fragen × 2 Optionen = 24 Antworten, 4 Kategorien → 24 ÷ 4 = 6 Antworten pro Kategorie ✓
- Bei Rating-Fragen (z.B. "Ich stimme zu" / "Ich stimme nicht zu"): Wenn eine Kategorie mehrfach vorkommt, zähle sie nur EINMAL pro Frage für die Verteilung
- Verteile Kategorien gleichmäßig über alle Fragen (z.B. bei 4 Kategorien und 2 Optionen: jede Kategorie-Paarung sollte ähnlich oft vorkommen)

**WICHTIG - CATEGORY NAME MATCHING (CRITICAL)**:
- **KATEGORIE-NAMEN MÜSSEN EXAKT ÜBEREINSTIMMEN**: Die Kategorie-Namen in csv_Quiz Antwortoptionen müssen EXAKT mit den Kategorie-Namen in csv_QuizResultsCategory übereinstimmen
- Für deutsche Inhalte: Verwende deutsche Kategorie-Namen (`name-de`) aus der categories-Liste
- Für englische Inhalte: Verwende englische Kategorie-Namen (`name-en`) aus der categories-Liste
- Diese exakten Namen werden verwendet, um die richtige Ergebnis-Kategorie für jede Antwortoption zu identifizieren
- Beispiel: Wenn die Kategorie in csv_QuizResultsCategory "Cheerleader 🎉" (DE) und "Cheerleader 🎉" (EN) heißt, dann verwende GENAU diese Namen in den csv_Quiz Antwortoptionen
- Stelle sicher, dass die "category" Felder in de_questions und en_questions die exakten Namen aus den categories verwenden

**WICHTIG - TEXT FORMATTING**:
- **CRITICAL**: Alle Textfelder mit Zeilenumbrüchen müssen zwei Leerzeichen am Ende jeder Zeile haben, bevor ein Zeilenumbruch kommt
- Format: `Text am Ende der Zeile.  \\nNeue Zeile beginnt hier.`
- Dies ist erforderlich für Google Sheets, um Absätze korrekt darzustellen
- Gilt für: de_body, en_body, alle category text-Felder (text1-de, text2-de, etc., compare-text1-de, etc.)
- **EMOJI FORMATTING**: Vor und nach Emojis IMMER zwei Leerzeichen verwenden (z.B. `Text  🎉  mehr Text`)
- **BULLET POINTS**: Wenn "-" als Bullet Point am Zeilenanfang verwendet wird, dann zwei Leerzeichen nach dem "-" vor dem Text (z.B. `-  Text hier`)

**WICHTIG - IMAGE ID FIELDS**:
- **CRITICAL**: Die Felder DE_Quiz_Intro_Image_ID und EN_Quiz_Intro_Image_ID müssen IMMER leer bleiben
- Füge KEINEN Text oder Werte in diese Felder ein
- Diese Felder werden absichtlich leer gelassen für alle neuen Quiz-Inhalte

**WICHTIG**:
- Genau {count} Quiz(ze) generieren
- Jedes Quiz hat 4-6 Fragen (oder 10-15 für umfassendere Quizzes)
- Jede Frage hat 2-5 Antworten (KONSTANT über alle Fragen, nur wenn nötig variieren)
- Alle Texte auf Deutsch UND Englisch
- JSON muss valide sein
- Newlines als \\n escapen (mit zwei Leerzeichen davor: `  \\n`)
- Jede Antwortoption muss eine "category" haben (z.B. "Cheerleader 🎉", "Problemlöser 🔧")

Generiere jetzt {count} Quiz(ze):"""

    return prompt
