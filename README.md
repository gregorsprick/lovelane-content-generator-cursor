# Lovelane Content Generator

Automatisches System zur Generierung von thematisch zusammenhängendem Content für die Lovelane App.

## Was macht dieses Tool?

Dieses Tool generiert automatisch Content-Sets für die Lovelane Beziehungs-App:
- **Talk-Fragen**: Gesprächsanreger für Paare
- **LoveFacts**: Interaktive, wissenschaftlich fundierte Beziehungsfakten
- **Challenges**: Aktivitäten und Aufgaben für Paare
- **Quiz**: Interaktive Fragebögen
- **CardDecks**: Kartendecks mit thematischen Inhalten

**Das Besondere:** Alle Content-Typen in einem Set teilen ein gemeinsames Thema und sind thematisch kohärent!

## Voraussetzungen

### 1. Python Installation
- **macOS/Linux**: Python ist meist vorinstalliert
- **Windows**: Download von [python.org](https://www.python.org/downloads/)
- Benötigte Version: Python 3.10 oder höher

### 2. Erforderliche Accounts
- **Anthropic API Key** ([https://console.anthropic.com/](https://console.anthropic.com/))
- **OpenAI API Key** ([https://platform.openai.com/api-keys](https://platform.openai.com/api-keys))
- **Google Cloud Service Account** mit Zugriff auf Google Sheets

## Setup (Schritt-für-Schritt)

### Schritt 1: Repository herunterladen

```bash
# Terminal öffnen und navigieren zum gewünschten Ordner
cd ~/Desktop

# Repository klonen
git clone <repository-url>
cd lovelane_content_generator
```

### Schritt 2: Python-Umgebung einrichten

```bash
# Virtuelle Umgebung erstellen
python3 -m venv venv

# Virtuelle Umgebung aktivieren
# Auf macOS/Linux:
source venv/bin/activate

# Auf Windows:
venv\Scripts\activate
```

### Schritt 3: Abhängigkeiten installieren

```bash
pip install -r requirements.txt
```

### Schritt 4: Umgebungsvariablen konfigurieren

1. Kopiere die Beispiel-.env Datei:
```bash
cp .env.example .env
```

2. Öffne `.env` in einem Texteditor und fülle aus:
```
ANTHROPIC_API_KEY=sk-ant-...  # Dein Anthropic API Key
OPENAI_API_KEY=sk-...         # Dein OpenAI API Key
GOOGLE_SHEET_ID=...           # Die ID aus der Google Sheets URL
GOOGLE_CREDENTIALS_PATH=credentials.json
```

### Schritt 5: Google Credentials einrichten

1. Lade deine `credentials.json` herunter (Google Service Account)
2. Lege sie im Hauptverzeichnis ab: `lovelane_content_generator/credentials.json`

### Schritt 6: Verbindung testen

```bash
python cli.py verify-sheets
```

Wenn alles funktioniert, siehst du: **"Connection successful!"**

## Verwendung

### Content Set generieren

```bash
python cli.py generate-set
```

Dies generiert einen thematisch zusammenhängenden Content-Set mit 4 verschiedenen Content-Typen.

**Optionen:**
- `--category "Kommunikation"`: Spezifische Kategorie wählen
- `--skip-validation`: Duplikat-Prüfung überspringen
- `--auto` / `--no-auto`: Automatische Kategoriewahl (Standard: an)

### Content reviewen

```bash
python cli.py review-set data/staging/content_set_XXXXX.json
```

### Content hochladen

```bash
python cli.py upload-set data/staging/content_set_XXXXX_approved.json
```

Oder mit automatischer Bestätigung:
```bash
python cli.py upload-set --yes data/staging/content_set_XXXXX_approved.json
```

## INSERT_HERE Marker - Kontrolliere deine Content-Platzierung!

**Das System nutzt `INSERT_HERE` Marker als Startpunkt für neuen Content!**

### Quick Start:

1. **Setze Marker in deinen Google Sheets:**
   - Öffne dein Google Sheet
   - Gehe zu jedem Tab (csv_Talk, csv_LoveFact, csv_Challenges, csv_Quiz, csv_CardDeck)
   - Schreibe **`INSERT_HERE`** in **Spalte A** bei der gewünschten Zeile
   - Wiederhole für jeden Sheet Tab, wo du Content einfügen möchtest

2. **Generiere und lade Content hoch:**
   ```bash
   python cli.py generate-set --skip-validation
   python cli.py upload-set --yes data/staging/content_set_XXXXX_approved.json
   ```

3. **Was passiert:**
   - Content wird **genau an der INSERT_HERE Position** eingefügt
   - Marker wird durch neuen Content ersetzt
   - Bestehender Content darunter wird nach unten verschoben
   - **Ohne Marker:** Content wird am Ende angehängt

### Wichtige Details:

**Marker-Format:**
- Muss **exakt** `INSERT_HERE` heißen (Groß-/Kleinschreibung!)
- Muss in **Spalte A** (erste Spalte "Use for csv export") stehen
- Ein Marker pro Sheet Tab

**Für jeden Content-Typ:**
- Talk → INSERT_HERE in `csv_Talk`
- LoveFact → INSERT_HERE in `csv_LoveFact`
- Challenges → INSERT_HERE in `csv_Challenges`
- Quiz → INSERT_HERE in `csv_Quiz`
- CardDeck → INSERT_HERE in `csv_CardDeck`

**Wiederverwendung:**
- Nach Upload: Marker neu setzen für nächsten Upload
- Oder: Mehrere Sets generieren, alle Marker setzen, dann alle uploaden

**Pro-Tipp:** Markiere die Marker-Zeile mit einer auffälligen Hintergrundfarbe (z.B. Gelb), damit du sie schnell findest!

Mehr Details: Siehe [MARKER_INSERTION_GUIDE.md](MARKER_INSERTION_GUIDE.md)

## Maps_Overall Integration

Beim Upload wird automatisch ein Eintrag in `Maps_overall` erstellt, der:
- Kategorie
- Thema (DE & EN)
- Generierte Content-Typen

dokumentiert. So hast du immer eine Übersicht über deinen generierten Content!

## Projekt-Struktur

```
lovelane_content_generator/
├── cli.py                      # Hauptkommandozeile
├── src/
│   ├── generator.py            # Content-Generierung mit Claude
│   ├── prompts/                # Prompts für jeden Content-Typ
│   ├── sheets_client.py        # Google Sheets Integration
│   ├── category_analyzer.py    # Kategorieauswahl & Variety
│   └── content_set_orchestrator.py  # Content-Set Orchestrierung
├── config/
│   └── settings.py             # Konfiguration
├── data/
│   ├── staging/                # Generierte Content-Sets
│   ├── embeddings_cache/       # Duplikat-Erkennung Cache
│   └── generation_history.json # Historie
└── logs/                       # Log-Dateien
```

## Verfügbare Befehle

### Content-Generierung
```bash
python cli.py generate          # Legacy: Einzelner Content-Typ
python cli.py generate-set      # NEU: Thematischer Content-Set
```

### Upload & Management
```bash
python cli.py review-set FILE   # Content reviewen
python cli.py upload-set FILE   # Content hochladen
python cli.py verify-sheets     # Verbindung testen
```

### Analysen
```bash
python cli.py analyze-categories  # Kategorieverteilung analysieren
python cli.py validate FILE       # Content validieren
```

## Tipps & Best Practices

### Content-Generierung:
1. **Variety nutzen**: System vermeidet automatisch kürzlich genutzte Kategorien
2. **Themen reviewen**: Überprüfe generierte Themen vor dem Upload
3. **Duplikate vermeiden**: Validation läuft automatisch (außer mit `--skip-validation`)

### Google Sheets:
1. **Marker setzen**: Nutze `INSERT_HERE` für präzise Content-Platzierung
2. **Backups**: Google Sheets versioniert automatisch
3. **Batch-Upload**: Generiere mehrere Sets, reviewe alle, lade dann hoch

### Kosten optimieren:
- Ein Content-Set kostet ca. $0.15-0.25 (Claude API)
- Embeddings-Cache spart Kosten bei Duplikat-Prüfung
- `--skip-validation` überspringt OpenAI Embedding API

## Problemlösung

### "ModuleNotFoundError"
- Virtuelle Umgebung aktiviert? `source venv/bin/activate`
- Dependencies installiert? `pip install -r requirements.txt`

### "ANTHROPIC_API_KEY not set"
- `.env` Datei erstellt und ausgefüllt?

### "Worksheet not found"
- Google Sheet ID korrekt in `.env`?
- Service Account hat Zugriff auf das Sheet?

### "ProxyError" oder "Connection timeout"
- Internet-Verbindung prüfen
- Warten und erneut versuchen

## Weitere Dokumentation

- [CONTENT_SET_USAGE.md](CONTENT_SET_USAGE.md) - Detaillierte Workflow-Dokumentation
- [MARKER_INSERTION_GUIDE.md](MARKER_INSERTION_GUIDE.md) - Marker-Funktionalität
- [SESSION_HANDOFF.md](SESSION_HANDOFF.md) - Implementierungs-Details
- [CONTENT_FORMATTING_GUIDE.md](CONTENT_FORMATTING_GUIDE.md) - Formatierungs-Standards und Best Practices

## Support

Bei Fragen oder Problemen:
1. Logs prüfen: `logs/` Ordner
2. Verbose Mode: `--help` bei jedem Befehl
3. GitHub Issues erstellen

## Lizenz

[Deine Lizenz hier]

---

**Made for Lovelane**
