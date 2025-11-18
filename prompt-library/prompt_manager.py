#!/usr/bin/env python3
"""
Prompt Library Manager - CLI Tool
Manage your AI prompts with ease
"""
import sys
import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.markdown import Markdown
from tabulate import tabulate

from database import Database
from models import Prompt
from export import Exporter, Importer
import config

console = Console()


@click.group()
@click.version_option(version=config.APP_VERSION, prog_name=config.APP_NAME)
def cli():
    """Prompt Library Manager - Manage your AI prompts"""
    pass


@cli.command()
def init():
    """Initialize the database"""
    db_path = config.DB_PATH

    if Path(db_path).exists():
        if not click.confirm(f'Database already exists at {db_path}. Reinitialize?'):
            console.print('[yellow]Cancelled.[/yellow]')
            return

    with Database(db_path) as db:
        db.init_db()

    console.print(f'[green]✓[/green] Database initialized at: {db_path}')


@cli.command()
@click.option('-i', '--interactive', is_flag=True, help='Interactive mode')
@click.option('--title', help='Prompt title')
@click.option('--content', help='Prompt content')
@click.option('--category', help='Category')
@click.option('--tags', help='Comma-separated tags')
@click.option('--description', help='Short description')
@click.option('--source', help='Source')
@click.option('--rating', type=click.IntRange(1, 5), help='Rating (1-5)')
def add(interactive, title, content, category, tags, description, source, rating):
    """Add a new prompt"""
    if interactive:
        # Interactive mode
        console.print('[bold cyan]Add New Prompt (Interactive Mode)[/bold cyan]\n')

        title = click.prompt('Title', type=str)
        content = click.prompt('Content (multiline, Ctrl+D when done)', type=str,
                              prompt_suffix='\n', default='', show_default=False)

        # For multiline input
        if not content:
            console.print('[dim]Enter content (press Ctrl+D or Ctrl+Z on empty line to finish):[/dim]')
            lines = []
            try:
                while True:
                    line = input()
                    lines.append(line)
            except EOFError:
                content = '\n'.join(lines)

        category = click.prompt('Category', default='', show_default=False)
        tags_input = click.prompt('Tags (comma-separated)', default='', show_default=False)
        description = click.prompt('Description', default='', show_default=False)
        source = click.prompt('Source', default='', show_default=False)
        rating_input = click.prompt('Rating (1-5)', default='', show_default=False)

        tags = [t.strip() for t in tags_input.split(',') if t.strip()] if tags_input else []
        rating = int(rating_input) if rating_input else None
    else:
        # Command-line mode
        if not title or not content:
            console.print('[red]Error: --title and --content are required[/red]')
            return

        tags = [t.strip() for t in tags.split(',') if t.strip()] if tags else []

    # Create prompt
    prompt = Prompt(
        title=title,
        content=content,
        category=category or None,
        description=description or None,
        source=source or None,
        rating=rating,
        tags=tags
    )

    # Save to database
    with Database() as db:
        prompt_id = db.add_prompt(prompt)

    console.print(f'\n[green]✓[/green] Prompt added successfully! ID: {prompt_id}')


@cli.command()
@click.option('--category', help='Filter by category')
@click.option('--tag', help='Filter by tag')
@click.option('--rating', help='Filter by minimum rating (e.g., 4+)')
@click.option('--created-after', help='Filter by creation date (YYYY-MM-DD)')
@click.option('--limit', type=int, default=config.DEFAULT_LIST_LIMIT, help='Limit results')
@click.option('--offset', type=int, default=0, help='Offset for pagination')
@click.option('--format', 'output_format', type=click.Choice(['table', 'simple', 'json']),
              default='table', help='Output format')
def list(category, tag, rating, created_after, limit, offset, output_format):
    """List all prompts"""
    rating_min = None
    if rating and rating.endswith('+'):
        rating_min = int(rating[:-1])

    with Database() as db:
        prompts = db.list_prompts(
            category=category,
            tag=tag,
            rating_min=rating_min,
            created_after=created_after,
            limit=limit,
            offset=offset
        )

    if not prompts:
        console.print('[yellow]No prompts found.[/yellow]')
        return

    if output_format == 'json':
        import json
        print(json.dumps([p.to_dict() for p in prompts], indent=2))
        return

    # Table format
    if output_format == 'table':
        table = Table(title=f"Prompts ({len(prompts)} found)", show_header=True)
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Title", style="bold")
        table.add_column("Category", style="green")
        table.add_column("Tags", style="magenta")
        table.add_column("Rating", style="yellow")
        table.add_column("Created", style="dim")

        for p in prompts:
            tags_str = ', '.join(p.tags[:3])  # Show first 3 tags
            if len(p.tags) > 3:
                tags_str += f' +{len(p.tags)-3}'

            rating_str = '⭐' * p.rating if p.rating else '-'
            created_str = p.created_at.strftime('%Y-%m-%d') if p.created_at else '-'

            table.add_row(
                str(p.id),
                p.title[:50] + '...' if len(p.title) > 50 else p.title,
                p.category or '-',
                tags_str or '-',
                rating_str,
                created_str
            )

        console.print(table)
    else:
        # Simple format
        for p in prompts:
            console.print(f'[cyan]{p.id}[/cyan] - [bold]{p.title}[/bold]')
            if p.category:
                console.print(f'  Category: [green]{p.category}[/green]')
            if p.tags:
                console.print(f'  Tags: [magenta]{", ".join(p.tags)}[/magenta]')
            console.print()


@cli.command()
@click.argument('prompt_id', type=int)
@click.option('--increment-use', is_flag=True, help='Increment use count')
def show(prompt_id, increment_use):
    """Show prompt details"""
    with Database() as db:
        prompt = db.get_prompt(prompt_id)

        if not prompt:
            console.print(f'[red]Error: Prompt #{prompt_id} not found[/red]')
            return

        if increment_use:
            db.increment_use_count(prompt_id)
            prompt.use_count += 1

    # Display prompt details
    console.print()
    console.print(Panel(f'[bold]{prompt.title}[/bold]', title=f'Prompt #{prompt.id}'))
    console.print()

    # Metadata
    metadata = []
    if prompt.category:
        metadata.append(f'[green]Category:[/green] {prompt.category}')
    if prompt.tags:
        metadata.append(f'[magenta]Tags:[/magenta] {", ".join(prompt.tags)}')
    if prompt.rating:
        metadata.append(f'[yellow]Rating:[/yellow] {"⭐" * prompt.rating} ({prompt.rating}/5)')
    if prompt.source:
        metadata.append(f'[blue]Source:[/blue] {prompt.source}')

    metadata.append(f'[dim]Use Count:[/dim] {prompt.use_count}')
    metadata.append(f'[dim]Created:[/dim] {prompt.created_at.strftime("%Y-%m-%d %H:%M:%S") if prompt.created_at else "N/A"}')

    for line in metadata:
        console.print(line)

    console.print()

    # Description
    if prompt.description:
        console.print('[bold]Description:[/bold]')
        console.print(prompt.description)
        console.print()

    # Content
    console.print('[bold]Content:[/bold]')
    console.print(Panel(prompt.content, border_style='dim'))
    console.print()


@cli.command()
@click.argument('prompt_id', type=int)
@click.option('--title', help='New title')
@click.option('--content', help='New content')
@click.option('--category', help='New category')
@click.option('--tags', help='New tags (comma-separated)')
@click.option('--description', help='New description')
@click.option('--source', help='New source')
@click.option('--rating', type=click.IntRange(1, 5), help='New rating (1-5)')
def update(prompt_id, title, content, category, tags, description, source, rating):
    """Update a prompt"""
    updates = {}

    if title:
        updates['title'] = title
    if content:
        updates['content'] = content
    if category:
        updates['category'] = category
    if description:
        updates['description'] = description
    if source:
        updates['source'] = source
    if rating:
        updates['rating'] = rating
    if tags:
        updates['tags'] = [t.strip() for t in tags.split(',') if t.strip()]

    if not updates:
        console.print('[yellow]No updates specified.[/yellow]')
        return

    with Database() as db:
        success = db.update_prompt(prompt_id, **updates)

    if success:
        console.print(f'[green]✓[/green] Prompt #{prompt_id} updated successfully!')
    else:
        console.print(f'[red]Error: Prompt #{prompt_id} not found[/red]')


@cli.command()
@click.argument('prompt_id', type=int)
@click.option('-f', '--force', is_flag=True, help='Force delete without confirmation')
def delete(prompt_id, force):
    """Delete a prompt"""
    with Database() as db:
        # Check if exists
        prompt = db.get_prompt(prompt_id)
        if not prompt:
            console.print(f'[red]Error: Prompt #{prompt_id} not found[/red]')
            return

        # Confirm deletion
        if not force:
            console.print(f'\n[bold]Prompt to delete:[/bold] {prompt.title}')
            if not click.confirm('Are you sure you want to delete this prompt?'):
                console.print('[yellow]Cancelled.[/yellow]')
                return

        # Delete
        db.delete_prompt(prompt_id)

    console.print(f'[green]✓[/green] Prompt #{prompt_id} deleted successfully!')


@cli.command()
@click.argument('query')
@click.option('--category', help='Filter by category')
@click.option('--tag', help='Filter by tag')
@click.option('--rating', help='Filter by minimum rating (e.g., 4+)')
@click.option('--format', 'output_format', type=click.Choice(['table', 'simple']),
              default='table', help='Output format')
def search(query, category, tag, rating, output_format):
    """Search prompts by keyword"""
    rating_min = None
    if rating and rating.endswith('+'):
        rating_min = int(rating[:-1])

    with Database() as db:
        prompts = db.search_prompts(
            query=query,
            category=category,
            tag=tag,
            rating_min=rating_min
        )

    if not prompts:
        console.print(f'[yellow]No prompts found for query: "{query}"[/yellow]')
        return

    console.print(f'\n[bold]Found {len(prompts)} prompt(s) for "{query}"[/bold]\n')

    # Use same display as list command
    if output_format == 'table':
        table = Table(show_header=True)
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Title", style="bold")
        table.add_column("Category", style="green")
        table.add_column("Tags", style="magenta")
        table.add_column("Rating", style="yellow")

        for p in prompts:
            tags_str = ', '.join(p.tags[:3])
            if len(p.tags) > 3:
                tags_str += f' +{len(p.tags)-3}'

            rating_str = '⭐' * p.rating if p.rating else '-'

            table.add_row(
                str(p.id),
                p.title[:60] + '...' if len(p.title) > 60 else p.title,
                p.category or '-',
                tags_str or '-',
                rating_str
            )

        console.print(table)
    else:
        for p in prompts:
            console.print(f'[cyan]{p.id}[/cyan] - [bold]{p.title}[/bold]')
            # Show snippet of content
            snippet = p.content[:100] + '...' if len(p.content) > 100 else p.content
            console.print(f'  {snippet}')
            console.print()


@cli.command()
@click.option('--sort', type=click.Choice(['name', 'count']), default='count',
              help='Sort by name or usage count')
def tags(sort):
    """List all tags"""
    with Database() as db:
        tag_list = db.get_all_tags()

    if not tag_list:
        console.print('[yellow]No tags found.[/yellow]')
        return

    if sort == 'name':
        tag_list = sorted(tag_list, key=lambda t: t.name)

    table = Table(title=f"Tags ({len(tag_list)} total)", show_header=True)
    table.add_column("Tag", style="magenta")
    table.add_column("Usage Count", style="cyan", justify="right")

    for tag in tag_list:
        table.add_row(tag.name, str(tag.use_count))

    console.print(table)


@cli.command()
@click.argument('old_name')
@click.argument('new_name')
def tag_rename(old_name, new_name):
    """Rename a tag"""
    with Database() as db:
        success = db.rename_tag(old_name, new_name)

    if success:
        console.print(f'[green]✓[/green] Tag "{old_name}" renamed to "{new_name}"')
    else:
        console.print(f'[red]Error: Could not rename tag (may not exist or new name already exists)[/red]')


@cli.command()
@click.argument('source_tags')
@click.argument('target_tag')
def tag_merge(source_tags, target_tag):
    """Merge multiple tags into one (SOURCE_TAGS is comma-separated)"""
    tags = [t.strip() for t in source_tags.split(',') if t.strip()]

    if not tags:
        console.print('[red]Error: No source tags specified[/red]')
        return

    console.print(f'\n[bold]Merging tags:[/bold] {", ".join(tags)}')
    console.print(f'[bold]Into:[/bold] {target_tag}\n')

    if not click.confirm('Continue?'):
        console.print('[yellow]Cancelled.[/yellow]')
        return

    with Database() as db:
        db.merge_tags(tags, target_tag)

    console.print(f'[green]✓[/green] Tags merged successfully!')


@cli.command()
@click.option('--format', 'output_format', type=click.Choice(['json', 'markdown', 'csv']),
              default='json', help='Export format')
@click.option('--output', '-o', required=True, help='Output file path')
@click.option('--category', help='Export only this category')
@click.option('--tag', help='Export only prompts with this tag')
def export(output_format, output, category, tag):
    """Export prompts to file"""
    with Database() as db:
        prompts = db.list_prompts(category=category, tag=tag, limit=None)

    if not prompts:
        console.print('[yellow]No prompts to export.[/yellow]')
        return

    exporter = Exporter()

    try:
        if output_format == 'json':
            exporter.to_json(prompts, output)
        elif output_format == 'markdown':
            exporter.to_markdown(prompts, output)
        elif output_format == 'csv':
            exporter.to_csv(prompts, output)

        console.print(f'[green]✓[/green] Exported {len(prompts)} prompt(s) to: {output}')
    except Exception as e:
        console.print(f'[red]Error exporting: {e}[/red]')


@cli.command('import')
@click.option('--file', '-f', 'input_file', required=True, help='Input file path')
@click.option('--format', 'input_format', type=click.Choice(['json', 'csv']),
              help='Import format (auto-detected if not specified)')
def import_cmd(input_file, input_format):
    """Import prompts from file"""
    if not Path(input_file).exists():
        console.print(f'[red]Error: File not found: {input_file}[/red]')
        return

    # Auto-detect format
    if not input_format:
        if input_file.endswith('.json'):
            input_format = 'json'
        elif input_file.endswith('.csv'):
            input_format = 'csv'
        else:
            console.print('[red]Error: Cannot detect format. Please specify --format[/red]')
            return

    importer = Importer()

    try:
        if input_format == 'json':
            prompts = importer.from_json(input_file)
        elif input_format == 'csv':
            prompts = importer.from_csv(input_file)

        console.print(f'\n[bold]Found {len(prompts)} prompt(s) to import[/bold]\n')

        if not click.confirm('Continue with import?'):
            console.print('[yellow]Cancelled.[/yellow]')
            return

        # Import to database
        with Database() as db:
            for prompt in prompts:
                db.add_prompt(prompt)

        console.print(f'[green]✓[/green] Imported {len(prompts)} prompt(s) successfully!')

    except Exception as e:
        console.print(f'[red]Error importing: {e}[/red]')


@cli.command()
def stats():
    """Show library statistics"""
    with Database() as db:
        stats_data = db.get_stats()

    console.print()
    console.print(Panel('[bold cyan]Prompt Library Statistics[/bold cyan]'))
    console.print()

    # Total prompts
    console.print(f'[bold]Total Prompts:[/bold] {stats_data["total_prompts"]}')
    console.print()

    # Category distribution
    if stats_data['categories']:
        console.print('[bold]Category Distribution:[/bold]')
        for category, count in stats_data['categories'].items():
            bar = '█' * (count // 2 + 1)
            console.print(f'  {category:20s} {bar} {count}')
        console.print()

    # Top tags
    if stats_data['top_tags']:
        console.print('[bold]Top 10 Tags:[/bold]')
        for i, (tag, count) in enumerate(stats_data['top_tags'], 1):
            console.print(f'  {i:2d}. [magenta]{tag}[/magenta] ({count} prompts)')
        console.print()

    # Average rating
    avg_rating = stats_data['avg_rating']
    if avg_rating > 0:
        console.print(f'[bold]Average Rating:[/bold] {avg_rating:.1f} / 5.0 {"⭐" * round(avg_rating)}')
    else:
        console.print('[bold]Average Rating:[/bold] No ratings yet')
    console.print()

    # Recent additions
    console.print(f'[bold]Recent Additions:[/bold] {stats_data["recent_count"]} prompts (last 7 days)')
    console.print()


if __name__ == '__main__':
    cli()
