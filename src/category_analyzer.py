"""
Category analysis and selection logic for Lovelane content generation
"""
import pandas as pd
import json
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import logging

from config.settings import DATA_DIR

logger = logging.getLogger(__name__)

class CategoryAnalyzer:
    """Analyzes Maps_overall to select optimal categories for content generation"""

    CATEGORIES = [
        "Liebe & Verbundenheit",
        "Fun Capybara",
        "Wertschätzung",
        "Intimität & Sex",
        "Kommunikation",
        "Fun",
        "Wachstum"
    ]

    FUN_CATEGORIES = ["Fun", "Fun Capybara"]

    CATEGORY_CACHE_FILE = DATA_DIR / "category_cache.json"
    GENERATION_HISTORY_FILE = DATA_DIR / "generation_history.json"

    def __init__(self, excel_path: Optional[str] = None):
        """
        Initialize analyzer

        Args:
            excel_path: Path to Excel file (or None to use Google Sheets)
        """
        self.excel_path = excel_path
        self._cache = None

    def load_maps_data(self, force_refresh: bool = False) -> pd.DataFrame:
        """
        Load Maps_overall sheet

        Args:
            force_refresh: Force reload from source

        Returns:
            DataFrame with Maps_overall data
        """
        # Check cache first
        if not force_refresh and self.CATEGORY_CACHE_FILE.exists():
            cache_age = datetime.now() - datetime.fromtimestamp(
                self.CATEGORY_CACHE_FILE.stat().st_mtime
            )
            if cache_age.days < 1:  # Cache valid for 1 day
                logger.info("Loading Maps_overall from cache")
                df = pd.read_json(self.CATEGORY_CACHE_FILE)
                return df

        # Load from source
        if self.excel_path:
            logger.info(f"Loading Maps_overall from Excel: {self.excel_path}")
            df = pd.read_excel(self.excel_path, sheet_name='Maps_overall')
        else:
            # TODO: Load from Google Sheets using sheets_client
            raise NotImplementedError("Google Sheets loading not yet implemented")

        # Cache the data
        self.CATEGORY_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        df.to_json(self.CATEGORY_CACHE_FILE)
        logger.info(f"Cached Maps_overall data to {self.CATEGORY_CACHE_FILE}")

        return df

    def get_category_distribution(self) -> Dict[str, int]:
        """
        Get count of items per category in Maps_overall

        Returns:
            Dict mapping category to count
        """
        df = self.load_maps_data()
        category_col = 'ID for CSV export: category.de'

        # Filter to valid categories
        category_data = df[df[category_col].isin(self.CATEGORIES)]
        distribution = category_data[category_col].value_counts().to_dict()

        return distribution

    def get_recent_generations(self, n: int = 10) -> List[str]:
        """
        Get list of N most recently generated categories

        Args:
            n: Number of recent generations to retrieve

        Returns:
            List of category names (most recent first)
        """
        if not self.GENERATION_HISTORY_FILE.exists():
            return []

        with open(self.GENERATION_HISTORY_FILE, 'r') as f:
            history = json.load(f)

        # Get last N categories
        recent = [entry['category'] for entry in history[-n:]]
        recent.reverse()  # Most recent first

        return recent

    def record_generation(self, category: str, content_types: List[str], theme: str):
        """
        Record a new generation in history

        Args:
            category: Category used
            content_types: List of content types generated
            theme: Theme/topic of the generation
        """
        if not self.GENERATION_HISTORY_FILE.exists():
            history = []
        else:
            with open(self.GENERATION_HISTORY_FILE, 'r') as f:
                history = json.load(f)

        entry = {
            'timestamp': datetime.now().isoformat(),
            'category': category,
            'content_types': content_types,
            'theme': theme
        }

        history.append(entry)

        # Keep only last 100 entries
        history = history[-100:]

        self.GENERATION_HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(self.GENERATION_HISTORY_FILE, 'w') as f:
            json.dump(history, f, ensure_ascii=False, indent=2)

        logger.info(f"Recorded generation: {category} - {theme}")

    def select_category(self, recent_count: int = 3) -> str:
        """
        Select category that maximizes variety

        Strategy: Avoid categories used in last N generations

        Args:
            recent_count: Number of recent generations to check

        Returns:
            Selected category name
        """
        recent = self.get_recent_generations(recent_count)

        # Find categories not in recent list
        available = [c for c in self.CATEGORIES if c not in recent]

        if not available:
            # All categories recently used, pick least recent
            logger.warning("All categories recently used, selecting least recent")
            # Return category not in the most recent 1
            very_recent = recent[:1]
            available = [c for c in self.CATEGORIES if c not in very_recent]
            if not available:
                available = self.CATEGORIES

        # Among available, prefer categories with more existing content
        distribution = self.get_category_distribution()
        available_with_counts = [(c, distribution.get(c, 0)) for c in available]
        available_with_counts.sort(key=lambda x: x[1], reverse=True)

        selected = available_with_counts[0][0]
        logger.info(f"Selected category: {selected} (avoiding recent: {recent})")

        return selected

    def is_fun_category(self, category: str) -> bool:
        """Check if category is a Fun category"""
        return category in self.FUN_CATEGORIES
