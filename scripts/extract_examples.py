"""
Extract few-shot examples from the Google Sheet
"""
import openpyxl
import json
from pathlib import Path
import random
import sys

def extract_talk_examples(xlsx_path, output_path, count=20):
    """Extract best Talk examples for few-shot learning"""
    print(f"Loading workbook from: {xlsx_path}")
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    sheet = wb['csv_Talk']

    rows = list(sheet.rows)
    headers = [cell.value for cell in rows[0]]

    print(f"Found {len(rows)} total rows")
    print(f"Headers: {headers[:7]}")

    # Find column indices - using row 1 (actual headers)
    header_row = [cell.value for cell in rows[1]]

    try:
        id_idx = header_row.index('Talk_ID')
        de_idx = header_row.index('DE_Talk_Question')
        en_idx = header_row.index('EN_Talk_Question')
    except ValueError as e:
        print(f"Error finding columns: {e}")
        print(f"Available headers in row 2: {header_row}")
        return

    examples = []
    for row in rows[4:]:  # Skip header rows (rows 0-3 are metadata/headers)
        # Check if row is marked for export (first column)
        if row[0].value == "Yes":
            talk_id = row[id_idx].value if row[id_idx].value else ""
            de_question = row[de_idx].value if row[de_idx].value else ""
            en_question = row[en_idx].value if row[en_idx].value else ""

            # Only add if we have both DE and EN text
            if de_question and en_question and talk_id:
                examples.append({
                    'id': talk_id,
                    'de': de_question,
                    'en': en_question
                })

    print(f"Found {len(examples)} valid Talk examples")

    # Select diverse examples (simple random selection for now)
    # TODO: Could use embeddings to select diverse examples
    selected = random.sample(examples, min(count, len(examples)))

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(selected, f, ensure_ascii=False, indent=2)

    print(f"✓ Extracted {len(selected)} examples to {output_path}")

    # Show a few examples
    print("\nSample examples:")
    for i, ex in enumerate(selected[:3], 1):
        print(f"\n{i}. {ex['id']}")
        print(f"   DE: {ex['de'][:80]}...")
        print(f"   EN: {ex['en'][:80]}...")

def main():
    # Default paths
    xlsx_path = '/Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/Themeninseln_Topic islands_App Content.xlsx'
    output_dir = Path(__file__).parent.parent / 'data' / 'examples'

    print("Extracting Talk examples...")
    extract_talk_examples(
        xlsx_path=xlsx_path,
        output_path=output_dir / 'talk_examples.json',
        count=20
    )

if __name__ == '__main__':
    main()
