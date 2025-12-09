"""
Content validation logic
"""
import logging
from typing import List, Dict, Any
from langdetect import detect, LangDetectException
from config.settings import MIN_TEXT_LENGTH, MAX_TEXT_LENGTH
from src.embeddings import EmbeddingsManager

logger = logging.getLogger(__name__)

class ContentValidator:
    def __init__(self):
        self.embeddings_manager = EmbeddingsManager()

        # Content-type field mappings for validation
        self.field_mappings = {
            'Talk': {
                'de': 'de',
                'en': 'en'
            },
            'Challenges': {
                'de': 'de_description',  # Main content field
                'en': 'en_description'
            },
            'LoveFact': {
                'de': 'de_content',  # Main content field
                'en': 'en_content'
            }
        }

    def get_text_for_validation(self, item: Dict, content_type: str, language: str) -> str:
        """
        Extract text to validate based on content type

        Args:
            item: Content item
            content_type: Type of content
            language: 'de' or 'en'

        Returns:
            Text to validate
        """
        if content_type not in self.field_mappings:
            raise ValueError(f"Unknown content type: {content_type}")

        field = self.field_mappings[content_type][language]
        return item.get(field, '')

    def validate_length(self, text: str, min_len: int = MIN_TEXT_LENGTH, max_len: int = MAX_TEXT_LENGTH) -> Dict[str, Any]:
        """Validate text length"""
        length = len(text)
        is_valid = min_len <= length <= max_len

        return {
            'check': 'length',
            'valid': is_valid,
            'length': length,
            'message': f"Length {length} (min: {min_len}, max: {max_len})"
        }

    def validate_language(self, text: str, expected_lang: str) -> Dict[str, Any]:
        """Validate text language"""
        try:
            # Skip validation if text is too short or empty
            if len(text) < 50:
                return {
                    'check': 'language',
                    'valid': True,
                    'message': 'Text too short for language detection, skipped'
                }

            detected = detect(text)
            is_valid = detected == expected_lang

            return {
                'check': 'language',
                'valid': is_valid,
                'expected': expected_lang,
                'detected': detected,
                'message': f"Expected {expected_lang}, detected {detected}"
            }
        except LangDetectException as e:
            # If language detection fails, just skip it (don't fail validation)
            logger.warning(f"Language detection error: {e}, skipping language check")
            return {
                'check': 'language',
                'valid': True,
                'message': f'Language detection failed, skipped: {str(e)}'
            }

    def validate_tone(self, text: str) -> Dict[str, Any]:
        """
        Validate tone/appropriateness
        (Basic check - could be enhanced with Claude API for detailed analysis)
        """
        # Basic checks for inappropriate content
        inappropriate_keywords = [
            # Add keywords to filter out if needed
        ]

        text_lower = text.lower()
        has_inappropriate = any(kw in text_lower for kw in inappropriate_keywords)

        return {
            'check': 'tone',
            'valid': not has_inappropriate,
            'message': 'Tone check passed' if not has_inappropriate else 'Inappropriate content detected'
        }

    def validate_format(self, text: str) -> Dict[str, Any]:
        """Validate format consistency"""
        # Check for emojis
        has_emoji = any(ord(c) > 127 for c in text)

        return {
            'check': 'format',
            'valid': True,  # For now, accept all formats
            'has_emoji': has_emoji,
            'message': 'Format check passed'
        }

    def check_duplicates(
        self,
        new_content: List[Dict[str, str]],
        content_type: str,
        language: str = 'de'
    ) -> List[Dict]:
        """
        Check for duplicates against existing content

        Args:
            new_content: List of new content items
            content_type: Type of content
            language: Language to check

        Returns:
            List of duplicate findings
        """
        logger.info(f"Checking duplicates for {len(new_content)} items ({content_type})...")

        # Extract texts based on content type
        new_texts = [self.get_text_for_validation(item, content_type, language) for item in new_content]

        # Load existing content
        existing_texts = self.embeddings_manager.load_existing_content(content_type, language)

        if not existing_texts:
            logger.warning("No existing content to compare against")
            return []

        # Find duplicates
        duplicates = self.embeddings_manager.find_duplicates(new_texts, existing_texts)

        return duplicates

    def validate_item(self, item: Dict[str, str], content_type: str = 'Talk') -> Dict[str, Any]:
        """
        Validate a single content item

        Args:
            item: Content item
            content_type: Type of content (Talk, Challenges, LoveFact)

        Returns:
            Validation results
        """
        results = {
            'valid': True,
            'checks': []
        }

        # Extract texts based on content type
        de_text = self.get_text_for_validation(item, content_type, 'de')
        en_text = self.get_text_for_validation(item, content_type, 'en')

        # Validate German version
        de_checks = [
            self.validate_length(de_text),
            self.validate_language(de_text, 'de'),
            self.validate_tone(de_text),
            self.validate_format(de_text)
        ]

        # Validate English version
        en_checks = [
            self.validate_length(en_text),
            self.validate_language(en_text, 'en'),
            self.validate_tone(en_text),
            self.validate_format(en_text)
        ]

        results['checks'] = {
            'de': de_checks,
            'en': en_checks
        }

        # Overall validity
        all_checks = de_checks + en_checks
        results['valid'] = all(check['valid'] for check in all_checks)

        return results

    def validate_batch(self, items: List[Dict[str, str]], content_type: str) -> Dict[str, Any]:
        """
        Validate a batch of content items

        Args:
            items: List of content items
            content_type: Type of content (Talk, Challenges, LoveFact)

        Returns:
            Validation summary
        """
        logger.info(f"Validating {len(items)} {content_type} items...")

        item_results = []
        for i, item in enumerate(items):
            result = self.validate_item(item, content_type)
            result['index'] = i
            result['item'] = item
            item_results.append(result)

        # Check duplicates
        duplicates = self.check_duplicates(items, content_type)

        # Summary
        valid_count = sum(1 for r in item_results if r['valid'])

        summary = {
            'total': len(items),
            'valid': valid_count,
            'invalid': len(items) - valid_count,
            'duplicates': len(duplicates),
            'item_results': item_results,
            'duplicate_findings': duplicates
        }

        logger.info(f"Validation complete: {valid_count}/{len(items)} valid, {len(duplicates)} duplicates")

        return summary
