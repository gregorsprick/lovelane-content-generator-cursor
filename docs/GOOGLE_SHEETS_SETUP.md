# Google Sheets API Setup Guide

## Übersicht

Um Content automatisch ins Google Sheet hochzuladen, benötigst du einen **Google Service Account**. Das ist wie ein "Bot-User" der auf dein Sheet zugreifen kann.

**Zeit**: ~15 Minuten
**Kosten**: Kostenlos

---

## Schritt 1: Google Cloud Project erstellen

1. Gehe zu [Google Cloud Console](https://console.cloud.google.com/)
2. Klicke oben auf **"Projekt auswählen"** → **"Neues Projekt"**
3. Name: `Lovelane Content Generator`
4. Klicke **"Erstellen"**
5. Warte bis das Projekt erstellt ist (dauert ~30 Sekunden)
6. Wähle das neue Projekt aus

---

## Schritt 2: Google Sheets API aktivieren

1. Im Menü links: **"APIs & Dienste"** → **"Bibliothek"**
2. Suche nach: `Google Sheets API`
3. Klicke auf **"Google Sheets API"**
4. Klicke **"Aktivieren"**
5. Warte bis aktiviert (Symbol wird grün)

---

## Schritt 3: Service Account erstellen

1. Im Menü links: **"APIs & Dienste"** → **"Anmeldedaten"**
2. Klicke oben: **"Anmeldedaten erstellen"** → **"Dienstkonto"**
3. **Dienstkontodetails**:
   - Name: `lovelane-content-uploader`
   - ID: (wird automatisch ausgefüllt)
   - Beschreibung: `Bot für Content-Upload`
4. Klicke **"Erstellen und fortfahren"**
5. **Rolle zuweisen**:
   - Rolle: `Editor` (oder `Bearbeiter`)
   - Klicke **"Fortfahren"**
6. **Nutzerzugriff** (optional):
   - Einfach **"Fertig"** klicken

---

## Schritt 4: Credentials JSON herunterladen

1. Du siehst jetzt dein Service Account in der Liste
2. Klicke auf die **E-Mail-Adresse** des Service Accounts
   - Format: `lovelane-content-uploader@...iam.gserviceaccount.com`
3. Gehe zum Tab **"Schlüssel"** (Keys)
4. Klicke **"Schlüssel hinzufügen"** → **"Neuen Schlüssel erstellen"**
5. Wähle **JSON** Format
6. Klicke **"Erstellen"**
7. Eine `credentials.json` Datei wird automatisch heruntergeladen

**Wichtig**: Diese Datei enthält sensible Zugangsdaten! Nicht mit anderen teilen!

---

## Schritt 5: Credentials ins Projekt kopieren

1. Verschiebe die heruntergeladene Datei nach:
   ```
   /Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/lovelane_content_generator/credentials.json
   ```

2. Oder per Terminal:
   ```bash
   mv ~/Downloads/lovelane-content-generator-*.json \
      /Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/lovelane_content_generator/credentials.json
   ```

---

## Schritt 6: Google Sheet mit Service Account teilen

1. Öffne dein Google Sheet: **"Themeninseln_Topic islands_App Content"**
2. Klicke oben rechts auf **"Teilen"**
3. **E-Mail-Adresse des Service Accounts einfügen**:
   - Öffne `credentials.json` in einem Texteditor
   - Suche nach `"client_email":`
   - Kopiere die E-Mail (z.B. `lovelane-content-uploader@...iam.gserviceaccount.com`)
   - Füge sie im Teilen-Dialog ein
4. **Berechtigung**: `Bearbeiter` (Editor)
5. **Benachrichtigung**: Haken raus bei "Personen benachrichtigen"
6. Klicke **"Teilen"**

---

## Schritt 7: Sheet ID ermitteln

1. Öffne dein Google Sheet
2. Schau in die URL:
   ```
   https://docs.google.com/spreadsheets/d/SHEET_ID_HIER/edit
   ```
3. Kopiere die **Sheet ID** (der lange String zwischen `/d/` und `/edit`)

4. Füge sie in deine `.env` Datei ein:
   ```bash
   GOOGLE_SHEET_ID=deine-sheet-id-hier
   ```

---

## Schritt 8: Verbindung testen

1. Terminal öffnen:
   ```bash
   cd /Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/lovelane_content_generator
   python3 cli.py verify-sheets
   ```

2. **Erwartetes Ergebnis**:
   ```
   ✓ Connection successful!
   Workbook: Themeninseln_Topic islands_App Content
   Sheets found: 50+
   Has csv_Talk: ✓
   ```

---

## Troubleshooting

### ❌ "Permission denied"
- **Lösung**: Sheet wurde nicht mit Service Account Email geteilt
- Gehe zu Schritt 6 und prüfe die E-Mail-Adresse

### ❌ "credentials.json not found"
- **Lösung**: Datei am falschen Ort
- Prüfe Pfad: `ls credentials.json`

### ❌ "Invalid credentials"
- **Lösung**: Falsches Projekt oder altes credentials.json
- Lösche credentials.json und erstelle neues (Schritt 4)

### ❌ "Spreadsheet not found"
- **Lösung**: Falsche Sheet ID in .env
- Prüfe Sheet ID (Schritt 7)

---

## Sicherheitshinweise

✅ **DO**:
- credentials.json im Projekt-Ordner speichern
- credentials.json in .gitignore (ist bereits drin)
- Nur mit vertrauenswürdigen Service Accounts teilen

❌ **DON'T**:
- credentials.json NICHT ins Git Repository committen
- credentials.json NICHT öffentlich teilen
- Service Account Email NICHT mit anderen teilen

---

## Fertig!

Du kannst jetzt Content automatisch ins Google Sheet hochladen:

```bash
# Content generieren
python3 cli.py generate --type Talk --count 10

# Reviewen
python3 cli.py review data/staging/talk_*.json

# Uploaden
python3 cli.py upload data/staging/talk_*_approved.json
```

Bei Problemen: Prüfe die Logs in `logs/`
