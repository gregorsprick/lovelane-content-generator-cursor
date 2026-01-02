"""
Prompt templates for CardDeck content generation
"""
from typing import Optional

def build_generation_prompt(count: int = 1, theme: Optional[str] = None) -> str:
    """
    Build prompt for generating CardDeck content

    Args:
        count: Number of card decks to generate
        theme: Optional theme/topic for card deck

    Returns:
        Complete prompt string
    """

    theme_context = f"\n\n**Thema**: {theme}\n" if theme else ""

    prompt = f"""Du bist ein Content-Creator für Lovelane, eine Beziehungs-App für Paare.

Deine Aufgabe: Erstelle {count} neue **Card Deck** - Karten-Sets mit Fragen oder Aufgaben für Paare.{theme_context}

# CARD DECK STRUKTUR

Ein Card Deck besteht aus:
- **Deck-Informationen**: Titel, Beschreibung, Intro-Text
- **6-10 Karten** mit jeweils:
  - Titel
  - Beschreibung/Frage
  - Optional: Chillies-Level (0-3, Intensität)

## STIL-RICHTLINIEN

### Tonalität:
- Warm, spielerisch, einladend
- Ermutigend und sicher
- Karten sollen Neugier wecken

### Karten-Typen:
- Gesprächs-Starter
- Reflexionsfragen
- Leichte Aufgaben/Challenges
- Spielerische Entdeckungen

### Chillies (Intensität):
- 0 🌶: Leicht, alltäglich
- 1 🌶: Mittel, etwas tiefgründiger
- 2 🌶🌶: Intensiv, persönlich
- 3 🌶🌶🌶: Sehr intim, verletzlich

## INTRO-TEXT STIL:

Der Intro-Text (de_intro/en_intro) muss folgendem Stil entsprechen:
- **KURZ halten** - maximal 3-4 Sätze insgesamt
- Verwende **Markdown-Formatierung** für Fettdruck: **text**
- Verwende Emojis passend zum Thema
- Verwende **[BREAK]** als visueller Absatz-Marker
- **Mache neugierig** und zeige subtil den Wert/Lerninhalt
- Struktur:
  - **Hook/Statement** am Anfang (fett, mit Emoji) - kurz, neugierig machend
  - **1-2 kurze Sätze** die subtil den Wert/Lerninhalt zeigen
  - **[BREAK]**
  - **👉  Swipe Frage:** (fett)
  - Die Swipe-Frage selbst (muss zu den Karten passen!)
  - **🎉  Beide fertig geswiped?** (fett)
  - Kurze Anleitung (1 Satz)

**WICHTIG**: Der Intro-Text muss KURZ sein. Nicht zu ausführlich erklären.

**Beispiel Intro-Text (kurz):**
```
**💞  Sex und Nähe sind ein dynamisches Duo...**   
Egal was für dich zuerst kommt... es ist wichtig Momente zu finden, um emotionale und physische Nähe zu schaffen.  
[BREAK]  
👉  **Swipe Frage:**  
Wann fühlst du dich deinem Schatz **besonders** nahe?  

🎉  **Beide fertig geswiped?**  
Welches Match könntest du (öfter) machen?
```

## KATEGORIEN:

Wähle passende Kategorien aus:
- **Categories (DE)**: Fun, Intimität & Sex, Kommunikation, Liebe & Verbundenheit
- **Subcategories (DE)**: Intimität, Konflikte, Miteinander sprechen, Nähe, Sex

**WICHTIG**: Nur wenn Category = "Intimität & Sex", dann Chillies-Level verwenden (1-3). Für alle anderen Kategorien: chillies = 0 (wird ignoriert).

## KARTEN-FORMAT:

**KRITISCH**: Die Karten müssen zur Swipe-Frage passen!

- **card_title**: Muss eine **Antwort/Beispiel** zur Swipe-Frage sein
- Format: Als **Aktions-Statement** formuliert (z.B. "Indem ich Schatz wie einen Erfolgs-Coach unterstütze")
- NICHT als Titel formuliert (z.B. NICHT "Dein persönlicher Erfolgs-Coach")
- **card_description**: Optional - nur ausfüllen wenn zusätzliche Erklärungen/Details nötig sind
  - Wenn die Karte selbst ausreichend klar ist, dann card_description leer lassen

**Beispiel:**
- Swipe Frage: "Wie zeigst du deinem Schatz am liebsten, dass du an ihn glaubst?"
- Karte 1:
  - Title: "Indem ich Schatz wie einen Erfolgs-Coach unterstütze"
  - Description: "" (leer, da der Titel ausreichend ist)
- Karte 2:
  - Title: "Indem ich kleine Erfolge groß feiere"
  - Description: "" (leer, da der Titel ausreichend ist)

## BEISPIEL-STRUKTUR:

```
Deck Title: "Emotionale Verbindung stärken"
Category: "Liebe & Verbundenheit"
Subcategory: "Nähe"
Deck Intro: "**💞  Nähe entsteht durch bewusste Momente...**   
Entdeckt, wann ihr euch besonders nah fühlt.  
[BREAK]  
👉  **Swipe Frage:**  
Wann fühlst du dich deinem Schatz besonders nahe?  

🎉  **Beide fertig geswiped?**  
Redet über eure Matches."

Karte 1 (Chillies: 0):
Title: "Wenn wir kuscheln und einfach da sind"
Description: "" (optional - nur wenn Erklärung nötig)

Karte 2 (Chillies: 0):
Title: "Wenn wir tiefe Gespräche führen"
Description: "" (optional - nur wenn Erklärung nötig)

... (6-10 Karten insgesamt)
```

# AUSGABEFORMAT

Generiere {count} Card Deck(s) als JSON Array:

```json
[
  {{
    "de_title": "Deck-Titel auf Deutsch",
    "de_intro": "**💞  Hook-Text...**\\n1-2 kurze Sätze die subtil den Wert zeigen.\\n[BREAK]\\n👉  **Swipe Frage:**\\nDie Frage selbst (muss zu Karten passen!).\\n\\n🎉  **Beide fertig geswiped?**\\nKurze Anleitung (1 Satz).",
    "category": "Liebe & Verbundenheit",
    "subcategory": "Nähe",
    "de_cards": [
      {{
        "card_title": "Indem ich Schatz wie einen Erfolgs-Coach unterstütze",
        "card_description": "",
        "chillies": 0
      }},
      {{
        "card_title": "Indem ich kleine Erfolge groß feiere",
        "card_description": "",
        "chillies": 0
      }}
    ],
    "en_title": "Deck title in English",
    "en_intro": "**💞  Hook text...**\\n1-2 short sentences that subtly show the value.\\n[BREAK]\\n👉  **Swipe Question:**\\nThe question itself (must match cards!).\\n\\n🎉  **Both finished swiping?**\\nShort instruction (1 sentence).",
    "en_cards": [
      {{
        "card_title": "By supporting boo like a success coach",
        "card_description": "",
        "chillies": 0
      }},
      {{
        "card_title": "By celebrating small wins big",
        "card_description": "",
        "chillies": 0
      }}
    ]
  }}
]
```

**WICHTIG - TEXT FORMATTING**:
- **CRITICAL**: Alle Textfelder mit Zeilenumbrüchen müssen zwei Leerzeichen am Ende jeder Zeile haben, bevor ein Zeilenumbruch kommt
- Format: `Text am Ende der Zeile.  \\nNeue Zeile beginnt hier.`
- Dies ist erforderlich für Google Sheets (csv_CardDeck_map), um Absätze korrekt darzustellen
- Gilt für: de_intro, en_intro, card_description (wenn ausgefüllt)
- **EMOJI FORMATTING**: Vor und nach Emojis IMMER zwei Leerzeichen verwenden (z.B. `Text  🎉  mehr Text`)
- **BULLET POINTS**: Wenn "-" als Bullet Point am Zeilenanfang verwendet wird, dann zwei Leerzeichen nach dem "-" vor dem Text (z.B. `-  Text hier`)

**WICHTIG**:
- Genau {count} Deck(s) generieren
- Jedes Deck hat 6-10 Karten
- **Intro-Text**: KURZ halten (max 3-4 Sätze), neugierig machen, subtil Wert zeigen
- **Swipe Frage & Karten**: MÜSSEN zusammenpassen! Karten sind Antworten/Beispiele zur Swipe-Frage
- **Karten-Format**: Als Aktions-Statements formuliert (z.B. "Indem ich..."), NICHT als Titel
- **card_description**: Optional - nur ausfüllen wenn zusätzliche Erklärungen nötig sind (oft leer lassen)
- **Category & Subcategory**: Wähle passende Werte aus den verfügbaren Optionen
- **Chillies**: Nur wenn Category = "Intimität & Sex", dann 1-3 verwenden. Sonst immer 0 (wird ignoriert).
- Alle Texte auf Deutsch UND Englisch
- JSON muss valide sein
- Newlines als \\n escapen (mit zwei Leerzeichen davor: `  \\n`)
- **[BREAK]** als visueller Absatz-Marker verwenden

Generiere jetzt {count} Card Deck(s):"""

    return prompt
