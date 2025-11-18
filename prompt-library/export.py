"""
Import/Export functionality for Prompt Library Manager
"""
import json
import csv
from typing import List
from pathlib import Path

from models import Prompt


class Exporter:
    """Export prompts to various formats"""

    @staticmethod
    def to_json(prompts: List[Prompt], output_file: str):
        """Export prompts to JSON file"""
        data = [prompt.to_dict() for prompt in prompts]

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def to_markdown(prompts: List[Prompt], output_file: str):
        """Export prompts to Markdown file"""
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write('# Prompt Library\n\n')
            f.write(f'Total prompts: {len(prompts)}\n\n')
            f.write('---\n\n')

            for prompt in prompts:
                f.write(f'## {prompt.title}\n\n')

                if prompt.category:
                    f.write(f'**Category:** {prompt.category}\n\n')

                if prompt.tags:
                    tags_str = ', '.join([f'`{tag}`' for tag in prompt.tags])
                    f.write(f'**Tags:** {tags_str}\n\n')

                if prompt.description:
                    f.write(f'**Description:** {prompt.description}\n\n')

                if prompt.source:
                    f.write(f'**Source:** {prompt.source}\n\n')

                if prompt.rating:
                    stars = '⭐' * prompt.rating
                    f.write(f'**Rating:** {stars} ({prompt.rating}/5)\n\n')

                f.write('**Content:**\n\n')
                f.write('```\n')
                f.write(prompt.content)
                f.write('\n```\n\n')

                f.write(f'*Created: {prompt.created_at.strftime("%Y-%m-%d %H:%M:%S") if prompt.created_at else "N/A"}*\n\n')
                f.write('---\n\n')

    @staticmethod
    def to_csv(prompts: List[Prompt], output_file: str):
        """Export prompts to CSV file"""
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)

            # Header
            writer.writerow(['ID', 'Title', 'Content', 'Category', 'Tags',
                           'Description', 'Source', 'Rating', 'Use Count',
                           'Created At', 'Updated At'])

            # Data
            for prompt in prompts:
                writer.writerow([
                    prompt.id,
                    prompt.title,
                    prompt.content,
                    prompt.category or '',
                    ','.join(prompt.tags),
                    prompt.description or '',
                    prompt.source or '',
                    prompt.rating or '',
                    prompt.use_count,
                    prompt.created_at.isoformat() if prompt.created_at else '',
                    prompt.updated_at.isoformat() if prompt.updated_at else ''
                ])


class Importer:
    """Import prompts from various formats"""

    @staticmethod
    def from_json(input_file: str) -> List[Prompt]:
        """Import prompts from JSON file"""
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        prompts = []
        for item in data:
            # Don't import IDs to avoid conflicts
            item.pop('id', None)
            prompts.append(Prompt.from_dict(item))

        return prompts

    @staticmethod
    def from_csv(input_file: str) -> List[Prompt]:
        """Import prompts from CSV file"""
        prompts = []

        with open(input_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)

            for row in reader:
                tags = [tag.strip() for tag in row['Tags'].split(',') if tag.strip()]

                prompt = Prompt(
                    title=row['Title'],
                    content=row['Content'],
                    category=row['Category'] or None,
                    description=row['Description'] or None,
                    source=row['Source'] or None,
                    rating=int(row['Rating']) if row['Rating'] else None,
                    tags=tags
                )
                prompts.append(prompt)

        return prompts
