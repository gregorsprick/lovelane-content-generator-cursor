"""
Google Sheets client for Lovelane content upload
"""
import logging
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
        'LoveFact': 'csv_LoveFact',
        'Challenges': 'csv_Challenges',
        'Quiz': 'csv_Quiz',
        'CardDeck': 'csv_CardDeck',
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
        # Generate descriptive ID from German question
        talk_id = self.generate_descriptive_id('Talk', item['de'], existing_ids)

        return [
            'Yes',                   # Col 1: Use for csv export
            talk_id,                 # Col 2: Talk_ID (descriptive)
            item['de'],              # Col 3: DE_Talk_Question
            item['en'],              # Col 4: EN_Talk_Question
            '',                      # Col 5: DE_Talk_Image_ID (empty)
            '',                      # Col 6: EN_Talk_Image_ID (empty)
            '',                      # Col 7: contentTitlePosition (empty)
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

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('Talk')

        # Format rows
        rows = []
        generated_ids = []
        for item in items:
            row = self.format_talk_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('Talk', rows)

        summary = {
            'content_type': 'Talk',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def generate_descriptive_id(self, prefix: str, title: str, existing_ids: List[str]) -> str:
        """
        Generate descriptive ID from title (e.g., "Ch_GratitudeJournal")

        Args:
            prefix: ID prefix (e.g., "Ch", "Talk", "LF")
            title: Content title
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            Unique descriptive ID
        """
        # Remove common words, punctuation, and spaces
        common_words = {'der', 'die', 'das', 'ein', 'eine', 'für', 'mit', 'von', 'zu', 'im', 'am', 'und', 'oder',
                        'the', 'a', 'an', 'for', 'with', 'of', 'to', 'in', 'on', 'and', 'or'}

        # Clean title: remove punctuation, split words
        clean_title = title.replace(':', '').replace('!', '').replace('?', '').replace('.', '').replace(',', '')
        words = clean_title.split()

        # Filter and capitalize
        filtered_words = [w.capitalize() for w in words if w.lower() not in common_words and w.isalnum()][:3]

        if not filtered_words:
            filtered_words = [w.capitalize() for w in words if w.isalnum()][:3]

        # Create ID
        id_suffix = ''.join(filtered_words)
        base_id = f"{prefix}_{id_suffix}"

        # Ensure uniqueness
        counter = 1
        unique_id = base_id
        while unique_id in existing_ids:
            unique_id = f"{base_id}_{counter}"
            counter += 1

        return unique_id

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
        # Generate descriptive ID from title
        challenge_id = self.generate_descriptive_id('Ch', item.get('de_title', ''), existing_ids)

        return [
            'Yes',                              # Col 1: Use for csv export
            challenge_id,                       # Col 2: Challenge_ID (descriptive)
            item.get('de_title', ''),           # Col 3: DE_Challenge_Title
            item.get('de_subtitle', ''),        # Col 4: DE_Challenge_Subtitle
            item.get('de_link', ''),            # Col 5: DE_Challenge_Link
            item.get('de_execution_time', ''),  # Col 6: DE_Challenge_ExecutionTime
            item.get('de_description_title', ''),  # Col 7: DE_Challenge_Description_Title
            item.get('de_description', ''),     # Col 8: DE_Challenge_Description_Text
            item.get('en_title', ''),           # Col 9: EN_Challenge_Title
            item.get('en_subtitle', ''),        # Col 10: EN_Challenge_Subtitle
            item.get('en_link', ''),            # Col 11: EN_Challenge_Link
            item.get('en_execution_time', ''),  # Col 12: EN_Challenge_ExecutionTime
            item.get('en_description_title', ''),  # Col 13: EN_Challenge_Description_Title
            item.get('en_description', ''),     # Col 14: EN_Challenge_Description_Text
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

    def format_lovefact_row(self, item: Dict, existing_ids: List[str]) -> List:
        """
        Format a LoveFact item into a Google Sheets row

        Args:
            item: Dict with LoveFact fields
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of values for row (15 columns)
        """
        # Generate descriptive ID from title
        lovefact_id = self.generate_descriptive_id('LF', item.get('de_title', ''), existing_ids)

        return [
            'Yes',                           # Col 1: Use for csv export
            lovefact_id,                     # Col 2: LoveFact_ID (descriptive)
            item.get('de_title', ''),        # Col 3: DE_LoveFact_Results_TLDR_Title
            item.get('en_title', ''),        # Col 4: EN_LoveFact_Results_TLDR_Title
            item.get('de_subtitle', ''),     # Col 5: DE_LoveFact_Results_TLDR_SubTitle
            item.get('en_subtitle', ''),     # Col 6: EN_LoveFact_Results_TLDR_SubTitle
            '',                              # Col 7: DE_LoveFact_Results_Image_ID (empty)
            '',                              # Col 8: EN_LoveFact_Results_Image_ID (empty)
            '',                              # Col 9: DE_Content (Steps - empty for now)
            '',                              # Col 10: EN_Content (Steps - empty for now)
            item.get('de_content', ''),      # Col 11: DE_LoveFact_Results_TLDR_Content
            item.get('en_content', ''),      # Col 12: EN_LoveFact_Results_TLDR_Content
            '',                              # Col 13: Comic prompt (empty)
            '',                              # Col 14: Comment_TLDR pic (empty)
            ''                               # Col 15: Comment_internal_use (empty)
        ]

    def upload_lovefact_content(self, items: List[Dict]) -> Dict:
        """
        Upload LoveFact content to Google Sheets

        Args:
            items: List of LoveFact items with all required fields

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} LoveFact items...")

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('LoveFact')

        # Format rows
        rows = []
        generated_ids = []
        for item in items:
            row = self.format_lovefact_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('LoveFact', rows)

        summary = {
            'content_type': 'LoveFact',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def format_quiz_row(self, item: Dict, existing_ids: List[str]) -> List:
        """
        Format a Quiz item into a Google Sheets row

        Args:
            item: Dict with quiz fields (de_header, de_questions, etc.)
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of values for row (40+ columns for questions and answers)
        """
        # Generate descriptive ID from header
        quiz_id = self.generate_descriptive_id('Quiz', item.get('de_header', ''), existing_ids)

        # Base row with main fields
        row = [
            'Yes',                              # Col 1: Use for csv export
            quiz_id,                            # Col 2: Quiz ID
            'Yes',                              # Col 3: Use for csv export (second flag)
            item.get('de_header', ''),          # Col 4: DE Header
            item.get('de_body', ''),            # Col 5: DE Body
            item.get('de_result_title', ''),    # Col 6: DE Result Title
            item.get('de_result_subtitle', ''), # Col 7: DE Result Subtitle
        ]

        # Add DE questions and answers (max 6 questions)
        de_questions = item.get('de_questions', [])[:6]
        for i in range(6):
            if i < len(de_questions):
                question = de_questions[i]
                row.append(question.get('question_text', ''))  # Question text
                # Add answers (max 5 per question)
                answers = question.get('answers', [])[:5]
                for j in range(5):
                    if j < len(answers):
                        row.append(answers[j])
                    else:
                        row.append('')  # Empty answer slot
            else:
                # Empty question
                row.append('')  # Question text
                for j in range(5):
                    row.append('')  # Empty answers

        # Add flag for EN section
        row.append('Yes')  # Use for csv export (EN section)

        # Add EN fields
        row.append(item.get('en_header', ''))          # EN Header
        row.append(item.get('en_body', ''))            # EN Body
        row.append(item.get('en_result_title', ''))    # EN Result Title
        row.append(item.get('en_result_subtitle', '')) # EN Result Subtitle

        # Add EN questions and answers
        en_questions = item.get('en_questions', [])[:6]
        for i in range(6):
            if i < len(en_questions):
                question = en_questions[i]
                row.append(question.get('question_text', ''))
                answers = question.get('answers', [])[:5]
                for j in range(5):
                    if j < len(answers):
                        row.append(answers[j])
                    else:
                        row.append('')
            else:
                row.append('')
                for j in range(5):
                    row.append('')

        return row

    def upload_quiz_content(self, items: List[Dict]) -> Dict:
        """
        Upload Quiz content to Google Sheets

        Args:
            items: List of Quiz items with all required fields

        Returns:
            Upload summary
        """
        logger.info(f"Uploading {len(items)} Quiz items...")

        # Get existing IDs to avoid collisions
        existing_ids = self.get_existing_ids('Quiz')

        # Format rows
        rows = []
        generated_ids = []
        for item in items:
            row = self.format_quiz_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('Quiz', rows)

        summary = {
            'content_type': 'Quiz',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def format_carddeck_row(self, item: Dict, existing_ids: List[str]) -> List:
        """
        Format a CardDeck item into a Google Sheets row

        Args:
            item: Dict with carddeck fields
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            List of values for row (50+ columns for multiple cards)
        """
        # Generate descriptive ID from title
        deck_id = self.generate_descriptive_id('Cards', item.get('de_title', ''), existing_ids)

        # Get cards
        de_cards = item.get('de_cards', [])[:10]  # Max 10 cards
        en_cards = item.get('en_cards', [])[:10]

        # Calculate chillies (average of all cards)
        avg_chillies = 0
        if de_cards:
            avg_chillies = round(sum(card.get('chillies', 0) for card in de_cards) / len(de_cards))

        row = [
            'Yes',                      # Col 1: Use for csv export
            deck_id,                    # Col 2: Card Deck ID
            avg_chillies,               # Col 3: Chillies (average)
            'No',                       # Col 4: IsSolo
            '',                         # Col 5: liked;notLiked
            'Top',                      # Col 6: title_position
            '',                         # Col 7: image.de (empty for now)
            item.get('de_title', ''),   # Col 8: title.de
            '',                         # Col 9: shortText.de (empty)
            item.get('de_intro', ''),   # Col 10: LongText.de (intro text)
        ]

        # Add DE cards (10 slots, 3 fields each: title, description, image)
        for i in range(10):
            if i < len(de_cards):
                card = de_cards[i]
                row.append(card.get('card_title', ''))
                row.append(card.get('card_description', ''))
                row.append('')  # Card image (empty)
            else:
                row.append('')  # Empty card title
                row.append('')  # Empty card description
                row.append('')  # Empty card image

        # Add category fields
        row.append('')  # category (empty for now)
        row.append('')  # SubCategory (empty for now)

        # Add EN section
        row.append('')                      # image.en (empty)
        row.append(item.get('en_title', '')) # title.en
        row.append('')                      # shortText.en (empty)
        row.append(item.get('en_intro', '')) # LongText.en

        # Add EN cards
        for i in range(10):
            if i < len(en_cards):
                card = en_cards[i]
                row.append(card.get('card_title', ''))
                row.append(card.get('card_description', ''))
                row.append('')  # Card image
            else:
                row.append('')
                row.append('')
                row.append('')

        return row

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

        # Format rows
        rows = []
        generated_ids = []
        for item in items:
            row = self.format_carddeck_row(item, existing_ids)
            rows.append(row)
            generated_ids.append(row[1])  # ID is in column 2
            existing_ids.append(row[1])  # Add to existing to avoid duplicates in batch

        # Upload
        count = self.append_rows('CardDeck', rows)

        summary = {
            'content_type': 'CardDeck',
            'items_uploaded': count,
            'generated_ids': generated_ids
        }

        logger.info(f"Upload complete: {count} items (IDs: {', '.join(generated_ids)})")
        return summary

    def create_map_entry(self, category: str, theme: Dict[str, str], content_types: List[str]) -> Dict:
        """
        Create a new entry in Maps_overall for generated content set

        Args:
            category: Content category (e.g., "Liebe & Verbundenheit")
            theme: Theme dict with 'de', 'en', 'description_de', 'description_en' keys
            content_types: List of content types generated

        Returns:
            Summary with created map entry info
        """
        logger.info(f"Creating Maps_overall entry for: {category} - {theme['de']}")

        worksheet = self.get_worksheet('Maps')

        # Find last filled row by checking column A (Use for csv export)
        # Maps_overall doesn't use standard IDs, so we check for "Yes" values
        use_col = worksheet.col_values(1)  # Column A
        last_row = 0
        for i, value in enumerate(use_col, start=1):
            if value and str(value).strip().lower() == 'yes':
                last_row = i

        logger.info(f"Last filled row in Maps_overall: {last_row}")

        # Get existing order numbers to find next order
        order_col = worksheet.col_values(3)  # Column C: order
        existing_orders = [int(o) for o in order_col[3:] if o and str(o).isdigit()]  # Skip header rows
        next_order = max(existing_orders) + 1 if existing_orders else 1

        # Create row data (based on Maps_overall structure)
        # Row structure:
        # Col A: Use for csv export (Yes)
        # Col B: Map ID (empty - will be filled manually if needed)
        # Col C: order
        # Col D: Island no. + comments (empty)
        # Col E: category.de
        # Col F: subCategory.de (empty for now)
        # Col G: category.en (empty - not used yet)
        # Col H: subCategory.en (empty)
        # Col I: topic.de
        # Col J: topic.en
        # ... rest empty

        row = [
            'Yes',                    # A: Use for csv export
            '',                       # B: Map ID (empty)
            next_order,               # C: order
            '',                       # D: comments
            category,                 # E: category.de
            '',                       # F: subCategory.de
            '',                       # G: category.en
            '',                       # H: subCategory.en
            theme['de'],              # I: topic.de
            theme['en'],              # J: topic.en
            '',                       # K: backgroundImage.de
            '',                       # L: backgroundImage.en
            '',                       # M: order.1
            # Add content types as comment (for reference)
            f"Content types: {', '.join(content_types)}"  # N: internal comment
        ]

        # Pad row to match sheet width (31 columns based on analysis)
        while len(row) < 31:
            row.append('')

        # Insert at next row
        insert_row = last_row + 1
        worksheet.update(f'A{insert_row}', [row], value_input_option='USER_ENTERED')

        # Copy formatting from a previous data row
        source_format_row = 5  # First data row
        self.copy_row_formatting(worksheet, source_format_row, [insert_row])

        logger.info(f"Created Maps_overall entry at row {insert_row}, order {next_order}")

        return {
            'row': insert_row,
            'order': next_order,
            'category': category,
            'theme_de': theme['de'],
            'theme_en': theme['en']
        }
