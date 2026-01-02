"""
Google Sheets client for Lovelane content upload
"""
import logging
import re
from typing import List, Dict, Optional
from pathlib import Path
import gspread
from google.oauth2.service_account import Credentials

from config.settings import GOOGLE_CREDENTIALS_PATH, GOOGLE_SHEET_ID, SHEET_INSERT_MARKER

logger = logging.getLogger(__name__)


class SheetsClient:
    """Client for interacting with Google Sheets"""

    # Google Sheets API scopes
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive'
    ]

    # Sheet name mappings
    SHEET_NAMES = {
        'Talk': 'csv_Talk',
        'LoveFact': 'csv_LoveFact_contentsplit',
        'Challenges': 'csv_Challenges',
        'Quiz': 'csv_Quiz',
        'QuizResultsCategory': 'csv_QuizResultsCategory',
        'CardDeck': 'csv_CardDeck_map',
        'Maps': 'Maps_overall'
    }

    def __init__(self, credentials_path: Optional[str] = None, sheet_id: Optional[str] = None):
        """
        Initialize Google Sheets client

        Args:
            credentials_path: Path to service account credentials JSON
            sheet_id: Google Sheet ID (from URL)
        """
        self.credentials_path = credentials_path or GOOGLE_CREDENTIALS_PATH
        self.sheet_id = sheet_id or GOOGLE_SHEET_ID

        if not self.sheet_id:
            raise ValueError("GOOGLE_SHEET_ID not set in .env")

        if not Path(self.credentials_path).exists():
            raise FileNotFoundError(f"Credentials not found: {self.credentials_path}")

        self._client = None
        self._workbook = None

    def connect(self):
        """Establish connection to Google Sheets"""
        logger.info(f"Connecting to Google Sheets with credentials: {self.credentials_path}")

        # Load credentials
        creds = Credentials.from_service_account_file(
            self.credentials_path,
            scopes=self.SCOPES
        )

        # Create client
        self._client = gspread.authorize(creds)

        # Open workbook
        self._workbook = self._client.open_by_key(self.sheet_id)

        logger.info(f"Connected to workbook: {self._workbook.title}")

    def verify_connection(self) -> Dict:
        """
        Verify connection and permissions

        Returns:
            Dict with connection info and status
        """
        if not self._client:
            self.connect()

        # Get workbook info
        info = {
            'connected': True,
            'workbook_title': self._workbook.title,
            'workbook_id': self._workbook.id,
            'worksheets': []
        }

        # List all worksheets
        worksheets = self._workbook.worksheets()
        info['worksheet_count'] = len(worksheets)

        # Check for our required sheets
        sheet_names = [ws.title for ws in worksheets]
        for content_type, sheet_name in self.SHEET_NAMES.items():
            info['worksheets'].append({
                'content_type': content_type,
                'sheet_name': sheet_name,
                'exists': sheet_name in sheet_names
            })

        logger.info(f"Verification complete: {len(worksheets)} sheets found")
        return info

    def get_worksheet(self, content_type: str):
        """
        Get worksheet for content type

        Args:
            content_type: One of 'Talk', 'LoveFact', 'Challenges', 'Quiz', 'CardDeck'

        Returns:
            gspread.Worksheet object
        """
        if not self._workbook:
            self.connect()

        sheet_name = self.SHEET_NAMES.get(content_type)
        if not sheet_name:
            raise ValueError(f"Unknown content type: {content_type}")

        try:
            worksheet = self._workbook.worksheet(sheet_name)
            logger.info(f"Opened worksheet: {sheet_name}")
            return worksheet
        except gspread.WorksheetNotFound:
            raise ValueError(f"Worksheet not found: {sheet_name}")

    def get_existing_data(self, content_type: str) -> List[Dict]:
        """
        Get all existing data from a worksheet

        Args:
            content_type: Content type to fetch

        Returns:
            List of dicts with all rows
        """
        worksheet = self.get_worksheet(content_type)

        # Get all records (first row as headers)
        records = worksheet.get_all_records()

        logger.info(f"Fetched {len(records)} existing records from {content_type}")
        return records

    def get_next_id(self, content_type: str) -> int:
        """
        Get next available ID for content type

        Args:
            content_type: Content type

        Returns:
            Next ID number
        """
        worksheet = self.get_worksheet(content_type)

        # Get all values from ID column (column A)
        id_column = worksheet.col_values(1)

        # Filter out header and empty values
        ids = []
        for value in id_column[1:]:  # Skip header
            if value and value.strip():
                try:
                    # Extract numeric part from IDs like "Talk_001"
                    if '_' in value:
                        num = int(value.split('_')[-1])
                        ids.append(num)
                except ValueError:
                    continue

        next_id = max(ids) + 1 if ids else 1
        logger.info(f"Next ID for {content_type}: {next_id}")
        return next_id

    def get_last_filled_row(self, content_type: str) -> int:
        """
        Find the last row that has content ID (column B, not export flag)

        Args:
            content_type: Content type

        Returns:
            Row number of last filled row
        """
        worksheet = self.get_worksheet(content_type)

        # Get all values from column B (ID column: Talk_ID, Ch_ID, etc.)
        # Column 2 in gspread = Column B (1-indexed)
        id_column = worksheet.col_values(2)

        # Find last non-empty cell with actual content ID
        last_row = 0
        for i, value in enumerate(id_column, start=1):
            if value and value.strip() and not value.startswith('('):  # Skip comments like "(should be..."
                # Check if it looks like a content ID (starts with content type prefix)
                if '_' in value or content_type.lower() in value.lower():
                    last_row = i

        logger.info(f"Last filled row with ID in {content_type}: {last_row}")
        return last_row

    def copy_row_formatting(self, worksheet, source_row: int, target_rows: List[int]):
        """
        Copy formatting from source row to target rows

        Args:
            worksheet: Worksheet object
            source_row: Row number to copy formatting from
            target_rows: List of row numbers to apply formatting to
        """
        try:
            # Use batch update to copy formatting
            spreadsheet = self._workbook
            sheet_id = worksheet.id

            requests = []
            for target_row in target_rows:
                # Copy format from source_row to target_row
                requests.append({
                    'copyPaste': {
                        'source': {
                            'sheetId': sheet_id,
                            'startRowIndex': source_row - 1,
                            'endRowIndex': source_row,
                            'startColumnIndex': 0,
                            'endColumnIndex': 26  # All columns
                        },
                        'destination': {
                            'sheetId': sheet_id,
                            'startRowIndex': target_row - 1,
                            'endRowIndex': target_row,
                            'startColumnIndex': 0,
                            'endColumnIndex': 26
                        },
                        'pasteType': 'PASTE_FORMAT'
                    }
                })

            # Execute batch update
            spreadsheet.batch_update({'requests': requests})
            logger.info(f"Copied formatting from row {source_row} to {len(target_rows)} rows")

        except Exception as e:
            logger.warning(f"Could not copy formatting: {e}")

    def find_marker_position(self, content_type: str, marker: str = None) -> Optional[int]:
        """
        Find row position of insertion marker

        Args:
            content_type: Content type
            marker: Marker string to look for (defaults to SHEET_INSERT_MARKER from settings)

        Returns:
            Row number where marker is found, or None if not found
        """
        if marker is None:
            marker = SHEET_INSERT_MARKER

        worksheet = self.get_worksheet(content_type)

        # Get all values in first column (where markers would be)
        first_col = worksheet.col_values(1)

        # Search for marker
        for i, value in enumerate(first_col, start=1):
            if value and str(value).strip() == marker:
                logger.info(f"Found marker '{marker}' at row {i} in {content_type}")
                return i

        logger.info(f"No marker '{marker}' found in {content_type}, will append at end")
        return None

    def append_rows(self, content_type: str, rows: List[List], use_marker: bool = True) -> int:
        """
        Append rows right after the last filled row or at marker position

        Args:
            content_type: Content type
            rows: List of rows (each row is a list of values)
            use_marker: If True, look for insertion marker first (default: True)

        Returns:
            Number of rows appended
        """
        worksheet = self.get_worksheet(content_type)

        # Try to find marker position first (if enabled)
        insert_row = None
        if use_marker:
            marker_row = self.find_marker_position(content_type)
            if marker_row:
                insert_row = marker_row
                logger.info(f"Inserting at marker position: row {insert_row}")

        # If no marker found or marker disabled, use last filled row
        if insert_row is None:
            last_row = self.get_last_filled_row(content_type)
            insert_row = last_row + 1
            logger.info(f"Inserting after last filled row: row {insert_row}")

        # Check if we need to expand the sheet
        current_row_count = worksheet.row_count
        rows_needed = insert_row + len(rows) - 1

        if rows_needed > current_row_count:
            # Expand sheet to accommodate new rows
            new_row_count = rows_needed + 100  # Add buffer
            worksheet.resize(rows=new_row_count)
            logger.info(f"Expanded sheet from {current_row_count} to {new_row_count} rows")

        # Update range (insert all rows at once)
        start_cell = f"A{insert_row}"
        worksheet.update(start_cell, rows, value_input_option='USER_ENTERED')

        # Copy formatting from a previous data row (row 5 is first data row after headers)
        # This ensures background color and other formatting matches existing content
        source_format_row = 5  # First data row with proper formatting
        target_format_rows = list(range(insert_row, insert_row + len(rows)))
        self.copy_row_formatting(worksheet, source_format_row, target_format_rows)

        logger.info(f"Inserted {len(rows)} rows at row {insert_row} in {content_type}")
        return len(rows)

    def format_talk_row(self, item: Dict, existing_ids: List[str]) -> List:
        """
        Format a Talk item into a Google Sheets row

        Args:
            item: Dict with 'de' and 'en' keys
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of values for row (8 columns)
        """
        # Generate descriptive ID from English question (preferred for IDs)
        talk_id = self.generate_descriptive_id('Talk', item.get('en', item['de']), existing_ids, english_title=item.get('en'))

        return [
            'Yes',                   # Col 1: Use for csv export
            talk_id,                 # Col 2: Talk_ID (descriptive)
            item['de'],              # Col 3: DE_Talk_Question
            item['en'],              # Col 4: EN_Talk_Question
            '',                      # Col 5: DE_Talk_Image_ID (empty)
            '',                      # Col 6: EN_Talk_Image_ID (empty)
            'Top',                   # Col 7: contentTitlePosition (default: "Top", use "Bottom" only if specific picture needed)
            ''                       # Col 8: Comment_internal_use (empty)
        ]

    def upload_talk_content(self, items: List[Dict]) -> Dict:
        """
        Upload Talk content to Google Sheets

        Args:
            items: List of Talk items with 'de' and 'en' keys

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} Talk items...")

        # Get existing IDs and questions to avoid collisions and duplicates
        existing_ids = self.get_existing_ids('Talk')

        # Get existing questions to check for duplicates
        worksheet = self.get_worksheet('Talk')
        existing_questions = set()
        try:
            all_values = worksheet.get_all_values()
            for row in all_values[1:]:  # Skip header
                if len(row) > 2 and row[2]:  # DE question in column 3
                    existing_questions.add(row[2].strip())
        except:
            pass

        # Format rows (only one row per Talk question)
        rows = []
        generated_ids = []
        for item in items:
            # Check for duplicate question
            de_question = item.get('de', '').strip()
            if de_question in existing_questions:
                logger.warning(f"Skipping duplicate Talk question: {de_question[:50]}...")
                continue
                
            row = self.format_talk_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch
            existing_questions.add(de_question)  # Track uploaded question

        # Upload (only if we have rows to upload)
        if not rows:
            logger.warning("No new Talk items to upload (all duplicates)")
            count = 0
        else:
            count = self.append_rows('Talk', rows)

        summary = {
            'content_type': 'Talk',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def generate_descriptive_id(self, prefix: str, title: str, existing_ids: List[str], english_title: str = None) -> str:
        """
        Generate descriptive ID from title using English words (e.g., "Ch_GratitudeJournal")

        Args:
            prefix: ID prefix (e.g., "Ch", "Talk", "LF")
            title: Content title (can be any language, but English preferred)
            existing_ids: List of existing IDs to avoid collisions
            english_title: Optional English title (preferred for ID generation)

        Returns:
            Unique descriptive ID
        """
        # Prefer English title if provided
        source_title = english_title if english_title else title
        if not source_title:
            source_title = prefix

        # Normalize to ASCII (strip umlauts/accents) and remove non alphanumerics
        ascii_title = source_title.encode('ascii', 'ignore').decode('ascii')
        if not ascii_title.strip():
            ascii_title = source_title  # fallback if everything was stripped

        common_words = {
            'der', 'die', 'das', 'ein', 'eine', 'für', 'mit', 'von', 'zu', 'im', 'am', 'und', 'oder',
            'the', 'a', 'an', 'for', 'with', 'of', 'to', 'in', 'on', 'and', 'or', 'is', 'are', 'was', 'were',
            'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'should',
            'could', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'what', 'which',
            'who', 'whom', 'where', 'when', 'why', 'how'
        }

        # Clean title: keep only ASCII letters/digits/spaces
        clean_title = re.sub(r'[^A-Za-z0-9 ]+', ' ', ascii_title)
        words = clean_title.split()

        # Filter and capitalize (prefer non-common words)
        filtered_words = [w.capitalize() for w in words if w.lower() not in common_words][:3]

        # If too generic (e.g., only one word), pull more words to make it specific to the activity
        if len(filtered_words) < 2:
            fallback_words = [w.capitalize() for w in words][:3]
            for w in fallback_words:
                if len(filtered_words) >= 3:
                    break
                if w not in filtered_words:
                    filtered_words.append(w)

        # Ensure at least two tokens to encode topic specificity
        if len(filtered_words) < 2:
            filtered_words.append('Topic')

        # Create ID (English-only, ASCII)
        id_suffix = ''.join(filtered_words) or 'Item'
        base_id = f"{prefix}_{id_suffix}"

        # Ensure uniqueness
        counter = 1
        unique_id = base_id
        while unique_id in existing_ids:
            unique_id = f"{base_id}_{counter}"
            counter += 1

        return unique_id

    def format_text_for_sheets(self, text: str) -> str:
        """
        Format text for Google Sheets: replace newlines with two spaces + newline.
        
        CRITICAL RULE 1 - Two Spaces Before Newlines:
        All text content uploaded to Google Sheets (csv_QuizResultsCategory,
        csv_LoveFact_contentsplit, csv_Quiz, csv_Challenges, csv_CardDeck_map) MUST have
        two spaces at the end of each line before a newline/paragraph break. This is
        required for Google Sheets to properly render line breaks and paragraphs.
        
        CRITICAL RULE 2 - German Gendering:
        All German content MUST use inclusive gendering:
        - "Partner" → "Partner:in"
        - "deinen Partner" → "deine:n Partner:in"
        - "deinem Partner" → "deine:m Partner:in"
        - Articles: "Der/die Partner:in" (slash format)
        - Possessive pronouns: "dein:e Partner:in" (colon format)
        
        ADDITIONAL FORMATTING RULES:
        - Emojis: Two spaces before and after emojis (e.g., "Text  🎉  more text")
        - Bullet points: Two spaces after "-" when used as bullet at start of line (e.g., "-  Text here")
        
        This function ensures that any \n character is preceded by two spaces (  \n).
        This formatting is applied to ALL text fields in:
        - Quiz result category descriptions (single person and comparison screen)
        - LoveFact step content and titles
        - Quiz intro body text
        - Challenge descriptions
        - CardDeck intro text and card descriptions
        
        NOTE: This function handles the two-space rule automatically. German gendering must
        be ensured in translation/generation prompts (see CONTENT_FORMATTING_GUIDE.md).
        
        Args:
            text: Text with \n newlines
            
        Returns:
            Text with two spaces before each newline (  \n)
        """
        if not text:
            return text
        # Replace \n with two spaces + \n for proper paragraph breaks in Google Sheets
        # This is CRITICAL - Google Sheets requires two spaces before a newline to create a paragraph break
        return text.replace('\n', '  \n')

    def get_existing_ids(self, content_type: str) -> List[str]:
        """Get all existing IDs from a worksheet"""
        worksheet = self.get_worksheet(content_type)
        id_column = worksheet.col_values(2)  # Column B

        existing_ids = []
        for value in id_column:
            if value and value.strip() and not value.startswith('(') and '_' in value:
                existing_ids.append(value)

        return existing_ids

    def format_challenge_row(self, item: Dict, existing_ids: List[str]) -> List:
        """
        Format a Challenge item into a Google Sheets row

        Args:
            item: Dict with challenge fields
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of values for row (17 columns)
        """
        # Generate descriptive ID from English title (preferred)
        english_title = item.get('en_title', '')
        title = item.get('de_title', '') or english_title
        challenge_id = self.generate_descriptive_id('Ch', title, existing_ids, english_title=english_title)

        return [
            'Yes',                              # Col 1: Use for csv export
            challenge_id,                       # Col 2: Challenge_ID (descriptive)
            item.get('de_title', ''),           # Col 3: DE_Challenge_Title
            item.get('de_subtitle', ''),        # Col 4: DE_Challenge_Subtitle
            item.get('de_link', ''),            # Col 5: DE_Challenge_Link
            item.get('de_execution_time', ''),  # Col 6: DE_Challenge_ExecutionTime
            item.get('de_description_title', ''),  # Col 7: DE_Challenge_Description_Title
            self.format_text_for_sheets(item.get('de_description', '')),     # Col 8: DE_Challenge_Description_Text
            item.get('en_title', ''),           # Col 9: EN_Challenge_Title
            item.get('en_subtitle', ''),        # Col 10: EN_Challenge_Subtitle
            item.get('en_link', ''),            # Col 11: EN_Challenge_Link
            item.get('en_execution_time', ''),  # Col 12: EN_Challenge_ExecutionTime
            item.get('en_description_title', ''),  # Col 13: EN_Challenge_Description_Title
            self.format_text_for_sheets(item.get('en_description', '')),     # Col 14: EN_Challenge_Description_Text
            '',                                 # Col 15: DE_Challenge_Image_ID (empty)
            '',                                 # Col 16: EN_Challenge_Image_ID (empty)
            ''                                  # Col 17: Comment_internal_use (empty)
        ]

    def upload_challenges_content(self, items: List[Dict]) -> Dict:
        """
        Upload Challenges content to Google Sheets

        Args:
            items: List of Challenge items with all required fields

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} Challenge items...")

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('Challenges')

        # Format rows
        rows = []
        generated_ids = []
        for item in items:
            row = self.format_challenge_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('Challenges', rows)

        summary = {
            'content_type': 'Challenges',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def get_next_available_column(self, worksheet) -> int:
        """
        Find next available column in csv_LoveFact_contentsplit sheet

        Args:
            worksheet: Worksheet object

        Returns:
            Column number (1-indexed) for next available column
        """
        # Check row 1 (1-indexed) where LoveFact IDs are stored
        try:
            row_1 = worksheet.row_values(1)  # Row 1 in 1-indexed (where IDs are)
        except:
            row_1 = []
        
        # Find last non-empty column with an LF_ ID (skip empty and comment columns)
        last_col = 0
        for i, value in enumerate(row_1, start=1):
            if value and str(value).strip() and 'LF_' in str(value):
                last_col = i
        
        next_col = last_col + 1
        logger.info(f"Next available column: {next_col}")
        return next_col

    def upload_lovefact_content(self, items: List[Dict]) -> Dict:
        """
        Upload LoveFact content to csv_LoveFact_contentsplit sheet (column-based format)

        Args:
            items: List of LoveFact items with contentsplit format fields
                  (contentResultTitle-de, contentStep0Order, contentStep0SubContent0Question-de, etc.)

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} LoveFact items to csv_LoveFact_contentsplit...")

        worksheet = self.get_worksheet('LoveFact')
        
        # Get all rows to build field name to row number mapping
        # In csv_LoveFact_contentsplit:
        # - Row 1 (1-indexed): Contains LoveFact IDs
        # - Each row has field name in Column 1 (Col A)
        # - Values go in the LoveFact's column
        all_rows = worksheet.get_all_values()
        
        # Build map: field_name -> row_number (1-indexed)
        field_to_row = {}
        for row_idx, row in enumerate(all_rows, start=1):
            if len(row) > 0 and row[0]:
                field_name = str(row[0]).strip()
                if field_name:
                    field_to_row[field_name] = row_idx
        
        logger.info(f"Found {len(field_to_row)} field mappings")
        
        # Get existing IDs from row 1 to avoid collisions
        try:
            id_row = worksheet.row_values(1)  # Row 1 in 1-indexed
            existing_ids = [str(v).strip() for v in id_row if v and str(v).strip() 
                          and not str(v).startswith('(') and not str(v).startswith('"')
                          and 'LF_' in str(v)]
        except:
            existing_ids = []
        
        generated_ids = []
        
        for item in items:
            # Generate LoveFact ID from English title (preferred)
            english_title = item.get('contentResultTitle-en', '')
            title = item.get('contentResultTitle-de', '') or english_title
            lovefact_id = self.generate_descriptive_id('LF', title, existing_ids, english_title=english_title)
            existing_ids.append(lovefact_id)
            generated_ids.append(lovefact_id)
            
            # Find next available column
            next_col = self.get_next_available_column(worksheet)
            
            # Build updates: map item fields to row positions
            updates = []
            
            # Row 1: Write LoveFact_ID
            updates.append((1, next_col, lovefact_id))
            
            # Map all fields from item to their row positions
            for key, value in item.items():
                if not value:  # Skip empty values
                    continue
                
                # Find row number for this field
                target_row = field_to_row.get(key)
                
                if target_row:
                    # Format text with two spaces before newlines for proper paragraph breaks
                    if isinstance(value, str) and '\n' in value:
                        value = self.format_text_for_sheets(value)
                    updates.append((target_row, next_col, value))
                else:
                    # Field not found in mapping - log warning but continue
                    logger.warning(f"Field '{key}' not found in sheet structure, skipping")
            
            # Batch update all cells
            for row, col, value in updates:
                worksheet.update_cell(row, col, value)
            
            logger.info(f"Uploaded LoveFact {lovefact_id} to column {next_col} ({len(updates)} fields)")

        summary = {
            'content_type': 'LoveFact',
            'items_uploaded': len(items),
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {len(items)} items (IDs: {', '.join(generated_ids)})")
        return summary

    def format_quiz_rows(self, item: Dict, existing_ids: List[str]) -> List[List]:
        """
        Format a Quiz item into exactly 21 Google Sheets rows
        
        Structure:
        - Row 1: Quiz metadata only (header, body, result title/subtitle) - NO question
        - Rows 2-21: Questions (up to 20 questions), with Order starting at 0 in row 2
        
        CRITICAL RULE - Category Name Matching:
        - Category names in csv_Quiz answer options MUST match EXACTLY with category names in csv_QuizResultsCategory
        - For German content: Use German category names (name-de) from the categories list
        - For English content: Use English category names (name-en) from the categories list
        - These names are used to identify the correct results category for each answer option

        Args:
            item: Dict with quiz fields (de_header, de_questions, etc.) and categories list
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of exactly 21 rows
        """
        # Generate descriptive ID from English header (preferred)
        english_header = item.get('en_header', '')
        header = item.get('de_header', '') or english_header
        quiz_id = self.generate_descriptive_id('Quiz', header, existing_ids, english_title=english_header)

        # Get questions (support up to 20 questions)
        de_questions = item.get('de_questions', [])[:20]
        en_questions = item.get('en_questions', [])[:20]
        
        # Ensure both language lists have the same length
        num_questions = max(len(de_questions), len(en_questions))
        
        rows = []
        
        # Row 1: Quiz metadata only (no question, no order)
        row = [''] * 40
        row[0] = 'Yes'  # Col 1: Use for csv export
        row[1] = quiz_id  # Col 2: Quiz_ID
        # Col 3: Order - empty for row 1
        # Col 4: DE_Quiz_Intro_Image_ID - MUST be empty (do NOT fill with any text)
        row[3] = ''  # Col 4: DE_Quiz_Intro_Image_ID (empty - CRITICAL: keep empty)
        
        # Quiz metadata (DE)
        row[4] = item.get('de_header', '')          # Col 5: contentHeader-de
        row[5] = self.format_text_for_sheets(item.get('de_body', ''))            # Col 6: contentbody-de
        row[6] = item.get('de_result_title', '')    # Col 7: contentResultTitle-de
        row[7] = item.get('de_result_subtitle', '') # Col 8: contentResultSubtitle-de
        
        # Quiz metadata (EN)
        row[25] = 'Yes'  # Col 26: Use for csv export (EN section)
        # Note: EN_Quiz_Intro_Image_ID column (if exists) should also be empty - verify column position
        row[26] = item.get('en_header', '')          # Col 27: contentHeader-en
        row[27] = self.format_text_for_sheets(item.get('en_body', ''))            # Col 28: contentbody-en
        row[28] = item.get('en_result_title', '')    # Col 29: contentResultTitle-en
        row[29] = item.get('en_result_subtitle', '') # Col 30: contentResultSubtitle-en
        
        rows.append(row)
        
        # Rows 2-21: Questions (up to 20 questions, order starts at 0)
        for question_idx in range(20):
            row = [''] * 40
            
            # Col 1: Use for csv export
            row[0] = 'Yes'
            
            # Col 2: Quiz_ID (same for all rows)
            row[1] = quiz_id
            
            # Col 3: Order (0, 1, 2, ... 19) - only if question exists
            if question_idx < num_questions:
                row[2] = str(question_idx)
            
            # Col 4: Use for csv export (second flag)
            row[3] = 'Yes'
            
            # Col 9: Question text (DE)
            if question_idx < len(de_questions):
                de_q = de_questions[question_idx]
                row[8] = de_q.get('question_text', '')
                
                # Col 10, 12, 14, 16, 18: Answers (DE)
                # Col 11, 13, 15, 17, 19: Categories (DE)
                # CRITICAL: Category names must match EXACTLY with name-de in csv_QuizResultsCategory
                de_answers = de_q.get('answers', [])[:5]
                categories = item.get('categories', [])
                for ans_idx in range(5):
                    answer_col = 9 + (ans_idx * 2)  # 10, 12, 14, 16, 18
                    category_col = 10 + (ans_idx * 2)  # 11, 13, 15, 17, 19
                    
                    if ans_idx < len(de_answers):
                        # Answer can be string or dict with text and category
                        if isinstance(de_answers[ans_idx], dict):
                            row[answer_col] = de_answers[ans_idx].get('text', '')
                            # Use German category name (name-de) - must match csv_QuizResultsCategory exactly
                            category_name = de_answers[ans_idx].get('category', '')
                            # If category name provided, try to find matching category in categories list
                            if category_name and categories:
                                for cat in categories:
                                    # Match by name-de (German name) or by partial match
                                    if cat.get('name-de', '') == category_name or category_name in cat.get('name-de', ''):
                                        category_name = cat.get('name-de', '')
                                        break
                            row[category_col] = category_name
                    else:
                            row[answer_col] = str(de_answers[ans_idx])
            
            # Col 26: Use for csv export (EN section)
            row[25] = 'Yes'
            
            # Col 31: Question text (EN)
            if question_idx < len(en_questions):
                en_q = en_questions[question_idx]
                row[30] = en_q.get('question_text', '')
                
                # Col 32, 34, 36, 38, 40: Answers (EN)
                # Col 33, 35, 37, 39: Categories (EN)
                # CRITICAL: Category names must match EXACTLY with name-en in csv_QuizResultsCategory
                en_answers = en_q.get('answers', [])[:5]
                categories = item.get('categories', [])
                for ans_idx in range(5):
                    answer_col = 31 + (ans_idx * 2)  # 32, 34, 36, 38, 40
                    category_col = 32 + (ans_idx * 2)  # 33, 35, 37, 39
                    
                    if ans_idx < len(en_answers):
                        # Answer can be string or dict with text and category
                        if isinstance(en_answers[ans_idx], dict):
                            row[answer_col] = en_answers[ans_idx].get('text', '')
                            # Use English category name (name-en) - must match csv_QuizResultsCategory exactly
                            category_name = en_answers[ans_idx].get('category', '')
                            # If category name provided, try to find matching category in categories list
                            if category_name and categories:
                                for cat in categories:
                                    # Match by name-en (English name) or by partial match
                                    if cat.get('name-en', '') == category_name or category_name in cat.get('name-en', ''):
                                        category_name = cat.get('name-en', '')
                                        break
                            row[category_col] = category_name
                    else:
                            row[answer_col] = str(en_answers[ans_idx])
            
            rows.append(row)
        
        return rows

    def upload_quiz_content(self, items: List[Dict]) -> Dict:
        """
        Upload Quiz content to Google Sheets
        
        Each Quiz occupies exactly 21 rows:
        - Row 1: Quiz metadata (header, body, result title/subtitle) - no question
        - Rows 2-21: Questions (up to 20 questions), with Order starting at 0 in row 2

        Args:
            items: List of Quiz items with all required fields

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} Quiz items...")

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('Quiz')

        # Format rows (21 rows per quiz)
        all_rows = []
        generated_ids = []
        quiz_items_with_ids = []  # Track (item, quiz_id) pairs for category upload
        
        for item in items:
            quiz_rows = self.format_quiz_rows(item, existing_ids)
            if len(quiz_rows) != 21:
                logger.warning(f"Quiz {item.get('de_header', 'unknown')} has {len(quiz_rows)} rows, expected 21")
            all_rows.extend(quiz_rows)
            if quiz_rows:
                quiz_id = quiz_rows[0][1]  # ID is in column 2
                generated_ids.append(quiz_id)
                existing_ids.append(quiz_id)  # Add to existing to avoid duplicates in batch
                quiz_items_with_ids.append((item, quiz_id))

        # Upload all rows
        count = self.append_rows('Quiz', all_rows)

        # Also upload Quiz Results Categories if they exist
        category_summaries = []
        for item, quiz_id in quiz_items_with_ids:
            # Check if item has categories
            categories = item.get('categories', [])
            if categories:
                cat_summary = self.upload_quiz_results_category_content(quiz_id, categories)
                category_summaries.append(cat_summary)

        summary = {
            'content_type': 'Quiz',
            'items_uploaded': len(items),  # Number of quizzes
            'rows_uploaded': count,  # Number of rows (should be 21 * number of quizzes)
            'generated_ids': generated_ids,
            'categories_uploaded': len(category_summaries)
        }

        logger.info(f"Upload complete: {len(items)} quizzes, {count} rows total, {len(category_summaries)} sets of categories (IDs: {', '.join(generated_ids)})")
        return summary

    def format_quiz_results_category_row(self, quiz_id: str, category: Dict) -> List:
        """
        Format a Quiz Results Category into a Google Sheets row
        
        Structure:
        - Col 1: Use for csv export (Yes)
        - Col 2: Quiz_ID
        - Col 3: Category name (DE)
        - Col 4-8: Single Person Results Text1-5 (DE) - shown when one person completes quiz
        - Col 9-13: Compare Categories Text1-5 (DE) - shown when both partners complete quiz (dealing with differences)
        - Col 14: Category name (EN)
        - Col 15-19: Single Person Results Text1-5 (EN)
        - Col 20-24: Compare Categories Text1-5 (EN)
        
        Args:
            quiz_id: Quiz ID this category belongs to
            category: Dict with category fields:
                - name-de, name-en: Category names
                - text1-de, text2-de, text3-de: Single person results (DE)
                - text1-en, text2-en, text3-en: Single person results (EN)
                - compare-text1-de, compare-text2-de, compare-text3-de: Comparison screen (DE)
                - compare-text1-en, compare-text2-en, compare-text3-en: Comparison screen (EN)

        Returns:
            List of values for row (25+ columns)
        """
        # Build row with 25 columns (based on sheet structure)
        row = [''] * 25
        
        # Col 1: Use for csv export
        row[0] = 'Yes'
        
        # Col 2: Quiz_ID
        row[1] = quiz_id
        
        # Col 3: Category name (DE)
        row[2] = category.get('name-de', '')
        
        # Col 4-8: Single Person Results Text1-5 (DE)
        # These are shown when only one person has completed the quiz
        # Format text with two spaces before newlines for proper paragraph breaks
        row[3] = self.format_text_for_sheets(category.get('text1-de', ''))  # Col 4: DE_Quiz_Results_Category_Text1
        row[4] = self.format_text_for_sheets(category.get('text2-de', ''))  # Col 5: DE_Quiz_Results_Category_Text2
        row[5] = self.format_text_for_sheets(category.get('text3-de', ''))  # Col 6: DE_Quiz_Results_Category_Text3
        row[6] = self.format_text_for_sheets(category.get('text4-de', ''))  # Col 7: DE_Quiz_Results_Category_Text4 (optional)
        row[7] = self.format_text_for_sheets(category.get('text5-de', ''))  # Col 8: DE_Quiz_Results_Category_Text5 (optional)
        
        # Col 9-13: Compare Categories Text1-5 (DE)
        # These are shown when both partners have completed the quiz - focus on understanding differences
        row[8] = self.format_text_for_sheets(category.get('compare-text1-de', ''))  # Col 9: DE_Quiz_Results screen_Compare_Categories_Text1
        row[9] = self.format_text_for_sheets(category.get('compare-text2-de', ''))  # Col 10: DE_Quiz_Results screen_Compare_Categories_Text2
        row[10] = self.format_text_for_sheets(category.get('compare-text3-de', ''))  # Col 11: DE_Quiz_Results screen_Compare_Categories_Text3
        row[11] = self.format_text_for_sheets(category.get('compare-text4-de', ''))  # Col 12: DE_Quiz_Results screen_Compare_Categories_Text4 (optional)
        row[12] = self.format_text_for_sheets(category.get('compare-text5-de', ''))  # Col 13: DE_Quiz_Results screen_Compare_Categories_Text5 (optional)
        
        # Col 14: Category name (EN)
        row[13] = category.get('name-en', '')
        
        # Col 15-19: Single Person Results Text1-5 (EN)
        row[14] = self.format_text_for_sheets(category.get('text1-en', ''))  # Col 15: EN_Quiz_Results_Category_Text1
        row[15] = self.format_text_for_sheets(category.get('text2-en', ''))  # Col 16: EN_Quiz_Results_Category_Text2
        row[16] = self.format_text_for_sheets(category.get('text3-en', ''))  # Col 17: EN_Quiz_Results_Category_Text3
        row[17] = self.format_text_for_sheets(category.get('text4-en', ''))  # Col 18: EN_Quiz_Results_Category_Text4 (optional)
        row[18] = self.format_text_for_sheets(category.get('text5-en', ''))  # Col 19: EN_Quiz_Results_Category_Text5 (optional)
        
        # Col 20-24: Compare Categories Text1-5 (EN)
        row[19] = self.format_text_for_sheets(category.get('compare-text1-en', ''))  # Col 20: EN_Quiz_Results screen_Compare_Categories_Text1
        row[20] = self.format_text_for_sheets(category.get('compare-text2-en', ''))  # Col 21: EN_Quiz_Results screen_Compare_Categories_Text2
        row[21] = self.format_text_for_sheets(category.get('compare-text3-en', ''))  # Col 22: EN_Quiz_Results screen_Compare_Categories_Text3
        row[22] = self.format_text_for_sheets(category.get('compare-text4-en', ''))  # Col 23: EN_Quiz_Results screen_Compare_Categories_Text4 (optional)
        row[23] = self.format_text_for_sheets(category.get('compare-text5-en', ''))  # Col 24: EN_Quiz_Results screen_Compare_Categories_Text5 (optional)
        
        return row

    def upload_quiz_results_category_content(self, quiz_id: str, categories: List[Dict]) -> Dict:
        """
        Upload Quiz Results Category content to Google Sheets
        
        Args:
            quiz_id: Quiz ID these categories belong to
            categories: List of category dicts with name-de, name-en, text1-de, etc.

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(categories)} Quiz Results Categories for Quiz {quiz_id}...")

        # Format rows (one row per category)
        rows = []
        for category in categories:
            row = self.format_quiz_results_category_row(quiz_id, category)
            rows.append(row)

        # Upload all rows
        count = self.append_rows('QuizResultsCategory', rows)

        summary = {
            'content_type': 'QuizResultsCategory',
            'quiz_id': quiz_id,
            'categories_uploaded': count,
            'rows_uploaded': count
        }

        logger.info(f"Upload complete: {count} categories for Quiz {quiz_id}")
        return summary

    def format_carddeck_rows(self, item: Dict, existing_ids: List[str]) -> List[List]:
        """
        Format a CardDeck item into exactly 29 Google Sheets rows
        
        Structure:
        - Row 1: Deck header (deck info: title, intro, category, etc.) - no card data, no Screen_Sequence
        - Rows 2-29: One card per row (same deck ID)
          - Screen_Sequence starts at 0 in row 2, increments for each card
          - Stops counting when cards run out (empty rows have no Screen_Sequence number)

        Args:
            item: Dict with carddeck fields
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of exactly 29 rows
        """
        # Generate descriptive ID from English title (fallback to DE)
        deck_id = self.generate_descriptive_id(
            'Cards',
            item.get('de_title', ''),
            existing_ids,
            english_title=item.get('en_title', '')
        )

        # Get cards (max 28 cards since row 1 is header)
        de_cards = item.get('de_cards', [])[:28]  # Max 28 cards (rows 2-29)
        en_cards = item.get('en_cards', [])[:28]
        num_cards = max(len(de_cards), len(en_cards))

        # Determine category and subcategory
        category_de = item.get('category', '')
        subcategory_de = item.get('subcategory', '')
        category_en = item.get('category_en', category_de)
        subcategory_en = item.get('subcategory_en', subcategory_de)
        
        # Calculate chillies ONLY if category is "Intimität & Sex"
        # Otherwise leave empty
        avg_chillies = ''
        if category_de == 'Intimität & Sex' and de_cards:
            avg_chillies = round(sum(card.get('chillies', 0) for card in de_cards) / len(de_cards))

        # Determine deck settings (apply to ALL rows)
        deck_type = 'Map'  # Always "Map" for all card decks
        solo_couple = item.get('is_solo', 'YesNoCouple')  # Default to 'YesNoCouple'
        filter_category = item.get('filter_categories', 'matchedVV;noMatch')  # Default for couple decks
        title_position = item.get('title_position', 'Top')  # Default to 'Top'

        rows = []
        
        # Helper function to create a base row with deck ID and common fields
        def create_base_row():
            row = [''] * 100
            row[0] = 'Yes'  # Col 1: Use for csv export
            row[1] = deck_id  # Col 2: Card Deck ID (same for all 29 rows)
            row[2] = avg_chillies  # Col 3: Chillies (empty if not intimacy/sex, or number if it is)
            row[3] = deck_type  # Col 4: Type (always "Map")
            row[4] = solo_couple  # Col 5: SoloCouple (default "YesNoCouple")
            row[5] = filter_category  # Col 6: FilterCategory
            row[6] = title_position  # Col 7: Top/Bottom (default "Top")
            return row
        
        # Row 1: Deck header (deck info, no card data, no Screen_Sequence)
        header_row = create_base_row()
        # Col 8: Screen_Sequence - empty for header row
        header_row[7] = ''  # Col 8: Screen_Sequence (empty for header)
        header_row[8] = category_de  # Col 9: Category (DE)
        header_row[9] = subcategory_de  # Col 10: SubCategory (DE)
        header_row[10] = item.get('image_de', '')  # Col 11: image.de
        header_row[11] = item.get('de_title', '')  # Col 12: title.de
        header_row[12] = item.get('de_short_text', '')  # Col 13: shortText.de
        header_row[13] = self.format_text_for_sheets(item.get('de_intro', ''))  # Col 14: LongText.de (intro)
        header_row[18] = category_en  # Col 19: Category (EN)
        header_row[19] = subcategory_en  # Col 20: SubCategory (EN)
        header_row[20] = item.get('image_en', '')  # Col 21: image.en
        header_row[21] = item.get('en_title', '')  # Col 22: title.en
        header_row[22] = item.get('en_short_text', '')  # Col 23: shortText.en
        header_row[23] = self.format_text_for_sheets(item.get('en_intro', ''))  # Col 24: LongText.en (intro)
        rows.append(header_row)
        
        # Rows 2-29: One row per card (28 rows total)
        for card_idx in range(28):  # Always create 28 card rows (rows 2-29)
            card_row = create_base_row()  # Same deck ID
            
            # Col 8: Screen_Sequence - only add number if card exists
            if card_idx < num_cards:
                card_row[7] = str(card_idx)  # Col 8: Screen_Sequence (0, 1, 2, ...)
            # If no card, Screen_Sequence stays empty
            
            # Col 15-18: DE card data (title, description, details, image)
            if card_idx < len(de_cards):
                card = de_cards[card_idx]
                card_row[14] = card.get('card_title', '')  # Col 15: cardXXTitle-de
                card_row[15] = self.format_text_for_sheets(card.get('card_description', ''))  # Col 16: cardXXDescription-de
                card_row[16] = ''  # Col 17: cardXXDetails (empty)
                card_row[17] = ''  # Col 18: cardXXImage-de (empty)
            
            # Col 19-20: category/subcategory (same for all cards)
            card_row[18] = category_en  # Col 19: category (EN)
            card_row[19] = subcategory_en  # Col 20: SubCategory (EN)
            
            # Col 25-28: EN card data (title, description, details, image)
            if card_idx < len(en_cards):
                card = en_cards[card_idx]
                card_row[24] = card.get('card_title', '')  # Col 25: cardXXTitle-en
                card_row[25] = self.format_text_for_sheets(card.get('card_description', ''))  # Col 26: cardXXDescription-en
                card_row[26] = ''  # Col 27: cardXXDetails-en (empty)
                card_row[27] = ''  # Col 28: cardXXImage-en (empty)
            
            rows.append(card_row)
        
        return rows

    def upload_carddeck_content(self, items: List[Dict]) -> Dict:
        """
        Upload CardDeck content to Google Sheets

        Args:
            items: List of CardDeck items with all required fields

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} CardDeck items...")

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('CardDeck')

        # Format rows (29 rows per deck: 1 header + 28 card rows)
        all_rows = []
        generated_ids = []
        for item in items:
            deck_rows = self.format_carddeck_rows(item, existing_ids)
            if len(deck_rows) != 29:
                logger.warning(f"CardDeck {item.get('de_title', 'unknown')} has {len(deck_rows)} rows, expected 29")
            all_rows.extend(deck_rows)
            if deck_rows:
                deck_id = deck_rows[0][1]  # ID is in column 2
                generated_ids.append(deck_id)
                existing_ids.append(deck_id)  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('CardDeck', all_rows)

        summary = {
            'content_type': 'CardDeck',
            'items_uploaded': len(items),  # Number of decks
            'rows_uploaded': count,  # Number of rows (should be 29 * number of decks)
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {len(items)} decks, {count} rows total (IDs: {', '.join(generated_ids)})")
        return summary

    def create_map_entry(self, category: str, theme: Dict[str, str], content_types: List[str], 
                         subcategory_de: str = '', subcategory_en: str = '') -> Dict:
        """
        Create entries in Maps_overall for generated content set
        Creates one row per content type (Talk, Love Fact, Quiz, Couple Challenge)

        Args:
            category: Content category (e.g., "Wachstum")
            theme: Theme dict with 'de', 'en', 'description_de', 'description_en' keys
            content_types: List of content types generated
            subcategory_de: German subcategory (e.g., "Gemeinsam wachsen")
            subcategory_en: English subcategory (e.g., "Growing together")

        Returns:
            Summary with created map entry info
        """
        logger.info(f"Creating Maps_overall entries for: {category} - {theme['de']}")

        worksheet = self.get_worksheet('Maps')
        all_values = worksheet.get_all_values()

        # Find last filled row (any row with content, not just "Yes")
        last_filled_row = 0
        for row_idx, row in enumerate(all_values, start=1):
            if row_idx > 2:  # Skip header rows
                has_content = any(str(cell).strip() for cell in row[:15] if cell)
                if has_content:
                    last_filled_row = row_idx

        logger.info(f"Last filled row in Maps_overall: {last_filled_row}")

        # Get next island number from Col 4
        island_numbers = []
        for row_idx, row in enumerate(all_values[2:], start=3):  # Skip headers
            if len(row) > 3:
                island_val = str(row[3]).strip()
                if island_val and island_val.isdigit():
                    island_numbers.append(int(island_val))

        next_island = max(island_numbers) + 1 if island_numbers else 1
        logger.info(f"Next island number: {next_island}")

        # Get category EN mapping
        category_en_map = {
            'Wachstum': 'Growth',
            'Liebe & Verbundenheit': 'Love & Connection',
            'Kommunikation': 'Communication',
            'Intimität & Sex': 'Intimacy & Sex',
            'Wertschätzung': 'Appreciation',
            'Fun': 'Fun',
            'Fun Capybara': 'Fun Capybara'
        }
        category_en = category_en_map.get(category, '')

        # Get actual content IDs from sheets
        content_ids = {}
        
        # Get Talk ID and question (if Talk exists)
        if 'Talk' in content_types:
            talk_sheet = self.get_worksheet('Talk')
            talk_rows = talk_sheet.get_all_values()
            # Find most recent Talk with theme-related content
            for row in reversed(talk_rows):
                if len(row) > 1 and 'Talk_' in str(row[1]):
                    content_ids['Talk'] = row[1]
                    # Get question from Col 3 (DE_Talk_Question)
                    if len(row) > 2:
                        content_ids['Talk_Question_DE'] = row[2]
                    break

        # Get Quiz ID and title (if Quiz exists)
        if 'Quiz' in content_types:
            quiz_sheet = self.get_worksheet('Quiz')
            quiz_rows = quiz_sheet.get_all_values()
            # Find the most recent Quiz header row (Col 4 = "Yes" indicates header row)
            # Quiz_ID appears in all 21 rows, but only header row has "Yes" in Col 4
            for row in reversed(quiz_rows):
                # Check if this is a header row (Col 4 = "Yes") with Quiz_ID
                if (len(row) > 3 and str(row[3]).strip().lower() == 'yes' and
                    len(row) > 1 and 'Quiz_' in str(row[1])):
                    content_ids['Quiz'] = row[1]
                    # Get title from Col 5 (contentHeader-de)
                    if len(row) > 4:
                        content_ids['Quiz_Title_DE'] = row[4]
                    break

        # Get Challenge ID and title (if Challenges exists)
        if 'Challenges' in content_types:
            challenge_sheet = self.get_worksheet('Challenges')
            challenge_rows = challenge_sheet.get_all_values()
            for row in reversed(challenge_rows):
                if len(row) > 1 and 'Ch_' in str(row[1]):
                    content_ids['Challenge'] = row[1]
                    # Get title from Col 3 (DE_Challenge_Title)
                    if len(row) > 2:
                        content_ids['Challenge_Title_DE'] = row[2]
                    break

        # Map content types to Maps_overall item types
        item_type_map = {
            'Talk': 'Talk',
            'LoveFact': 'Love Fact',
            'Quiz': 'Quiz',
            'Challenges': 'Couple Challenge'
        }

        # Create rows for each content type
        rows_to_insert = []
        item_order = 1

        for content_type in ['Talk', 'LoveFact', 'Quiz', 'Challenges']:
            if content_type not in content_types:
                continue

            item_type = item_type_map.get(content_type, content_type)

            # Base row structure (shared across all rows for this island)
            row = [
                'Yes',                    # Col 1: Use for csv export
                '',                       # Col 2: Map ID (empty - don't generate)
                next_island,              # Col 3: Island Order (same as island number)
                next_island,              # Col 4: Island no.
                category,                 # Col 5: category.de
                subcategory_de,           # Col 6: subCategory.de
                category_en,              # Col 7: category.en
                subcategory_en,           # Col 8: subCategory.en
                theme['de'],              # Col 9: topic.de
                theme['en'],              # Col 10: topic.en
                '',                       # Col 11: backgroundImage.de
                '',                       # Col 12: backgroundImage.en
                item_order,               # Col 13: Item Order (1, 2, 3, 4)
                item_type,                # Col 14: Item Type
                '',                       # Col 15: Cards_ID
                '',                       # Col 16: DE_Cards_Deck_Title
                '',                       # Col 17: Quiz_ID
                '',                       # Col 18: DE_Quiz_Intro_Title
                '',                       # Col 19: LoveFact_ID
                '',                       # Col 20: DE_LoveFact_Question
                '',                       # Col 21: Talk_ID
                '',                       # Col 22: DE_Talk_Question
                '',                       # Col 23: Challenge_ID
                ''                        # Col 24: DE_Challenge_Title
            ]

            # Fill content-specific IDs
            if content_type == 'Talk' and 'Talk' in content_ids:
                row[20] = content_ids['Talk']  # Col 21: Talk_ID
                row[21] = content_ids.get('Talk_Question_DE', '')  # Col 22: DE_Talk_Question
            elif content_type == 'Quiz' and 'Quiz' in content_ids:
                row[16] = content_ids['Quiz']  # Col 17: Quiz_ID
                row[17] = content_ids.get('Quiz_Title_DE', '')  # Col 18: DE_Quiz_Intro_Title
            elif content_type == 'LoveFact':
                # LoveFact ID left empty for now (as per user request)
                pass
            elif content_type == 'Challenges' and 'Challenge' in content_ids:
                row[22] = content_ids['Challenge']  # Col 23: Challenge_ID
                row[23] = content_ids.get('Challenge_Title_DE', '')  # Col 24: DE_Challenge_Title

            # Pad row to match sheet width
        while len(row) < 31:
            row.append('')

            rows_to_insert.append(row)
            item_order += 1

        # Insert all rows at once
        if rows_to_insert:
            insert_row = last_filled_row + 1
            worksheet.update(f'A{insert_row}', rows_to_insert, value_input_option='USER_ENTERED')

            # Copy formatting from a previous data row
            source_format_row = 5  # First data row
            format_rows = list(range(insert_row, insert_row + len(rows_to_insert)))
            self.copy_row_formatting(worksheet, source_format_row, format_rows)

            logger.info(f"Created {len(rows_to_insert)} Maps_overall entries starting at row {insert_row}, island {next_island}")

            return {
                'row': insert_row,
                'island': next_island,
                'rows_created': len(rows_to_insert),
                'category': category,
                'theme_de': theme['de'],
                'theme_en': theme['en']
            }
        else:
            logger.warning("No rows to insert for Maps_overall")
            return {
                'row': None,
                'island': next_island,
                'rows_created': 0
            }
