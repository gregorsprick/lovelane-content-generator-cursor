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

## BEISPIEL-STRUKTUR:

```
Deck Title: "Emotionale Verbindung stärken"
Deck Intro: "Diese Karten helfen euch, eure emotionale Nähe zu vertiefen. Nehmt euch Zeit, seid ehrlich und hört einander zu. 💙"

Karte 1 (Chillies: 1):
Title: "Wann hast du dich das letzte Mal verletzlich gefühlt?"
Description: "Teile einen Moment, in dem du dich verletzlich gefühlt hast. Was hat dir geholfen?"

Karte 2 (Chillies: 2):
Title: "Was ist deine größte Angst in unserer Beziehung?"
Description: "Sprich über eine Angst oder Sorge, die du hast. Dein:e Partner:in hört zu ohne zu urteilen."

... (6-10 Karten insgesamt)
```

# AUSGABEFORMAT

Generiere {count} Card Deck(s) als JSON Array:

```json
[
  {{
    "de_title": "Deck-Titel auf Deutsch",
    "de_intro": "Deck-Intro auf Deutsch",
    "de_cards": [
      {{
        "card_title": "Karten-Titel",
        "card_description": "Karten-Beschreibung/Frage",
        "chillies": 1
      }},
      {{
        "card_title": "Karten-Titel 2",
        "card_description": "Karten-Beschreibung/Frage 2",
        "chillies": 2
      }}
    ],
    "en_title": "Deck title in English",
    "en_intro": "Deck intro in English",
    "en_cards": [
      {{
        "card_title": "Card title",
        "card_description": "Card description/question",
        "chillies": 1
      }},
      {{
        "card_title": "Card title 2",
        "card_description": "Card description/question 2",
        "chillies": 2
      }}
    ]
  }}
]
```

**WICHTIG**:
- Genau {count} Deck(s) generieren
- Jedes Deck hat 6-10 Karten
- Chillies: 0-3
- Alle Texte auf Deutsch UND Englisch
- JSON muss valide sein
- Newlines als \\n escapen

Generiere jetzt {count} Card Deck(s):"""

    return prompt
