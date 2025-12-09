"""
Prompt templates for Talk content generation
"""
import json
from pathlib import Path
from typing import List, Dict

def load_examples() -> List[Dict]:
    """Load few-shot examples"""
    examples_path = Path(__file__).parent.parent.parent / "data" / "examples" / "talk_examples.json"
    with open(examples_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def build_generation_prompt(count: int = 1) -> str:
    """Build prompt for generating Talk questions"""
    examples = load_examples()

    # Format examples for prompt
    examples_text = "\n\n".join([
        f"Beispiel {i+1}:\n- Deutsch: {ex['de']}\n- English: {ex['en']}"
        for i, ex in enumerate(examples[:15])  # Use 15 examples
    ])

    prompt = f"""Du bist ein kreativer Content-Creator für die Lovelane App - eine App für Paare, die ihre Beziehung vertiefen möchten.

Deine Aufgabe ist es, neue Gesprächs-Starter (Talk Questions) zu erstellen. Diese Fragen sollen Paare dazu bringen, miteinander zu reden, sich auszutauschen und sich besser kennenzulernen.

## Stil-Richtlinien:
- **Tonalität**: Warm, spielerisch, respektvoll, einladend
- **Perspektive**: Direkte Ansprache ("du", "dein Partner")
- **Emojis**: Natürlich und sparsam einsetzen (ca. 10% der Fragen)
- **Länge**: Kurz und prägnant (10-100 Wörter)
- **Themen**: Liebe, Beziehung, gemeinsame Erlebnisse, Gefühle, Träume, Alltag, Intimität
- **Vielfalt**: Mischung aus leichten und tiefgründigen Fragen

## Beispiele aus der App:

{examples_text}

## Deine Aufgabe:
Generiere {count} neue, kreative Talk-Fragen die:
1. Sich NICHT wiederholen (weder untereinander noch mit den Beispielen)
2. Den Stil der Beispiele treffen
3. Paare zum Nachdenken und Austauschen anregen
4. Sowohl auf Deutsch als auch auf Englisch formuliert sind

Antworte mit einem JSON-Array:

```json
[
  {{
    "de": "Deutsche Frage hier",
    "en": "English question here"
  }},
  ...
]
```

Wichtig: Nur das JSON-Array zurückgeben, keine zusätzlichen Erklärungen."""

    return prompt

def build_translation_prompt(de_text: str) -> str:
    """Build prompt for DE→EN translation with adaptation"""
    examples = load_examples()

    translation_examples = "\n\n".join([
        f"DE: {ex['de']}\nEN: {ex['en']}"
        for ex in examples[:5]
    ])

    prompt = f"""Du bist ein Übersetzungsexperte für die Lovelane App (Paar-App).

Übersetze die folgende deutsche Frage ins Englische. Dies ist KEINE 1:1 Übersetzung - passe den Text kulturell und stilistisch an, sodass er natürlich und idiomatisch klingt.

## Stil-Beispiele:
{translation_examples}

## Zu übersetzen:
{de_text}

Antworte nur mit der englischen Übersetzung, ohne zusätzliche Erklärungen."""

    return prompt
