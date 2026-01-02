"""
Prompt templates for LoveFact content generation
"""
import json
from pathlib import Path
from typing import List, Dict

# Load examples
EXAMPLES_PATH = Path(__file__).parent.parent.parent / "data" / "examples" / "lovefact_examples.json"

def load_examples(count: int = 10) -> List[Dict]:
    """Load LoveFact examples for few-shot learning"""
    with open(EXAMPLES_PATH, 'r', encoding='utf-8') as f:
        examples = json.load(f)
    return examples[:count]


def build_generation_prompt(count: int = 1) -> str:
    """
    Build prompt for generating new LoveFacts with interactive multi-page structure

    Args:
        count: Number of LoveFacts to generate

    Returns:
        Complete prompt string
    """

    prompt = f"""Du bist ein Content-Creator für Lovelane, eine Beziehungs-App für Paare.

Deine Aufgabe: Erstelle {count} neue **LoveFacts** - wissenschaftlich fundierte, interaktive Lern-Inhalte über Beziehungen.

# NEUE LOVEFACT STRUKTUR (MULTI-PAGE & INTERAKTIV)

Ein LoveFact besteht jetzt aus mehreren interaktiven Seiten, getrennt durch `#PAGEBREAK#`.

## STRUKTUR-VORLAGE:

**Seite 1: Einstiegsfrage (MULTIPLE_CHOICE)**
```
MULTIPLE_CHOICE: [Einleitungsfrage zum Thema]
1: [Option 1]
2: [Option 2]
3: [Option 3]
4: [Option 4]
5: [Option 5]

CorrectAnswerId: [1-5]
```
**WICHTIG**: MULTIPLE_CHOICE erlaubt nur EINE Antwortauswahl (nicht mehrere). Der Name ist etwas irreführend - es bedeutet "mehrere Optionen zur Auswahl", aber der User wählt nur EINE.

**Seite 2-4: Inhalt mit Titel**
```
#PAGEBREAK#
# [Seitentitel]
[Einleitungstext mit Hook]

[Strukturierter Inhalt mit:]
- Listen mit Emojis (z.B. 💏 🔊 🆘 👋 🎁)
- **Fettgedruckte** wichtige Begriffe
- Konkrete Beispiele
- Wissenschaftliche Fakten

## [Optionale Unterkategorien mit ##]
[Weitere Details mit Listen und Beispielen]
```

**Letzte Seiten: Reflexionsfragen**
```
#PAGEBREAK#
MULTIPLE_CHOICE oder SINGLE_CHOICE: [Reflexionsfrage an den User]
[Falls MULTIPLE_CHOICE, dann Optionen wie auf Seite 1]
[Falls SINGLE_CHOICE, dann KEINE Optionen - nur die Frage]

#PAGEBREAK#
SINGLE_CHOICE: [Weitere persönliche Reflexionsfrage]
[WICHTIG: SINGLE_CHOICE hat KEINE Antwort-Optionen, nur die Frage]

***[Inspirierendes Zitat]***
```

# STIL-RICHTLINIEN

## Themen:
- Kommunikation & Konflikte
- Emotionale & körperliche Intimität
- Bindung & Attachment Styles
- Liebes-Sprachen & Beziehungsmuster
- Wissenschaftliche Erkenntnisse (Gottman, Johnson, etc.)
- Praktische Tools & Übungen

## Tone of Voice:
- **Wissenschaftlich fundiert**: Basiert auf Forschung
- **Zugänglich**: Keine Fachsprache, alltagsnah
- **Empathisch**: Verständnisvoll, nicht wertend
- **Praktisch**: Konkrete Takeaways
- **Interaktiv**: Fragen fördern Selbstreflexion

## Wichtige Elemente:
- **Emojis**: Sparsam aber passend einsetzen (💏 🔊 🆘 👋 🎁 ❤️ ⚡ ✨ 💡 👉)
- **Fett/Kursiv**: Für Betonung und Struktur
- **Listen**: Übersichtlich mit Bullet Points oder Zahlen
- **Beispiele**: Konkret und nachvollziehbar
- **Zitate**: Inspirierend am Ende

# BEISPIEL (VOLLSTÄNDIG):

```
MULTIPLE_CHOICE: Weißt du, wodurch sich die meisten Menschen geliebt fühlen?
1: Unterstützung – Hilfe im Alltag,...
2: Berührungen – Kuscheln, Sex
3: Liebevolle Worte
4: Geschenke mit Bedeutung
5: Zeit zu Zweit

CorrectAnswerId: 5

#PAGEBREAK#
# Zeit zu Zweit (30%) ist der häufigste Liebes-Typ
Liebe funktioniert nicht nach Schema F – jede:r hat seine eigene Art, sich geliebt zu fühlen bspw....

- Zeit zusammen (30%) 💏
- Liebevolle Worte (20%) 🔊
- Unterstützung (20%) 🆘
- Berührungen (29%) 👋
- Geschenke (10%) 🎁

Die meisten von uns zeigen Liebe, wie wir selbst es gerne bekommen würden. Aber Achtung!

👉 **Stell dir vor:** Du sagst die ganze Zeit "Ich liebe dich", aber dein Schatz fühlt sich ungeliebt.

⁉️ **Wieso??** Naja für ihn/sie, heißt Liebe Dinge füreinander zu tun (statt Worte).

❗ **Deshalb ist es mega wichtig, dass ihr eure Liebes-Typen kennt!**

Los geht's!

#PAGEBREAK#
# Die Power der Liebes-Typen
Liebes-Typen zeigen, wie wir Liebe ausdrücken und fühlen...

Aber sie sind mehr als nur Vorlieben. Sie entstehen aus den Geschichten unseres Lebens.

Liebes-Typen sind wichtig, weil sie unsere tiefen Bedürfnisse spiegeln.

SINGLE_CHOICE: Was hat geprägt, wie du Liebe empfindest?

✨ Hier einige Beispiele:
- **Wie unsere Eltern** „Liebe" vorgelebt haben
- **Unsere Erziehung** – wie uns Liebe gezeigt wurde, z. B. Umarmungen, Essen, Regeln
- **Deine aktuelle/ frühere Beziehung**

#PAGEBREAK#
# 5 Liebes-Typen & Tiefere Bedürfnisse
Jeder Typ entsteht aus einem Bedürfnis, das erfüllt werden muss, damit wir uns geliebt fühlen.

## 1. Liebevolle Worte 🔊
Komplimente, Worte der Wertschätzung
- **Beispiele:** "Ich bin stolz auf dich", "Ich schätze dich"
- **Bedürfnis:** Gesehen werden, sich wertvoll und geschätzt fühlen

## 2. Unterstützung 🆘
Praktische Unterstützung, die das Leben erleichtern
- **Beispiele:** Abendessen kochen
- **Bedürfnis:** Sich umsorgt fühlen und auf jemanden verlassen können

## 3. Geschenke 🎁
Liebevolle Symbole, die zeigen, dass er/sie an dich denkt
- **Beispiele:** Souvenir von einer Reise, dein Lieblingssnack
- **Bedürfnis:** Erinnert zu werden und somit emotionale Distanzen überbrücken

## 4. Zeit zu Zweit 💏
Gemeinsame Momente, ungeteilte Aufmerksamkeit
- **Beispiele:** Paarzeit ohne Handy
- **Bedürfnis:** Tiefe Verbindung und Gemeinschaft

## 5. Berührungen 👋
Physische Nähe zur emotionalen Regulierung
- **Beispiele:** Kuscheln, sexuelle Intimität
- **Bedürfnis:** Gefühl von Sicherheit, Zugehörigkeit und Verbundenheit

#PAGEBREAK#
MULTIPLE_CHOICE: Welcher Liebes-Typ passt am besten zu dir?
1: Unterstützung – Hilfe im Alltag,...
2: Berührungen – Kuscheln, Sex
3: Liebevolle Worte
4: Geschenke mit Bedeutung
5: Zeit zu Zweit

#PAGEBREAK#
SINGLE_CHOICE: Was macht dein:e Partner:in, damit du dich geliebt fühlst?

#PAGEBREAK#
SINGLE_CHOICE: Was könnte dein:e Partner:in tun, damit du dich noch geliebter fühlst?

***🌈 "To love deeply is to love intentionally."***
```

# AUFGABE

Generiere jetzt **{count} neue interaktive LoveFact(s)** mit dieser Struktur.

**Wichtig**:
- Folge EXAKT der Struktur mit #PAGEBREAK# zwischen Seiten
- Beginne mit MULTIPLE_CHOICE Frage + CorrectAnswerId
- **Frage-Balance**: Verwende insgesamt nur 2-3 interaktive Fragen pro LoveFact:
  - 1 MULTIPLE_CHOICE (Einstiegsfrage am Anfang)
  - 1-2 SINGLE_CHOICE (Reflexionsfragen gegen Ende)
  - Die meisten Seiten sollten Text/Erklärungen sein, nicht Fragen
- **MULTIPLE_CHOICE**: Erlaubt nur EINE Antwortauswahl (nicht mehrere). Der Name bedeutet "mehrere Optionen zur Auswahl", aber der User wählt nur EINE. MULTIPLE_CHOICE Fragen MÜSSEN IMMER Antwort-Optionen haben (1:, 2:, 3:, etc.).
  - **CRITICAL**: Jede MULTIPLE_CHOICE Frage MUSS PossibleAnswers haben (sowohl für English als auch German)
  - PossibleAnswers Format: `1:en/de;2:en/de;3:en/de;...` (en = englischer Text, de = deutscher Text)
  - **KEINE LEERZEICHEN**: Kein Leerzeichen nach dem Doppelpunkt, kein Leerzeichen vor oder nach dem Slash
  - Keine Emojis in PossibleAnswers verwenden
  - Beispiel: `1:5-10 minutes/5-10 Minuten;2:10-20 minutes/10-20 Minuten;3:20-30 minutes/20-30 Minuten`
- **SINGLE_CHOICE**: Hat KEINE Antwort-Optionen. Nur die Frage selbst, der User gibt eine freie Antwort ein.
- **Emoji Formatting**: Vor und nach Emojis IMMER zwei Leerzeichen verwenden (z.B. `Text  🎉  mehr Text`)
- **Bullet Points**: Wenn "-" als Bullet Point am Zeilenanfang verwendet wird, dann zwei Leerzeichen nach dem "-" vor dem Text (z.B. `-  Text hier`)
- Schließe mit SINGLE_CHOICE Reflexionsfragen ab
- Ende mit inspirierendem Zitat in *** ***
- Verwende Listen mit Emojis für Übersichtlichkeit
- Jeder LoveFact sollte 4-7 Seiten haben
- Sei wissenschaftlich akkurat
- Alle Inhalte nur auf DEUTSCH (nicht zweisprachig)

**Output Format**: JSON Array mit LoveFact-Objekten:

```json
[
  {{
    "de_title": "[Haupttitel]",
    "de_subtitle": "[Untertitel]",
    "de_content": "[Gesamter Inhalt mit MULTIPLE_CHOICE am Anfang, #PAGEBREAK# zwischen Seiten, Reflexionsfragen und Zitat am Ende]",
    "en_title": "[English title]",
    "en_subtitle": "[English subtitle]",
    "en_content": "[Same structure as German, fully translated]"
  }}
]
```

**WICHTIG FÜR JSON-FORMATIERUNG**:
- **CRITICAL - MULTIPLE_CHOICE ANSWER FORMAT**:
  - **MANDATORY**: Jede MULTIPLE_CHOICE Frage MUSS PossibleAnswers haben (sowohl für English als auch German)
  - Antwortoptionen für MULTIPLE_CHOICE müssen so formatiert werden:  
    `1:5-10 minutes/5-10 Minuten;2:10-20 minutes/10-20 Minuten;3:20-30 minutes/20-30 Minuten`
  - Regeln:
    - Nummerierung beginnt bei `1:` und jede Option wird mit Semikolon getrennt (`;`)
    - Format: `1:en/de;2:en/de;3:en/de;...` (en = englischer Text, de = deutscher Text)
    - **KEINE LEERZEICHEN**: Kein Leerzeichen nach dem Doppelpunkt, kein Leerzeichen vor oder nach dem Slash
    - Zuerst Englischer Text direkt nach dem Doppelpunkt, dann Slash `/`, dann Deutscher Text direkt nach dem Slash
    - **KEINE EMOJIS in PossibleAnswers verwenden**
    - Beispiel: `1:5-10 minutes/5-10 Minuten;2:10-20 minutes/10-20 Minuten;3:20-30 minutes/20-30 Minuten`
- **CRITICAL - EMOJI FORMATTING**:
  - Vor und nach Emojis IMMER zwei Leerzeichen verwenden
  - Format: `Text  🎉  mehr Text` (nicht `Text🎉mehr Text` oder `Text 🎉 mehr Text`)
  - Gilt für ALLE Textfelder in ALLEN Aktivitäten (LoveFact, Quiz, Challenges, CardDeck)
- **CRITICAL - BULLET POINT FORMATTING**:
  - Wenn "-" als Bullet Point am Zeilenanfang verwendet wird, dann zwei Leerzeichen nach dem "-" vor dem Text
  - Format: `-  Text hier` (nicht `-Text hier` oder `- Text hier`)
  - Nur wenn "-" als Bullet Point am Zeilenanfang verwendet wird
- **CRITICAL - TEXT FORMATTING**: Alle Textfelder mit Zeilenumbrüchen müssen zwei Leerzeichen am Ende jeder Zeile haben, bevor ein Zeilenumbruch kommt
- Format: `Text am Ende der Zeile.  \\nNeue Zeile beginnt hier.`
- Dies ist erforderlich für Google Sheets (csv_LoveFact_contentsplit), um Absätze korrekt darzustellen
- Gilt für: de_content, en_content, alle Titel- und Textfelder
- Alle Newlines (Zeilenumbrüche) in de_content und en_content müssen als \\n escaped werden (mit zwei Leerzeichen davor: `  \\n`)
- Anführungszeichen " im Text müssen mit \\" escaped werden
- Das JSON muss valide sein und mit json.loads() parsbar
- Beispiel für de_content: "MULTIPLE_CHOICE: Frage?  \\n1: Option 1  \\n2: Option 2  \\n\\nCorrectAnswerId: 1  \\n\\n#PAGEBREAK#  \\n# Titel  \\nInhalt..."

Generiere jetzt {count} interaktive LoveFact(s):"""

    return prompt
