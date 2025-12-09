"""
Core content generation logic
"""
import anthropic
import json
import logging
from pathlib import Path
from typing import List, Dict, Optional
from config.settings import ANTHROPIC_API_KEY, CLAUDE_MODEL, CLAUDE_MAX_TOKENS, CLAUDE_TEMPERATURE
from src.prompts import talk, challenges, lovefact

logger = logging.getLogger(__name__)

class ContentGenerator:
    def __init__(self):
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY not set. Please configure your .env file.")
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    def fix_json_newlines(self, json_str: str) -> str:
        """
        Replace literal newlines inside JSON string values with escaped newlines

        Args:
            json_str: JSON string with potential unescaped newlines

        Returns:
            Fixed JSON string
        """
        result = []
        in_string = False
        escape_next = False

        for char in json_str:
            if escape_next:
                result.append(char)
                escape_next = False
                continue

            if char == '\\':
                result.append(char)
                escape_next = True
                continue

            if char == '"':
                in_string = not in_string
                result.append(char)
                continue

            if in_string and char == '\n':
                result.append('\\n')
            elif in_string and char == '\r':
                result.append('\\r')
            elif in_string and char == '\t':
                result.append('\\t')
            else:
                result.append(char)

        return ''.join(result)

    def generate_talk_content(self, count: int = 1) -> List[Dict[str, str]]:
        """
        Generate Talk questions using Claude

        Args:
            count: Number of questions to generate

        Returns:
            List of dicts with 'de' and 'en' keys
        """
        logger.info(f"Generating {count} Talk questions...")

        prompt = talk.build_generation_prompt(count=count)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Extract JSON from response
            content = response.content[0].text

            # Try to parse JSON (handle markdown code blocks)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]

            questions = json.loads(content.strip())

            logger.info(f"Successfully generated {len(questions)} questions")
            return questions

        except Exception as e:
            logger.error(f"Error generating content: {e}")
            raise

    def generate_challenges_content(self, count: int = 1) -> List[Dict]:
        """
        Generate Challenges using Claude

        Args:
            count: Number of challenges to generate

        Returns:
            List of challenge dicts with all required fields
        """
        logger.info(f"Generating {count} Challenges...")

        prompt = challenges.build_generation_prompt(count=count)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Extract JSON from response
            raw_content = response.content[0].text

            # Try to parse JSON (handle markdown code blocks)
            if "```json" in raw_content:
                content = raw_content.split("```json")[1].split("```")[0]
            elif "```" in raw_content:
                content = raw_content.split("```")[1].split("```")[0]
            else:
                content = raw_content

            # Fix JSON with literal newlines (same issue as LoveFact)
            fixed_content = self.fix_json_newlines(content.strip())
            challenge_items = json.loads(fixed_content)

            logger.info(f"Successfully generated {len(challenge_items)} challenges")
            return challenge_items

        except Exception as e:
            logger.error(f"Error generating challenges: {e}")
            raise

    def generate_lovefact_content(self, count: int = 1) -> List[Dict]:
        """
        Generate LoveFacts using Claude

        Args:
            count: Number of LoveFacts to generate

        Returns:
            List of LoveFact dicts with all required fields
        """
        logger.info(f"Generating {count} LoveFacts...")

        prompt = lovefact.build_generation_prompt(count=count)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            # Extract JSON from response
            raw_content = response.content[0].text

            # Try to parse JSON (handle markdown code blocks)
            if "```json" in raw_content:
                content = raw_content.split("```json")[1].split("```")[0]
            elif "```" in raw_content:
                content = raw_content.split("```")[1].split("```")[0]
            else:
                content = raw_content

            # Fix JSON with literal newlines (same issue as Challenges)
            fixed_content = self.fix_json_newlines(content.strip())
            lovefact_items = json.loads(fixed_content)

            logger.info(f"Successfully generated {len(lovefact_items)} LoveFacts")
            return lovefact_items

        except Exception as e:
            logger.error(f"Error generating LoveFacts: {e}")
            raise

    def generate_quiz_content(self, count: int = 1, theme: Optional[str] = None) -> List[Dict]:
        """
        Generate Quiz content using Claude

        Args:
            count: Number of quizzes to generate
            theme: Optional theme for content

        Returns:
            List of quiz dicts with all required fields
        """
        logger.info(f"Generating {count} Quiz items (theme: {theme})...")

        from src.prompts import quiz
        prompt = quiz.build_generation_prompt(count=count, theme=theme)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            raw_content = response.content[0].text

            # Parse JSON
            if "```json" in raw_content:
                content = raw_content.split("```json")[1].split("```")[0]
            elif "```" in raw_content:
                content = raw_content.split("```")[1].split("```")[0]
            else:
                content = raw_content

            fixed_content = self.fix_json_newlines(content.strip())
            quiz_items = json.loads(fixed_content)

            logger.info(f"Successfully generated {len(quiz_items)} quizzes")
            return quiz_items

        except Exception as e:
            logger.error(f"Error generating quizzes: {e}")
            raise

    def generate_carddeck_content(self, count: int = 1, theme: Optional[str] = None) -> List[Dict]:
        """
        Generate CardDeck content using Claude

        Args:
            count: Number of card decks to generate
            theme: Optional theme for content

        Returns:
            List of card deck dicts with all required fields
        """
        logger.info(f"Generating {count} CardDeck items (theme: {theme})...")

        from src.prompts import carddeck
        prompt = carddeck.build_generation_prompt(count=count, theme=theme)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=CLAUDE_MAX_TOKENS,
                temperature=CLAUDE_TEMPERATURE,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            raw_content = response.content[0].text

            # Parse JSON
            if "```json" in raw_content:
                content = raw_content.split("```json")[1].split("```")[0]
            elif "```" in raw_content:
                content = raw_content.split("```")[1].split("```")[0]
            else:
                content = raw_content

            fixed_content = self.fix_json_newlines(content.strip())
            carddeck_items = json.loads(fixed_content)

            logger.info(f"Successfully generated {len(carddeck_items)} card decks")
            return carddeck_items

        except Exception as e:
            logger.error(f"Error generating card decks: {e}")
            raise

    def translate_to_english(self, de_text: str) -> str:
        """
        Translate German text to English with cultural adaptation

        Args:
            de_text: German text

        Returns:
            English text
        """
        logger.debug(f"Translating: {de_text[:50]}...")

        prompt = talk.build_translation_prompt(de_text)

        try:
            response = self.client.messages.create(
                model=CLAUDE_MODEL,
                max_tokens=1024,
                temperature=0.5,  # Lower temp for translation
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )

            en_text = response.content[0].text.strip()
            logger.debug(f"Translation: {en_text[:50]}...")

            return en_text

        except Exception as e:
            logger.error(f"Error translating: {e}")
            raise

    def generate_unique_id(self, base_text: str, existing_ids: List[str]) -> str:
        """
        Generate unique ID based on text content

        Args:
            base_text: Text to base ID on
            existing_ids: List of existing IDs to avoid collisions

        Returns:
            Unique ID like "Talk_NewUniqueId"
        """
        # Simple implementation: use first few words, camelCase
        # Remove common words and punctuation
        words = base_text.replace('?', '').replace('!', '').replace('.', '').split()

        # Filter out common words
        common_words = {'was', 'ist', 'der', 'die', 'das', 'ein', 'eine', 'wie', 'wo', 'wann', 'warum', 'wer'}
        filtered_words = [w for w in words if w.lower() not in common_words][:3]

        if not filtered_words:
            filtered_words = words[:3]

        id_suffix = ''.join(w.capitalize() for w in filtered_words if w.isalnum())

        # Ensure uniqueness
        base_id = f"Talk_{id_suffix}"
        counter = 1
        unique_id = base_id

        while unique_id in existing_ids:
            unique_id = f"{base_id}{counter}"
            counter += 1

        return unique_id

    def generate_content(self, content_type: str, count: int = 1, theme: Optional[str] = None) -> List[Dict]:
        """
        Universal content generation method

        Args:
            content_type: Type of content (Talk, LoveFact, Challenges, Quiz, CardDeck)
            count: Number of items to generate
            theme: Optional theme for interconnected content

        Returns:
            List of generated content items
        """
        logger.info(f"Generating {count} {content_type} items (theme: {theme})...")

        if content_type == 'Talk':
            return self.generate_talk_content(count)
        elif content_type == 'Challenges':
            return self.generate_challenges_content(count)
        elif content_type == 'LoveFact':
            return self.generate_lovefact_content(count)
        elif content_type == 'Quiz':
            return self.generate_quiz_content(count, theme=theme)
        elif content_type == 'CardDeck':
            return self.generate_carddeck_content(count, theme=theme)
        else:
            raise ValueError(f"Unknown content type: {content_type}")

# Example usage
if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)

    gen = ContentGenerator()
    questions = gen.generate_talk_content(count=3)

    print(json.dumps(questions, ensure_ascii=False, indent=2))
