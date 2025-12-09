"""
Interactive review interface for generated content
"""
import json
from typing import List, Dict, Optional
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()


class ContentReviewer:
    """Interactive reviewer for generated content"""

    def __init__(self):
        self.approved = []
        self.rejected = []
        self.edited = []

    def review_batch(self, items: List[Dict], content_type: str) -> Dict:
        """
        Review a batch of items interactively

        Args:
            items: List of content items to review
            content_type: Type of content being reviewed

        Returns:
            Dict with approved, rejected, and edited lists
        """
        console.print(f"\n[bold cyan]Reviewing {len(items)} {content_type} items[/bold cyan]")
        console.print("[dim]Commands: (y)es approve, (n)o reject, (e)dit, (s)kip, (q)uit[/dim]\n")

        for i, item in enumerate(items, 1):
            result = self._review_item(item, i, len(items), content_type)

            if result == 'quit':
                break
            elif result == 'skip':
                continue
            elif result == 'approved':
                self.approved.append(item)
            elif result == 'rejected':
                self.rejected.append(item)
            elif isinstance(result, dict):  # Edited item
                self.edited.append(result)
                self.approved.append(result)

        return {
            'approved': self.approved,
            'rejected': self.rejected,
            'edited': self.edited,
            'total_reviewed': len(self.approved) + len(self.rejected)
        }

    def _review_item(self, item: Dict, index: int, total: int, content_type: str) -> str:
        """
        Review a single item

        Returns:
            'approved', 'rejected', 'skip', 'quit', or edited item dict
        """
        # Display the item
        self._display_item(item, index, total, content_type)

        # Get user action
        while True:
            action = Prompt.ask(
                "[bold]Action[/bold]",
                choices=['y', 'n', 'e', 's', 'q'],
                default='y'
            ).lower()

            if action == 'y':
                console.print("[green]✓ Approved[/green]\n")
                return 'approved'

            elif action == 'n':
                if Confirm.ask("[yellow]Really reject this item?[/yellow]"):
                    console.print("[red]✗ Rejected[/red]\n")
                    return 'rejected'

            elif action == 'e':
                edited = self._edit_item(item, content_type)
                if edited:
                    console.print("[blue]✓ Edited and approved[/blue]\n")
                    return edited
                # If edit cancelled, continue loop

            elif action == 's':
                console.print("[dim]⊝ Skipped[/dim]\n")
                return 'skip'

            elif action == 'q':
                if Confirm.ask("[yellow]Really quit review? Progress will be saved.[/yellow]"):
                    return 'quit'

    def _display_item(self, item: Dict, index: int, total: int, content_type: str):
        """Display an item for review"""

        if content_type == 'Talk':
            content = f"[bold cyan]DE German:[/bold cyan]\n{item['de']}\n\n"
            content += f"[bold cyan]EN English:[/bold cyan]\n{item['en']}"

        elif content_type == 'Challenges':
            content = f"[bold cyan]DE German:[/bold cyan]\n"
            content += f"Title: {item.get('de_title', '')}\n"
            content += f"Subtitle: {item.get('de_subtitle', '')}\n"
            content += f"Time: {item.get('de_execution_time', '')}\n"
            content += f"Description:\n{item.get('de_description', '')[:300]}...\n\n"

            content += f"[bold cyan]EN English:[/bold cyan]\n"
            content += f"Title: {item.get('en_title', '')}\n"
            content += f"Subtitle: {item.get('en_subtitle', '')}\n"
            content += f"Time: {item.get('en_execution_time', '')}\n"
            content += f"Description:\n{item.get('en_description', '')[:300]}..."

        elif content_type == 'LoveFact':
            content = f"[bold cyan]DE German:[/bold cyan]\n"
            content += f"Title: {item.get('de_title', '')}\n"
            content += f"Subtitle: {item.get('de_subtitle', '')}\n"
            content += f"Content:\n{item.get('de_content', '')[:300]}...\n\n"

            content += f"[bold cyan]EN English:[/bold cyan]\n"
            content += f"Title: {item.get('en_title', '')}\n"
            content += f"Subtitle: {item.get('en_subtitle', '')}\n"
            content += f"Content:\n{item.get('en_content', '')[:300]}..."

        else:
            # Fallback for unknown types
            content = ""
            for key, value in item.items():
                content += f"[bold]{key}:[/bold] {value}\n"

        panel = Panel(
            content,
            title=f"[bold]Item {index}/{total}[/bold]",
            border_style="cyan"
        )
        console.print(panel)

    def _edit_item(self, item: Dict, content_type: str) -> Optional[Dict]:
        """
        Edit an item interactively

        Returns:
            Edited item dict or None if cancelled
        """
        console.print("\n[bold blue]Edit Mode[/bold blue]")
        console.print("[dim]Press Enter to keep current value[/dim]\n")

        edited = item.copy()

        if content_type == 'Talk':
            # Edit German text
            new_de = Prompt.ask(
                "[bold]DE German[/bold]",
                default=item['de']
            )
            if new_de:
                edited['de'] = new_de

            # Edit English text
            new_en = Prompt.ask(
                "[bold]EN English[/bold]",
                default=item['en']
            )
            if new_en:
                edited['en'] = new_en

        elif content_type == 'Challenges':
            # Edit main fields
            console.print("[bold cyan]DE German:[/bold cyan]")
            for field in ['de_title', 'de_subtitle', 'de_execution_time', 'de_description']:
                new_val = Prompt.ask(f"  {field.replace('de_', '')}", default=item.get(field, ''))
                if new_val:
                    edited[field] = new_val

            console.print("\n[bold cyan]EN English:[/bold cyan]")
            for field in ['en_title', 'en_subtitle', 'en_execution_time', 'en_description']:
                new_val = Prompt.ask(f"  {field.replace('en_', '')}", default=item.get(field, ''))
                if new_val:
                    edited[field] = new_val

        elif content_type == 'LoveFact':
            # Edit main fields
            console.print("[bold cyan]DE German:[/bold cyan]")
            for field in ['de_title', 'de_subtitle', 'de_content']:
                new_val = Prompt.ask(f"  {field.replace('de_', '')}", default=item.get(field, ''))
                if new_val:
                    edited[field] = new_val

            console.print("\n[bold cyan]EN English:[/bold cyan]")
            for field in ['en_title', 'en_subtitle', 'en_content']:
                new_val = Prompt.ask(f"  {field.replace('en_', '')}", default=item.get(field, ''))
                if new_val:
                    edited[field] = new_val

        else:
            # Generic edit for unknown content types
            for key, value in item.items():
                new_value = Prompt.ask(f"[bold]{key}[/bold]", default=str(value))
                if new_value:
                    edited[key] = new_value

        # Show preview
        console.print("\n[bold]Preview:[/bold]")
        if content_type == 'Talk':
            console.print(f"  DE: {edited['de']}")
            console.print(f"  EN: {edited['en']}")
        elif content_type == 'Challenges':
            console.print(f"  DE: {edited.get('de_title', '')} - {edited.get('de_subtitle', '')}")
            console.print(f"  EN: {edited.get('en_title', '')} - {edited.get('en_subtitle', '')}")
        elif content_type == 'LoveFact':
            console.print(f"  DE: {edited.get('de_title', '')} - {edited.get('de_subtitle', '')}")
            console.print(f"  EN: {edited.get('en_title', '')} - {edited.get('en_subtitle', '')}")

        # Confirm
        if Confirm.ask("\n[bold]Save these changes?[/bold]", default=True):
            return edited
        else:
            console.print("[dim]Edit cancelled[/dim]")
            return None

    def save_results(
        self,
        original_file: Path,
        approved: List[Dict],
        metadata: Dict
    ) -> Path:
        """
        Save approved items to a new file

        Args:
            original_file: Original staging file path
            approved: List of approved items
            metadata: Original metadata

        Returns:
            Path to approved file
        """
        # Create approved filename
        approved_file = original_file.parent / f"{original_file.stem}_approved.json"

        # Save
        output = {
            **metadata,
            'reviewed': True,
            'approved_count': len(approved),
            'items': approved
        }

        with open(approved_file, 'w', encoding='utf-8') as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        return approved_file
