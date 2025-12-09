"""
Orchestrates generation of interconnected content sets
"""
import logging
import random
from typing import List, Dict, Optional
from datetime import datetime

from src.generator import ContentGenerator
from src.category_analyzer import CategoryAnalyzer
from config.settings import CONTENT_SET_MIN_TYPES, CONTENT_SET_MAX_TYPES, CONTENT_SET_REQUIRED_TYPES

logger = logging.getLogger(__name__)

class ContentSetOrchestrator:
    """Orchestrates generation of thematically connected content sets"""

    # Content types available
    ALL_TYPES = ["Talk", "LoveFact", "Challenges", "Quiz", "CardDeck"]

    def __init__(self, excel_path: Optional[str] = None):
        """
        Initialize orchestrator

        Args:
            excel_path: Path to Excel file for category analysis
        """
        self.generator = ContentGenerator()
        self.analyzer = CategoryAnalyzer(excel_path=excel_path)

    def generate_theme(self, category: str) -> Dict[str, str]:
        """
        Generate a theme/topic for the content set using Claude

        Args:
            category: Category to generate theme for

        Returns:
            Dict with 'theme_de', 'theme_en', 'description_de', 'description_en' keys
        """
        logger.info(f"Generating theme for category: {category}")

        prompt = f"""Du bist ein Content-Stratege für Lovelane, eine Beziehungs-App.

Deine Aufgabe: Entwickle ein **Thema** für ein neues Inhalts-Set in der Kategorie "{category}".

## ANFORDERUNGEN:

1. **Relevant**: Thema passt zur Kategorie "{category}"
2. **Spezifisch**: Konkretes Thema, nicht zu breit
3. **Ansprechend**: Interessant für Paare
4. **Umsetzbar**: Kann in Talk-Fragen, LoveFacts, Challenges umgesetzt werden

## BEISPIELE FÜR GUTE THEMEN:

Kategorie: "Intimität & Sex"
→ Thema: "Vertrauen durch Verletzlichkeit aufbauen"

Kategorie: "Kommunikation"
→ Thema: "Aktives Zuhören in Konfliktsituationen"

Kategorie: "Fun"
→ Thema: "Gemeinsame Kindheitserinnerungen wiederentdecken"

## DEINE AUFGABE:

Generiere EIN neues Thema für Kategorie: "{category}"

Antworte im JSON-Format:

```json
{{
  "theme_de": "Thema auf Deutsch",
  "description_de": "Kurze Beschreibung (1-2 Sätze) was das Thema umfasst",
  "theme_en": "Theme in English",
  "description_en": "Brief description (1-2 sentences) of what the theme covers"
}}
```

Nur JSON zurückgeben, keine zusätzlichen Erklärungen."""

        try:
            import anthropic
            response = self.generator.client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                temperature=0.8,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            content = response.content[0].text

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            import json
            theme_data = json.loads(content.strip())

            logger.info(f"Generated theme: {theme_data['theme_de']}")
            return theme_data

        except Exception as e:
            logger.error(f"Error generating theme: {e}")
            raise

    def select_content_types(self, category: str) -> List[str]:
        """
        Select which content types to generate based on category

        Args:
            category: Category name

        Returns:
            List of content type names to generate
        """
        is_fun = self.analyzer.is_fun_category(category)

        if is_fun:
            # Fun categories: 4x Talk only
            logger.info("Fun category detected: generating 4x Talk")
            return ["Talk", "Talk", "Talk", "Talk"]

        # Regular categories: 4 types total
        # Must include: Talk, LoveFact
        # Choose 2 more from: Challenges, Quiz, CardDeck

        required = ["Talk", "LoveFact"]
        optional = ["Challenges", "Quiz", "CardDeck"]

        # Randomly select 2 from optional
        selected_optional = random.sample(optional, 2)

        selected = required + selected_optional
        random.shuffle(selected)  # Randomize order

        logger.info(f"Selected content types: {selected}")
        return selected

    def generate_content_set(
        self,
        category: Optional[str] = None,
        auto_select_category: bool = True
    ) -> Dict:
        """
        Generate a complete interconnected content set

        Args:
            category: Specific category (or None for auto-selection)
            auto_select_category: Auto-select variety-maximizing category

        Returns:
            Dict with content set data
        """
        # Select category
        if category is None and auto_select_category:
            category = self.analyzer.select_category()
            logger.info(f"Auto-selected category: {category}")
        elif category is None:
            raise ValueError("Must provide category or enable auto_select_category")

        # Generate theme
        theme_data = self.generate_theme(category)
        theme_de = theme_data['theme_de']
        theme_en = theme_data['theme_en']

        # Select content types
        content_types = self.select_content_types(category)

        # Generate content for each type
        generated_items = {}

        for content_type in content_types:
            logger.info(f"Generating {content_type} with theme: {theme_de}")

            # Generate 1 item per type
            items = self.generator.generate_content(
                content_type=content_type,
                count=1,
                theme=theme_de
            )

            if content_type not in generated_items:
                generated_items[content_type] = []
            generated_items[content_type].extend(items)

        # Record in history
        self.analyzer.record_generation(
            category=category,
            content_types=list(set(content_types)),  # Unique types
            theme=theme_de
        )

        # Build result
        result = {
            'category': category,
            'theme': {
                'de': theme_de,
                'en': theme_en,
                'description_de': theme_data['description_de'],
                'description_en': theme_data['description_en']
            },
            'generated_at': datetime.now().isoformat(),
            'content_types': content_types,
            'items': generated_items
        }

        logger.info(f"Generated content set: {category} - {theme_de}")
        logger.info(f"Content types: {content_types}")
        logger.info(f"Total items: {sum(len(v) for v in generated_items.values())}")

        return result
