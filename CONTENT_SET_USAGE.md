# Lovelane Content Set Generator - Nutzungsanleitung

## Überblick

Das überarbeitete Content-Generator-System erstellt **thematisch verbundene Content-Sets** über mehrere Content-Typen hinweg, statt isolierte Inhalte zu generieren.

## Neue Features

### Intelligente Kategorie-Auswahl
- Analysiert `Maps_overall` aus dem Excel
- Wählt automatisch Kategorien, die für maximale Varietät sorgen
- Vermeidet kürzlich verwendete Kategorien

### Thematische Kohärenz
- Generiert ein zentrales Thema für jedes Content-Set
- Alle Content-Typen (Talk, LoveFact, Challenge, Quiz, CardDeck) behandeln dasselbe Thema
- Sorgt für zusammenhängende Nutzererfahrung

### Regelbasierte Content-Auswahl
- **Fun/Fun Capybara Kategorien**: 4x Talk Fragen
- **Andere Kategorien**: 4 Content-Typen mit mindestens 1x Talk + 1x LoveFact

## Verfügbare Befehle

### 1. Kategorien analysieren

```bash
cd /Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/lovelane_content_generator

# Kategorie-Verteilung und Vorschlag anzeigen
python3 cli.py analyze-categories

# Mit mehr Historie (z.B. letzte 20 Generierungen)
python3 cli.py analyze-categories --recent 20

# Cache aktualisieren
python3 cli.py analyze-categories --refresh
```

**Output:**
```
Category Distribution in Maps_overall:
┏━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Category              ┃ Item Count ┃
┡━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ Liebe & Verbundenheit │         76 │
│ Intimität & Sex       │         68 │
│ Fun Capybara          │         56 │
│ Fun                   │         52 │
│ Kommunikation         │         35 │
│ Wertschätzung         │         32 │
│ Wachstum              │          4 │
└───────────────────────┴────────────┘

Suggested next category: Liebe & Verbundenheit
  -> Regular category: Generate 4 types (1x LoveFact + 1x Talk + 2 others)
```

### 2. Content-Set generieren

```bash
# Automatische Kategorie-Auswahl (empfohlen)
python3 cli.py generate-set

# Spezifische Kategorie
python3 cli.py generate-set --category "Kommunikation"

# Ohne Validierung (schneller)
python3 cli.py generate-set --skip-validation
```

**Was passiert:**
1. Kategorie wird ausgewählt (automatisch oder manuell)
2. Thema wird für die Kategorie generiert
3. 4 Content-Typen werden basierend auf Regeln ausgewählt
4. Jeder Content-Typ wird mit dem Thema generiert
5. Validierung läuft (falls nicht übersprungen)
6. Content-Set wird in `data/staging/content_set_YYYYMMDD_HHMMSS.json` gespeichert

**Dauer:** 1-2 Minuten (5 API-Calls: 1x Theme + 4x Content)

**Output:**
```
═══ Generated Content Set ═══
Category: Kommunikation
Theme (DE): Nonverbale Kommunikation verstehen und nutzen
Theme (EN): Understanding and using nonverbal communication
Description: Wie Paare lernen können, Körpersprache, Tonfall und andere nonverbale Signale richtig zu interpretieren.

Generated Content Types:
  - Challenges: 1 item(s)
  - Talk: 1 item(s)
  - LoveFact: 1 item(s)
  - Quiz: 1 item(s)

Saved to: data/staging/content_set_20251209_115423.json
Log file: logs/content_set_20251209_115423.log

Next step: Review with: python cli.py review-set data/staging/content_set_20251209_115423.json
```

### 3. Content-Set reviewen

```bash
python3 cli.py review-set data/staging/content_set_20251209_115423.json
```

**Was passiert:**
1. Zeigt alle generierten Inhalte an
2. Fragt nach Freigabe (Yes/No)
3. Speichert freigegebenes Set in `*_approved.json`

**Output:**
```
Review Content Set: content_set_20251209_115423.json
Category: Kommunikation
Theme: Nonverbale Kommunikation verstehen und nutzen

═══ Talk (1 items) ═══
╭─── Talk Question ────────────────────────────╮
│ DE: Wie oft achtet ihr bewusst auf die      │
│ Körpersprache des anderen?                   │
│                                              │
│ EN: How often do you consciously pay        │
│ attention to each other's body language?     │
╰──────────────────────────────────────────────╯

═══ LoveFact (1 items) ═══
...

Approve this content set for upload? [y/n]: y

Approved and saved to:
  data/staging/content_set_20251209_115423_approved.json

Next step: Upload with:
  python cli.py upload-set data/staging/content_set_20251209_115423_approved.json
```

### 4. Content-Set hochladen

```bash
python3 cli.py upload-set data/staging/content_set_20251209_115423_approved.json
```

**Was passiert:**
1. Zeigt Zusammenfassung des Sets
2. Fragt nach Upload-Bestätigung
3. Lädt jeden Content-Typ in die entsprechende Google Sheets hoch
4. Archiviert die Datei als `*_uploaded.json`

**Hinweis:** Quiz und CardDeck werden übersprungen (Upload noch nicht implementiert), aber die Daten bleiben im archivierten File erhalten.

**Output:**
```
Uploading content set: content_set_20251209_115423_approved.json

Category: Kommunikation
Theme: Nonverbale Kommunikation verstehen und nutzen
Content Types: Talk, LoveFact, Challenges, Quiz

Upload this content set to Google Sheets? [y/N]: y

Uploading Talk...
Uploaded 1 Talk items

Uploading LoveFact...
Uploaded 1 LoveFact items

Uploading Challenges...
Uploaded 1 Challenges items

Uploading Quiz...
Warning: Quiz upload not yet implemented - skipping

Upload complete!
Uploaded content types: Talk, LoveFact, Challenges
Archived: data/staging/content_set_20251209_115423_approved_uploaded.json

Note: Quiz not uploaded (not yet implemented)
Data preserved in archived file for future upload
```

## Kompletter Workflow

```bash
cd /Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/lovelane_content_generator

# 1. Kategorien analysieren (optional)
python3 cli.py analyze-categories

# 2. Content-Set generieren
python3 cli.py generate-set

# 3. Reviewen
python3 cli.py review-set data/staging/content_set_*.json

# 4. Hochladen
python3 cli.py upload-set data/staging/content_set_*_approved.json
```

## Datei-Struktur

```
lovelane_content_generator/
├── data/
│   ├── category_cache.json         # Gecachte Maps_overall Daten (1 Tag gültig)
│   ├── generation_history.json     # Letzte 100 Generierungen für Variety
│   └── staging/
│       ├── content_set_TIMESTAMP.json              # Generiert
│       ├── content_set_TIMESTAMP_approved.json     # Nach Review
│       └── content_set_TIMESTAMP_approved_uploaded.json  # Archiviert
└── logs/
    └── content_set_TIMESTAMP.log   # Detailliertes Log der Generierung
```

## Kosten & Performance

### API-Kosten pro Content-Set
- **Claude Sonnet 4**: ~$0.05-0.10 pro Set (1x Theme + 4x Content)
- **OpenAI Embeddings**: ~$0.001 für Validierung

### Generierungszeit
- **Mit Validierung**: 1-2 Minuten
- **Ohne Validierung**: 45-90 Sekunden

## Tipps & Best Practices

### Für beste Ergebnisse:
1. **Regelmäßig verschiedene Kategorien nutzen** - Das System hilft dabei automatisch
2. **Review nicht überspringen** - Qualitätssicherung ist wichtig
3. **Logs prüfen** bei Problemen - Detaillierte Infos in `logs/content_set_*.log`

### Troubleshooting:

**"All categories recently used"**
- Normale Warnung nach vielen Generierungen
- System wählt automatisch die am längsten nicht genutzte Kategorie

**Validierung schlägt fehl**
- Prüfe Logs für Details
- Kann bei sehr ähnlichen existierenden Inhalten vorkommen
- Items können trotzdem gut sein - manuell prüfen

**Upload teilweise fehlgeschlagen**
- Quiz/CardDeck Upload noch nicht implementiert
- Daten sind sicher im archivierten File
- Talk, LoveFact, Challenges werden hochgeladen

## Rückwärtskompatibilität

Die alten Befehle funktionieren weiterhin:
```bash
# Einzelne Content-Typen generieren (alte Methode)
python3 cli.py generate --type Talk --count 10
python3 cli.py generate --type LoveFact --count 5
```

## Was kommt als Nächstes?

Zukünftige Verbesserungen:
- Quiz Upload zu Google Sheets
- CardDeck Upload zu Google Sheets
- Google Sheets direkt lesen (statt Excel)
- Erweiterte Themen-Vorschläge basierend auf bestehenden Gaps
- Batch-Generierung mehrerer Sets auf einmal

## Support

Bei Fragen oder Problemen:
1. Prüfe die Logs in `logs/`
2. Prüfe die Implementierungs-Dokumentation in `lovelande_content_generator_context_engineering/`
3. Siehe Implementierungsplan: `2025-12-09-content-creator-rework.md`
