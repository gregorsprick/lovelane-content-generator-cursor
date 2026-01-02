#!/usr/bin/env python3
"""
Lovelane Content Generator CLI
"""
import click
import sys
import logging
from pathlib import Path
from rich.console import Console
from rich.table import Table
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    ANTHROPIC_API_KEY,
    OPENAI_API_KEY,
    GOOGLE_CREDENTIALS_PATH,
    DATA_DIR,
    LOGS_DIR,
    STAGING_DIR,
    EXAMPLES_DIR,
    EMBEDDINGS_CACHE_DIR,
    LOG_LEVEL,
    LOG_FORMAT
)

console = Console()

@click.group()
def cli():
    """Lovelane AI Content Generation System"""
    pass

@cli.command()
@click.option('--type', 'content_type',
              type=click.Choice(['Talk', 'LoveFact', 'Challenges', 'CardDeck']),
              required=True,
              help='Type of content to generate')
@click.option('--count',
              type=int,
              default=10,
              help='Number of content items to generate')
@click.option('--output',
              type=click.Path(),
              default=None,
              help='Output path for generated content (default: staging)')
@click.option('--skip-validation',
              is_flag=True,
              help='Skip validation and duplicate detection')
def generate(content_type, count, output, skip_validation):
    """Generate new content"""
    from src.generator import ContentGenerator
    import json

    console.print(f"[bold green]Generating {count} {content_type} items...[/bold green]\n")

    # Setup logging
    log_file = LOGS_DIR / f"generation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

    if content_type not in ['Talk', 'Challenges', 'LoveFact']:
        console.print(f"[yellow]{content_type} not yet implemented. Available: Talk, Challenges, LoveFact[/yellow]")
        return

    try:
        generator = ContentGenerator()

        with console.status("[bold green]Generating content with Claude..."):
            questions = generator.generate_content(content_type, count=count)

        console.print(f"[green]✓ Generated {len(questions)} questions[/green]\n")

        # Validate if not skipped
        if not skip_validation:
            from src.validator import ContentValidator

            console.print("[bold blue]Running validation...[/bold blue]")
            validator = ContentValidator()

            with console.status("[bold blue]Checking for duplicates and validating..."):
                validation = validator.validate_batch(questions, content_type)

            # Display validation results
            console.print(f"\n[bold]Validation Results:[/bold]")
            console.print(f"  Valid: {validation['valid']}/{validation['total']}")
            console.print(f"  Invalid: {validation['invalid']}/{validation['total']}")
            console.print(f"  Duplicates: {validation['duplicates']}")

            # Show duplicates if any
            if validation['duplicates'] > 0:
                console.print("\n[yellow]⚠ Duplicates found:[/yellow]")
                for dup in validation['duplicate_findings'][:5]:  # Show first 5
                    console.print(f"  {dup['similarity']:.0%}: {dup['new_text'][:60]}...")
                    console.print(f"       vs: {dup['existing_text'][:60]}...\n")

            # Filter out invalid and duplicates
            duplicate_indices = {dup['new_index'] for dup in validation['duplicate_findings']}
            invalid_indices = {r['index'] for r in validation['item_results'] if not r['valid']}

            filtered_questions = [
                q for i, q in enumerate(questions)
                if i not in duplicate_indices and i not in invalid_indices
            ]

            console.print(f"\n[green]✓ {len(filtered_questions)} questions passed validation[/green]\n")
            questions = filtered_questions
        else:
            console.print("[yellow]⚠ Validation skipped[/yellow]\n")
            validation = None

        # Display generated content
        for i, q in enumerate(questions, 1):
            console.print(f"[bold cyan]{i}.[/bold cyan]")
            if content_type == 'Talk':
                console.print(f"  DE: {q['de']}")
                console.print(f"  EN: {q['en']}\n")
            elif content_type == 'Challenges':
                console.print(f"  DE: {q.get('de_title', '')}")
                console.print(f"     {q.get('de_subtitle', '')}")
                console.print(f"     Time: {q.get('de_execution_time', '')}")
                console.print(f"  EN: {q.get('en_title', '')}")
                console.print(f"     {q.get('en_subtitle', '')}\n")
            elif content_type == 'LoveFact':
                console.print(f"  DE: {q.get('de_title', '')}")
                console.print(f"     {q.get('de_subtitle', '')}")
                console.print(f"  EN: {q.get('en_title', '')}")
                console.print(f"     {q.get('en_subtitle', '')}\n")

        # Save to staging
        if output is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_prefix = content_type.lower()
            output = STAGING_DIR / f"{file_prefix}_{timestamp}.json"
        else:
            output = Path(output)

        with open(output, 'w', encoding='utf-8') as f:
            json.dump({
                'content_type': content_type,
                'generated_at': datetime.now().isoformat(),
                'count': len(questions),
                'validated': not skip_validation,
                'validation_summary': {
                    'total': validation['total'],
                    'valid': validation['valid'],
                    'duplicates': validation['duplicates']
                } if validation else None,
                'items': questions
            }, f, ensure_ascii=False, indent=2)

        console.print(f"[green]✓ Saved to: {output}[/green]")
        console.print(f"[green]✓ Log file: {log_file}[/green]\n")
        console.print(f"[bold]Next step:[/bold] Review with: [cyan]python cli.py review {output}[/cyan]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logging.exception("Generation failed")
        raise click.Abort()

@cli.command()
@click.argument('staging_file', type=click.Path(exists=True))
def review(staging_file):
    """Review generated content before upload"""
    from src.reviewer import ContentReviewer
    import json

    staging_path = Path(staging_file)

    try:
        # Load staging file
        with open(staging_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content_type = data['content_type']
        items = data['items']

        if not items:
            console.print("[yellow]⚠ No items to review[/yellow]")
            return

        console.print(f"[bold blue]Review: {staging_path.name}[/bold blue]")
        console.print(f"[bold]Content Type:[/bold] {content_type}")
        console.print(f"[bold]Items:[/bold] {len(items)}")

        # Start interactive review
        reviewer = ContentReviewer()
        results = reviewer.review_batch(items, content_type)

        # Display summary
        console.print("\n[bold cyan]═══ Review Summary ═══[/bold cyan]")
        console.print(f"[green]✓ Approved:[/green] {len(results['approved'])}")
        console.print(f"[blue]✎ Edited:[/blue] {len(results['edited'])}")
        console.print(f"[red]✗ Rejected:[/red] {len(results['rejected'])}")

        if results['approved']:
            # Save approved items
            approved_file = reviewer.save_results(
                staging_path,
                results['approved'],
                {
                    'content_type': content_type,
                    'generated_at': data.get('generated_at'),
                    'original_count': len(items),
                    'validated': data.get('validated', False)
                }
            )

            console.print(f"\n[green]✓ Saved approved items to:[/green]")
            console.print(f"  {approved_file}")
            console.print(f"\n[bold]Next step:[/bold] Upload with:")
            console.print(f"  [cyan]python cli.py upload {approved_file}[/cyan]")

        else:
            console.print("\n[yellow]⚠ No items approved[/yellow]")

    except FileNotFoundError:
        console.print(f"[red]✗ File not found: {staging_file}[/red]")
        raise click.Abort()

    except json.JSONDecodeError as e:
        console.print(f"[red]✗ Invalid JSON file[/red]")
        console.print(f"Error: {e}")
        raise click.Abort()

    except KeyboardInterrupt:
        console.print("\n\n[yellow]Review interrupted by user[/yellow]")
        raise click.Abort()

    except Exception as e:
        console.print(f"[red]✗ Review failed[/red]")
        console.print(f"Error: {e}")
        logging.exception("Review failed")
        raise click.Abort()

@cli.command()
@click.argument('staging_file', type=click.Path(exists=True))
def upload(staging_file):
    """Upload approved content to Google Sheets"""
    from src.sheets_client import SheetsClient
    import json

    console.print(f"[bold green]Uploading: {staging_file}[/bold green]\n")

    try:
        # Load staging file
        with open(staging_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        content_type = data['content_type']
        items = data['items']

        if not items:
            console.print("[yellow]⚠ No items to upload[/yellow]")
            return

        console.print(f"[bold]Content Type:[/bold] {content_type}")
        console.print(f"[bold]Items:[/bold] {len(items)}\n")

        # Only Talk, Challenges, and LoveFact are implemented
        if content_type not in ['Talk', 'Challenges', 'LoveFact']:
            console.print(f"[yellow]⚠ {content_type} upload not yet implemented[/yellow]")
            console.print("[yellow]Available: Talk, Challenges, LoveFact[/yellow]")
            return

        # Show preview
        console.print("[bold]Preview of items to upload:[/bold]")
        for i, item in enumerate(items[:3], 1):  # Show first 3
            if content_type == 'Talk':
                console.print(f"{i}. {item['de'][:60]}...")
            elif content_type == 'Challenges':
                console.print(f"{i}. {item.get('de_title', '')[:60]}...")
            elif content_type == 'LoveFact':
                console.print(f"{i}. {item.get('de_title', '')[:60]}...")

        if len(items) > 3:
            console.print(f"   ... and {len(items) - 3} more\n")
        else:
            console.print()

        # Confirm upload
        if not click.confirm("Upload these items to Google Sheets?"):
            console.print("[yellow]Upload cancelled[/yellow]")
            return

        # Create client and upload
        client = SheetsClient()

        with console.status("[bold green]Uploading to Google Sheets..."):
            if content_type == 'Talk':
                summary = client.upload_talk_content(items)
                id_prefix = "Talk"
            elif content_type == 'Challenges':
                summary = client.upload_challenges_content(items)
                id_prefix = "Ch"
            elif content_type == 'LoveFact':
                summary = client.upload_lovefact_content(items)
                id_prefix = "LF"

        # Display results
        console.print(f"\n[green]✓ Upload successful![/green]")
        console.print(f"[bold]Uploaded:[/bold] {summary['items_uploaded']} items")

        # Display IDs (different format for different types)
        if 'generated_ids' in summary:
            # Descriptive IDs (Challenges, etc.)
            console.print(f"[bold]IDs:[/bold] {', '.join(summary['generated_ids'])}")
        else:
            # Numeric IDs (Talk)
            console.print(f"[bold]ID Range:[/bold] {id_prefix}_{summary['start_id']:03d} - {id_prefix}_{summary['end_id']:03d}")

        # Archive staging file
        archive_path = Path(staging_file).parent / f"{Path(staging_file).stem}_uploaded.json"
        Path(staging_file).rename(archive_path)
        console.print(f"\n[bold]Archived:[/bold] {archive_path}")

    except FileNotFoundError:
        console.print(f"[red]✗ File not found: {staging_file}[/red]")
        raise click.Abort()

    except json.JSONDecodeError as e:
        console.print(f"[red]✗ Invalid JSON file[/red]")
        console.print(f"Error: {e}")
        raise click.Abort()

    except Exception as e:
        console.print(f"[red]✗ Upload failed[/red]")
        console.print(f"Error: {e}")
        logging.exception("Upload failed")
        raise click.Abort()

@cli.command()
def setup():
    """Run initial setup and configuration checks"""
    console.print("[bold]Running Setup Checks...[/bold]\n")

    table = Table(title="Configuration Status")
    table.add_column("Item", style="cyan")
    table.add_column("Status", style="magenta")
    table.add_column("Details", style="green")

    # Check API keys
    api_checks = [
        ("Anthropic API Key", ANTHROPIC_API_KEY, "ANTHROPIC_API_KEY"),
        ("OpenAI API Key", OPENAI_API_KEY, "OPENAI_API_KEY"),
        ("Google Credentials", Path(GOOGLE_CREDENTIALS_PATH).exists(), "credentials.json"),
    ]

    for name, value, detail in api_checks:
        status = "✓" if value else "✗"
        table.add_row(name, status, detail)

    console.print(table)

    # Check directories
    console.print("\n[bold]Creating directories...[/bold]")
    for dir_path in [DATA_DIR, LOGS_DIR, STAGING_DIR, EXAMPLES_DIR, EMBEDDINGS_CACHE_DIR]:
        dir_path.mkdir(parents=True, exist_ok=True)
        console.print(f"  ✓ {dir_path}")

    console.print("\n[green]Setup complete![/green]")

    # Show next steps
    if not ANTHROPIC_API_KEY or not OPENAI_API_KEY:
        console.print("\n[yellow]⚠ Missing API keys![/yellow]")
        console.print("Please add them to your .env file:")
        console.print("  - ANTHROPIC_API_KEY")
        console.print("  - OPENAI_API_KEY")

    if not Path(GOOGLE_CREDENTIALS_PATH).exists():
        console.print("\n[yellow]⚠ Google credentials not found![/yellow]")
        console.print("Please follow the setup guide in docs/GOOGLE_SHEETS_SETUP.md")

@cli.command()
def verify_sheets():
    """Verify Google Sheets connection and permissions"""
    from src.sheets_client import SheetsClient

    console.print("[bold]Verifying Google Sheets connection...[/bold]\n")

    try:
        # Create client
        client = SheetsClient()

        # Connect and verify
        with console.status("[bold green]Connecting to Google Sheets..."):
            info = client.verify_connection()

        # Display results
        console.print(f"[green]✓ Connection successful![/green]\n")
        console.print(f"[bold]Workbook:[/bold] {info['workbook_title']}")
        console.print(f"[bold]Total sheets:[/bold] {info['worksheet_count']}\n")

        # Check required sheets
        console.print("[bold]Required content sheets:[/bold]")
        for ws in info['worksheets']:
            status = "✓" if ws['exists'] else "✗"
            color = "green" if ws['exists'] else "red"
            console.print(f"  [{color}]{status} {ws['sheet_name']}[/{color}] ({ws['content_type']})")

        # Summary
        missing = [ws for ws in info['worksheets'] if not ws['exists']]
        if missing:
            console.print(f"\n[yellow]⚠ {len(missing)} required sheets missing[/yellow]")
        else:
            console.print("\n[green]✓ All required sheets found![/green]")

    except FileNotFoundError as e:
        console.print(f"[red]✗ Credentials not found[/red]")
        console.print(f"[yellow]Please follow setup guide: docs/GOOGLE_SHEETS_SETUP.md[/yellow]")
        console.print(f"Error: {e}")
        raise click.Abort()

    except ValueError as e:
        console.print(f"[red]✗ Configuration error[/red]")
        console.print(f"Error: {e}")
        raise click.Abort()

    except Exception as e:
        console.print(f"[red]✗ Connection failed[/red]")
        console.print(f"Error: {e}")
        logging.exception("Sheets verification failed")
        raise click.Abort()

@cli.command()
@click.option('--recent', default=10, help='Number of recent generations to show')
@click.option('--refresh', is_flag=True, help='Refresh Maps_overall cache')
def analyze_categories(recent, refresh):
    """Analyze category distribution and recent usage"""
    from src.category_analyzer import CategoryAnalyzer

    console.print("[bold]Analyzing Lovelane Categories...[/bold]\n")

    # Determine Excel path
    excel_path = "/Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/Themeninseln_Topic islands_App Content.xlsx"

    analyzer = CategoryAnalyzer(excel_path=excel_path)

    # Load and show distribution
    with console.status("[bold green]Loading Maps_overall..."):
        if refresh:
            analyzer.CATEGORY_CACHE_FILE.unlink(missing_ok=True)
        distribution = analyzer.get_category_distribution()

    console.print("[bold cyan]Category Distribution in Maps_overall:[/bold cyan]")
    table = Table()
    table.add_column("Category", style="cyan")
    table.add_column("Item Count", justify="right", style="magenta")

    for category, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
        table.add_row(category, str(count))

    console.print(table)

    # Show recent generations
    recent_gens = analyzer.get_recent_generations(recent)

    if recent_gens:
        console.print(f"\n[bold cyan]Last {len(recent_gens)} Generated Categories:[/bold cyan]")
        for i, cat in enumerate(recent_gens, 1):
            console.print(f"  {i}. {cat}")
    else:
        console.print("\n[yellow]No generation history found[/yellow]")

    # Suggest next category
    suggested = analyzer.select_category()
    console.print(f"\n[bold green]✓ Suggested next category:[/bold green] {suggested}")

    if analyzer.is_fun_category(suggested):
        console.print("[yellow]  → Fun category: Generate 4x Talk only[/yellow]")
    else:
        console.print("[yellow]  → Regular category: Generate 4 types (1x LoveFact + 1x Talk + 2 others)[/yellow]")

@cli.command()
@click.option('--category', type=str, default=None, help='Specific category (or auto-select)')
@click.option('--auto/--no-auto', default=True, help='Auto-select variety-maximizing category')
@click.option('--skip-validation', is_flag=True, help='Skip validation')
def generate_set(category, auto, skip_validation):
    """Generate interconnected content set across multiple types"""
    from src.content_set_orchestrator import ContentSetOrchestrator
    import json

    console.print("[bold green]Generating interconnected content set...[/bold green]\n")

    # Setup logging
    log_file = LOGS_DIR / f"content_set_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

    # Determine Excel path
    excel_path = "/Users/gregorsprick/Desktop/PyMC_Labs/Lovelane/Themeninseln_Topic islands_App Content.xlsx"

    try:
        orchestrator = ContentSetOrchestrator(excel_path=excel_path)

        with console.status("[bold green]Generating theme and content..."):
            content_set = orchestrator.generate_content_set(
                category=category,
                auto_select_category=auto
            )

        # Display results
        console.print(f"\n[bold cyan]═══ Generated Content Set ═══[/bold cyan]")
        console.print(f"[bold]Category:[/bold] {content_set['category']}")
        console.print(f"[bold]Theme (DE):[/bold] {content_set['theme']['de']}")
        console.print(f"[bold]Theme (EN):[/bold] {content_set['theme']['en']}")
        console.print(f"[bold]Description:[/bold] {content_set['theme']['description_de']}\n")

        # Show content types
        console.print("[bold]Generated Content Types:[/bold]")
        for ctype, items in content_set['items'].items():
            console.print(f"  • {ctype}: {len(items)} item(s)")

        # Validate if not skipped
        if not skip_validation:
            from src.validator import ContentValidator

            console.print("\n[bold blue]Running validation on all items...[/bold blue]")
            validator = ContentValidator()

            all_valid = True
            for ctype, items in content_set['items'].items():
                with console.status(f"[bold blue]Validating {ctype}..."):
                    validation = validator.validate_batch(items, ctype)

                if validation['invalid'] > 0 or validation['duplicates'] > 0:
                    all_valid = False
                    console.print(f"[yellow]⚠ {ctype}: {validation['invalid']} invalid, {validation['duplicates']} duplicates[/yellow]")
                else:
                    console.print(f"[green]✓ {ctype}: All valid[/green]")

            if not all_valid:
                console.print("\n[yellow]⚠ Some items failed validation. Review carefully.[/yellow]")

        # Save to staging
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output = STAGING_DIR / f"content_set_{timestamp}.json"

        with open(output, 'w', encoding='utf-8') as f:
            json.dump(content_set, f, ensure_ascii=False, indent=2)

        console.print(f"\n[green]✓ Saved to: {output}[/green]")
        console.print(f"[green]✓ Log file: {log_file}[/green]\n")
        console.print(f"[bold]Next step:[/bold] Review with: [cyan]python cli.py review-set {output}[/cyan]")

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        logging.exception("Content set generation failed")
        raise click.Abort()

@cli.command()
@click.argument('staging_file', type=click.Path(exists=True))
def review_set(staging_file):
    """Review generated content set before upload"""
    import json
    from rich.panel import Panel
    from rich.prompt import Confirm

    staging_path = Path(staging_file)

    try:
        # Load staging file
        with open(staging_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        category = data['category']
        theme = data['theme']
        items_by_type = data['items']

        console.print(f"[bold blue]Review Content Set: {staging_path.name}[/bold blue]")
        console.print(f"[bold]Category:[/bold] {category}")
        console.print(f"[bold]Theme:[/bold] {theme['de']}")
        console.print(f"[bold]Description:[/bold] {theme['description_de']}\n")

        # Display each content type
        for content_type, items in items_by_type.items():
            console.print(f"\n[bold cyan]═══ {content_type} ({len(items)} items) ═══[/bold cyan]")

            for i, item in enumerate(items, 1):
                console.print(f"\n[bold]Item {i}:[/bold]")

                # Display based on content type
                if content_type == 'Talk':
                    console.print(Panel(
                        f"[cyan]DE:[/cyan] {item.get('de', '')}\n\n[cyan]EN:[/cyan] {item.get('en', '')}",
                        title="Talk Question"
                    ))
                elif content_type == 'LoveFact':
                    console.print(Panel(
                        f"[cyan]Title DE:[/cyan] {item.get('de_title', '')}\n[cyan]Title EN:[/cyan] {item.get('en_title', '')}\n\n[dim]{item.get('de_content', '')[:200]}...[/dim]",
                        title="LoveFact"
                    ))
                elif content_type == 'Challenges':
                    console.print(Panel(
                        f"[cyan]Title DE:[/cyan] {item.get('de_title', '')}\n[cyan]Subtitle DE:[/cyan] {item.get('de_subtitle', '')}",
                        title="Challenge"
                    ))
                elif content_type == 'Quiz':
                    console.print(Panel(
                        f"[cyan]Header:[/cyan] {item.get('de_header', '')}\n[cyan]Questions:[/cyan] {len(item.get('de_questions', []))}",
                        title="Quiz"
                    ))
                elif content_type == 'CardDeck':
                    console.print(Panel(
                        f"[cyan]Title:[/cyan] {item.get('de_title', '')}\n[cyan]Cards:[/cyan] {len(item.get('de_cards', []))}",
                        title="Card Deck"
                    ))

        # Ask for approval
        console.print("\n")
        approved = Confirm.ask("[bold]Approve this content set for upload?[/bold]")

        if approved:
            # Save approved set
            approved_file = staging_path.parent / f"{staging_path.stem}_approved.json"

            approved_data = {
                'category': category,
                'theme': theme,
                'generated_at': data.get('generated_at'),
                'items': items_by_type
            }

            with open(approved_file, 'w', encoding='utf-8') as f:
                json.dump(approved_data, f, ensure_ascii=False, indent=2)

            console.print(f"\n[green]✓ Approved and saved to:[/green]")
            console.print(f"  {approved_file}")
            console.print(f"\n[bold]Next step:[/bold] Upload with:")
            console.print(f"  [cyan]python cli.py upload-set {approved_file}[/cyan]")
        else:
            console.print("\n[yellow]Content set not approved[/yellow]")

    except Exception as e:
        console.print(f"[red]✗ Review failed[/red]")
        console.print(f"Error: {e}")
        logging.exception("Review failed")
        raise click.Abort()

@cli.command()
@click.argument('approved_file', type=click.Path(exists=True))
@click.option('--yes', '-y', is_flag=True, help='Skip confirmation prompt')
def upload_set(approved_file, yes):
    """Upload approved content set to Google Sheets"""
    from src.sheets_client import SheetsClient
    import json

    console.print(f"[bold green]Uploading content set: {approved_file}[/bold green]\n")

    try:
        # Load approved file
        with open(approved_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        category = data['category']
        theme = data['theme']
        items_by_type = data['items']

        console.print(f"[bold]Category:[/bold] {category}")
        console.print(f"[bold]Theme:[/bold] {theme['de']}")
        console.print(f"[bold]Content Types:[/bold] {', '.join(items_by_type.keys())}\n")

        # Confirm upload
        if not yes and not click.confirm("Upload this content set to Google Sheets?"):
            console.print("[yellow]Upload cancelled[/yellow]")
            return

        # Create client and upload each type
        client = SheetsClient()
        upload_summary = {}

        for content_type, items in items_by_type.items():
            console.print(f"\n[bold]Uploading {content_type}...[/bold]")

            with console.status(f"[bold green]Uploading {len(items)} {content_type} items..."):
                if content_type == 'Talk':
                    summary = client.upload_talk_content(items)
                    upload_summary[content_type] = summary
                    console.print(f"[green]✓ Uploaded {summary['items_uploaded']} {content_type} items[/green]")

                elif content_type == 'Challenges':
                    summary = client.upload_challenges_content(items)
                    upload_summary[content_type] = summary
                    console.print(f"[green]✓ Uploaded {summary['items_uploaded']} {content_type} items[/green]")

                elif content_type == 'LoveFact':
                    summary = client.upload_lovefact_content(items)
                    upload_summary[content_type] = summary
                    console.print(f"[green]✓ Uploaded {summary['items_uploaded']} {content_type} items[/green]")

                elif content_type == 'Quiz':
                    summary = client.upload_quiz_content(items)
                    upload_summary[content_type] = summary
                    console.print(f"[green]✓ Uploaded {summary['items_uploaded']} {content_type} items[/green]")

                elif content_type == 'CardDeck':
                    summary = client.upload_carddeck_content(items)
                    upload_summary[content_type] = summary
                    console.print(f"[green]✓ Uploaded {summary['items_uploaded']} {content_type} items[/green]")

                else:
                    console.print(f"[yellow]⚠ Unknown type: {content_type} - skipping[/yellow]")
                    continue

        # Archive file
        archive_path = Path(approved_file).parent / f"{Path(approved_file).stem}_uploaded.json"
        Path(approved_file).rename(archive_path)

        # Create Maps_overall entry
        console.print(f"\n[bold]Creating Maps_overall entry...[/bold]")
        try:
            # Determine subcategory based on category
            subcategory_map = {
                'Wachstum': ('Gemeinsam wachsen', 'Growing together'),
                'Liebe & Verbundenheit': ('', ''),  # Multiple subcategories, leave blank if unsure
                'Kommunikation': ('', ''),
                'Intimität & Sex': ('', ''),
                'Wertschätzung': ('', ''),
            }
            subcategory_de, subcategory_en = subcategory_map.get(category, ('', ''))
            
            map_entry = client.create_map_entry(
                category=category,
                theme=theme,
                content_types=list(items_by_type.keys()),
                subcategory_de=subcategory_de,
                subcategory_en=subcategory_en
            )
            console.print(f"[green]✓ Maps_overall entries created at row {map_entry['row']}, island {map_entry['island']} ({map_entry['rows_created']} rows)[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠ Could not create Maps_overall entry: {e}[/yellow]")
            logging.warning(f"Maps_overall entry creation failed: {e}")

        console.print(f"\n[bold green]✓ Upload complete![/bold green]")
        console.print(f"[bold]Uploaded content types:[/bold] {', '.join(upload_summary.keys())}")
        console.print(f"[bold]Archived:[/bold] {archive_path}")

        # Show what was not uploaded
        not_uploaded = [ct for ct in items_by_type.keys() if ct not in upload_summary]
        if not_uploaded:
            console.print(f"\n[yellow]Note: {', '.join(not_uploaded)} not uploaded (not yet implemented)[/yellow]")
            console.print(f"[dim]Data preserved in archived file for future upload[/dim]")

    except Exception as e:
        console.print(f"[red]✗ Upload failed[/red]")
        console.print(f"Error: {e}")
        logging.exception("Upload failed")
        raise click.Abort()

if __name__ == '__main__':
    cli()
