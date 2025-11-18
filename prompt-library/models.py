"""
Data models for Prompt Library Manager
"""
from dataclasses import dataclass, field
from typing import List, Optional
from datetime import datetime


@dataclass
class Prompt:
    """Prompt entity model"""
    id: Optional[int] = None
    title: str = ""
    content: str = ""
    category: Optional[str] = None
    description: Optional[str] = None
    source: Optional[str] = None
    rating: Optional[int] = None
    use_count: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)

    def to_dict(self):
        """Convert to dictionary for JSON export"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'category': self.category,
            'description': self.description,
            'source': self.source,
            'rating': self.rating,
            'use_count': self.use_count,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'tags': self.tags
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Create Prompt from dictionary"""
        created_at = data.get('created_at')
        updated_at = data.get('updated_at')

        if isinstance(created_at, str):
            from dateutil.parser import parse
            created_at = parse(created_at)

        if isinstance(updated_at, str):
            from dateutil.parser import parse
            updated_at = parse(updated_at)

        return cls(
            id=data.get('id'),
            title=data.get('title', ''),
            content=data.get('content', ''),
            category=data.get('category'),
            description=data.get('description'),
            source=data.get('source'),
            rating=data.get('rating'),
            use_count=data.get('use_count', 0),
            created_at=created_at,
            updated_at=updated_at,
            tags=data.get('tags', [])
        )


@dataclass
class Tag:
    """Tag entity model"""
    id: Optional[int] = None
    name: str = ""
    use_count: int = 0

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'use_count': self.use_count
        }
