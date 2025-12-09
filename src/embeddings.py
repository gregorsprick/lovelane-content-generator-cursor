"""
Embeddings-based duplicate detection
"""
import openai
import numpy as np
import json
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from config.settings import OPENAI_API_KEY, OPENAI_EMBEDDING_MODEL, DUPLICATE_SIMILARITY_THRESHOLD, EMBEDDINGS_CACHE_DIR

logger = logging.getLogger(__name__)

class EmbeddingsManager:
    def __init__(self, cache_dir: Path = EMBEDDINGS_CACHE_DIR):
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.model = OPENAI_EMBEDDING_MODEL

    def get_embedding(self, text: str) -> List[float]:
        """
        Get embedding for a single text

        Args:
            text: Text to embed

        Returns:
            Embedding vector
        """
        try:
            response = self.client.embeddings.create(
                input=text,
                model=self.model
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error getting embedding: {e}")
            raise

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Get embeddings for multiple texts (more efficient)

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors
        """
        logger.info(f"Getting embeddings for {len(texts)} texts...")

        try:
            response = self.client.embeddings.create(
                input=texts,
                model=self.model
            )
            embeddings = [item.embedding for item in response.data]
            logger.info(f"Successfully got {len(embeddings)} embeddings")
            return embeddings
        except Exception as e:
            logger.error(f"Error getting batch embeddings: {e}")
            raise

    def cosine_similarity(self, emb1: List[float], emb2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings

        Args:
            emb1: First embedding
            emb2: Second embedding

        Returns:
            Similarity score (0-1)
        """
        a = np.array(emb1)
        b = np.array(emb2)
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    def find_duplicates(
        self,
        new_texts: List[str],
        existing_texts: List[str],
        threshold: float = DUPLICATE_SIMILARITY_THRESHOLD
    ) -> List[Dict]:
        """
        Find duplicates by comparing new texts against existing texts

        Args:
            new_texts: Texts to check for duplicates
            existing_texts: Existing texts to compare against
            threshold: Similarity threshold (default: 0.80)

        Returns:
            List of duplicates with similarity scores
        """
        logger.info(f"Checking {len(new_texts)} new texts against {len(existing_texts)} existing texts...")

        # Get embeddings
        new_embeddings = self.get_embeddings_batch(new_texts)
        existing_embeddings = self.get_embeddings_batch(existing_texts)

        duplicates = []

        for i, new_emb in enumerate(new_embeddings):
            for j, exist_emb in enumerate(existing_embeddings):
                similarity = self.cosine_similarity(new_emb, exist_emb)

                if similarity >= threshold:
                    duplicates.append({
                        'new_index': i,
                        'new_text': new_texts[i],
                        'existing_index': j,
                        'existing_text': existing_texts[j],
                        'similarity': float(similarity)
                    })
                    logger.warning(f"Duplicate found: {similarity:.2%} similarity")

        logger.info(f"Found {len(duplicates)} duplicates above {threshold:.0%} threshold")
        return duplicates

    def load_existing_content(self, content_type: str, language: str = 'de') -> List[str]:
        """
        Load existing content from examples file

        Args:
            content_type: Type of content (Talk, LoveFact, etc.)
            language: Language to load (de or en)

        Returns:
            List of existing texts
        """
        examples_file = self.cache_dir.parent / "examples" / f"{content_type.lower()}_examples.json"

        if not examples_file.exists():
            logger.warning(f"No examples file found: {examples_file}")
            return []

        with open(examples_file, 'r', encoding='utf-8') as f:
            examples = json.load(f)

        return [ex[language] for ex in examples if language in ex]

    def cache_embeddings(self, content_type: str, texts: List[str], embeddings: List[List[float]]):
        """
        Cache embeddings to disk for reuse

        Args:
            content_type: Type of content
            texts: Original texts
            embeddings: Corresponding embeddings
        """
        cache_file = self.cache_dir / f"{content_type.lower()}_embeddings.json"

        data = {
            'model': self.model,
            'items': [
                {'text': text, 'embedding': emb}
                for text, emb in zip(texts, embeddings)
            ]
        }

        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)

        logger.info(f"Cached {len(embeddings)} embeddings to {cache_file}")

    def load_cached_embeddings(self, content_type: str) -> Optional[Tuple[List[str], List[List[float]]]]:
        """
        Load cached embeddings from disk

        Args:
            content_type: Type of content

        Returns:
            Tuple of (texts, embeddings) or None if not cached
        """
        cache_file = self.cache_dir / f"{content_type.lower()}_embeddings.json"

        if not cache_file.exists():
            return None

        with open(cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if data['model'] != self.model:
            logger.warning(f"Cached embeddings use different model: {data['model']}")
            return None

        texts = [item['text'] for item in data['items']]
        embeddings = [item['embedding'] for item in data['items']]

        logger.info(f"Loaded {len(embeddings)} cached embeddings from {cache_file}")
        return texts, embeddings
