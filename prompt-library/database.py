"""
Database operations for Prompt Library Manager
"""
import sqlite3
from typing import List, Optional, Tuple
from datetime import datetime
from pathlib import Path
import json

from models import Prompt, Tag
import config


class Database:
    """Database manager for prompts"""

    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DB_PATH
        self.conn = None

    def connect(self):
        """Connect to database"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        # Enable foreign keys
        self.conn.execute('PRAGMA foreign_keys = ON')
        return self.conn

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def init_db(self):
        """Initialize database schema"""
        cursor = self.conn.cursor()

        # Create prompts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT,
                description TEXT,
                source TEXT,
                use_count INTEGER DEFAULT 0,
                rating INTEGER CHECK(rating >= 1 AND rating <= 5),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Create tags table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')

        # Create prompt_tags association table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS prompt_tags (
                prompt_id INTEGER,
                tag_id INTEGER,
                FOREIGN KEY (prompt_id) REFERENCES prompts(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE,
                PRIMARY KEY (prompt_id, tag_id)
            )
        ''')

        # Create FTS5 virtual table for full-text search
        try:
            cursor.execute('''
                CREATE VIRTUAL TABLE IF NOT EXISTS prompts_fts USING fts5(
                    title, content, description,
                    content='prompts',
                    content_rowid='id'
                )
            ''')

            # Create triggers to keep FTS index in sync
            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS prompts_ai AFTER INSERT ON prompts BEGIN
                    INSERT INTO prompts_fts(rowid, title, content, description)
                    VALUES (new.id, new.title, new.content, new.description);
                END
            ''')

            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS prompts_ad AFTER DELETE ON prompts BEGIN
                    DELETE FROM prompts_fts WHERE rowid = old.id;
                END
            ''')

            cursor.execute('''
                CREATE TRIGGER IF NOT EXISTS prompts_au AFTER UPDATE ON prompts BEGIN
                    UPDATE prompts_fts
                    SET title = new.title,
                        content = new.content,
                        description = new.description
                    WHERE rowid = new.id;
                END
            ''')
        except sqlite3.OperationalError:
            # FTS5 not available, will use LIKE queries
            pass

        self.conn.commit()

    def add_prompt(self, prompt: Prompt) -> int:
        """Add a new prompt to database"""
        cursor = self.conn.cursor()

        cursor.execute('''
            INSERT INTO prompts (title, content, category, description, source, rating, use_count)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (prompt.title, prompt.content, prompt.category, prompt.description,
              prompt.source, prompt.rating, prompt.use_count))

        prompt_id = cursor.lastrowid

        # Add tags
        if prompt.tags:
            self._add_tags(prompt_id, prompt.tags)

        self.conn.commit()
        return prompt_id

    def _add_tags(self, prompt_id: int, tags: List[str]):
        """Add tags to a prompt"""
        cursor = self.conn.cursor()

        for tag_name in tags:
            tag_name = tag_name.strip().lower()
            if not tag_name:
                continue

            # Insert or get tag
            cursor.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (tag_name,))
            cursor.execute('SELECT id FROM tags WHERE name = ?', (tag_name,))
            tag_id = cursor.fetchone()[0]

            # Link tag to prompt
            cursor.execute(
                'INSERT OR IGNORE INTO prompt_tags (prompt_id, tag_id) VALUES (?, ?)',
                (prompt_id, tag_id)
            )

    def get_prompt(self, prompt_id: int) -> Optional[Prompt]:
        """Get a prompt by ID"""
        cursor = self.conn.cursor()

        cursor.execute('SELECT * FROM prompts WHERE id = ?', (prompt_id,))
        row = cursor.fetchone()

        if not row:
            return None

        # Get tags
        cursor.execute('''
            SELECT t.name FROM tags t
            JOIN prompt_tags pt ON t.id = pt.tag_id
            WHERE pt.prompt_id = ?
        ''', (prompt_id,))
        tags = [row[0] for row in cursor.fetchall()]

        return self._row_to_prompt(row, tags)

    def _row_to_prompt(self, row, tags: List[str] = None) -> Prompt:
        """Convert database row to Prompt object"""
        return Prompt(
            id=row['id'],
            title=row['title'],
            content=row['content'],
            category=row['category'],
            description=row['description'],
            source=row['source'],
            rating=row['rating'],
            use_count=row['use_count'],
            created_at=datetime.fromisoformat(row['created_at']) if row['created_at'] else None,
            updated_at=datetime.fromisoformat(row['updated_at']) if row['updated_at'] else None,
            tags=tags or []
        )

    def list_prompts(self, category: str = None, tag: str = None,
                     rating_min: int = None, created_after: str = None,
                     limit: int = None, offset: int = 0) -> List[Prompt]:
        """List prompts with optional filters"""
        cursor = self.conn.cursor()

        query = 'SELECT DISTINCT p.* FROM prompts p'
        conditions = []
        params = []

        # Join with tags if filtering by tag
        if tag:
            query += ' JOIN prompt_tags pt ON p.id = pt.prompt_id'
            query += ' JOIN tags t ON pt.tag_id = t.id'
            conditions.append('t.name = ?')
            params.append(tag.lower())

        # Add filters
        if category:
            conditions.append('p.category = ?')
            params.append(category)

        if rating_min:
            conditions.append('p.rating >= ?')
            params.append(rating_min)

        if created_after:
            conditions.append('p.created_at >= ?')
            params.append(created_after)

        # Build WHERE clause
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)

        # Order by most recent
        query += ' ORDER BY p.created_at DESC'

        # Add limit and offset
        if limit:
            query += f' LIMIT {limit} OFFSET {offset}'

        cursor.execute(query, params)
        rows = cursor.fetchall()

        prompts = []
        for row in rows:
            # Get tags for each prompt
            cursor.execute('''
                SELECT t.name FROM tags t
                JOIN prompt_tags pt ON t.id = pt.tag_id
                WHERE pt.prompt_id = ?
            ''', (row['id'],))
            tags = [r[0] for r in cursor.fetchall()]

            prompts.append(self._row_to_prompt(row, tags))

        return prompts

    def update_prompt(self, prompt_id: int, **kwargs) -> bool:
        """Update a prompt"""
        cursor = self.conn.cursor()

        # Check if prompt exists
        cursor.execute('SELECT id FROM prompts WHERE id = ?', (prompt_id,))
        if not cursor.fetchone():
            return False

        # Build update query
        update_fields = []
        params = []

        allowed_fields = ['title', 'content', 'category', 'description', 'source', 'rating']
        for field in allowed_fields:
            if field in kwargs:
                update_fields.append(f'{field} = ?')
                params.append(kwargs[field])

        if not update_fields:
            return False

        # Always update updated_at
        update_fields.append('updated_at = CURRENT_TIMESTAMP')
        params.append(prompt_id)

        query = f"UPDATE prompts SET {', '.join(update_fields)} WHERE id = ?"
        cursor.execute(query, params)

        # Update tags if provided
        if 'tags' in kwargs:
            # Remove old tags
            cursor.execute('DELETE FROM prompt_tags WHERE prompt_id = ?', (prompt_id,))
            # Add new tags
            self._add_tags(prompt_id, kwargs['tags'])

        self.conn.commit()
        return True

    def delete_prompt(self, prompt_id: int) -> bool:
        """Delete a prompt"""
        cursor = self.conn.cursor()
        cursor.execute('DELETE FROM prompts WHERE id = ?', (prompt_id,))
        deleted = cursor.rowcount > 0
        self.conn.commit()
        return deleted

    def search_prompts(self, query: str, category: str = None,
                       tag: str = None, rating_min: int = None) -> List[Prompt]:
        """Search prompts using full-text search or LIKE"""
        cursor = self.conn.cursor()

        # Try FTS5 first
        try:
            sql = '''
                SELECT p.* FROM prompts p
                JOIN prompts_fts fts ON p.id = fts.rowid
                WHERE prompts_fts MATCH ?
            '''
            params = [query]

            # Add additional filters
            if category:
                sql += ' AND p.category = ?'
                params.append(category)

            if rating_min:
                sql += ' AND p.rating >= ?'
                params.append(rating_min)

            if tag:
                sql += ''' AND p.id IN (
                    SELECT pt.prompt_id FROM prompt_tags pt
                    JOIN tags t ON pt.tag_id = t.id
                    WHERE t.name = ?
                )'''
                params.append(tag.lower())

            sql += ' ORDER BY p.created_at DESC'

            cursor.execute(sql, params)
        except sqlite3.OperationalError:
            # Fallback to LIKE search
            sql = '''
                SELECT DISTINCT p.* FROM prompts p
                WHERE (p.title LIKE ? OR p.content LIKE ? OR p.description LIKE ?)
            '''
            search_term = f'%{query}%'
            params = [search_term, search_term, search_term]

            if category:
                sql += ' AND p.category = ?'
                params.append(category)

            if rating_min:
                sql += ' AND p.rating >= ?'
                params.append(rating_min)

            if tag:
                sql += ''' AND p.id IN (
                    SELECT pt.prompt_id FROM prompt_tags pt
                    JOIN tags t ON pt.tag_id = t.id
                    WHERE t.name = ?
                )'''
                params.append(tag.lower())

            sql += ' ORDER BY p.created_at DESC'

            cursor.execute(sql, params)

        rows = cursor.fetchall()

        prompts = []
        for row in rows:
            # Get tags
            cursor.execute('''
                SELECT t.name FROM tags t
                JOIN prompt_tags pt ON t.id = pt.tag_id
                WHERE pt.prompt_id = ?
            ''', (row['id'],))
            tags = [r[0] for r in cursor.fetchall()]

            prompts.append(self._row_to_prompt(row, tags))

        return prompts

    def get_all_tags(self) -> List[Tag]:
        """Get all tags with usage count"""
        cursor = self.conn.cursor()

        cursor.execute('''
            SELECT t.id, t.name, COUNT(pt.prompt_id) as use_count
            FROM tags t
            LEFT JOIN prompt_tags pt ON t.id = pt.tag_id
            GROUP BY t.id, t.name
            ORDER BY use_count DESC, t.name ASC
        ''')

        tags = []
        for row in cursor.fetchall():
            tags.append(Tag(
                id=row['id'],
                name=row['name'],
                use_count=row['use_count']
            ))

        return tags

    def rename_tag(self, old_name: str, new_name: str) -> bool:
        """Rename a tag"""
        cursor = self.conn.cursor()

        try:
            cursor.execute('UPDATE tags SET name = ? WHERE name = ?',
                          (new_name.lower(), old_name.lower()))
            updated = cursor.rowcount > 0
            self.conn.commit()
            return updated
        except sqlite3.IntegrityError:
            # New name already exists
            return False

    def merge_tags(self, source_tags: List[str], target_tag: str) -> bool:
        """Merge multiple tags into one"""
        cursor = self.conn.cursor()

        # Ensure target tag exists
        cursor.execute('INSERT OR IGNORE INTO tags (name) VALUES (?)', (target_tag.lower(),))
        cursor.execute('SELECT id FROM tags WHERE name = ?', (target_tag.lower(),))
        target_id = cursor.fetchone()[0]

        # Merge each source tag
        for source_tag in source_tags:
            source_tag = source_tag.strip().lower()
            if source_tag == target_tag.lower():
                continue

            cursor.execute('SELECT id FROM tags WHERE name = ?', (source_tag,))
            row = cursor.fetchone()
            if not row:
                continue

            source_id = row[0]

            # Update all prompts using source tag to use target tag
            cursor.execute('''
                INSERT OR IGNORE INTO prompt_tags (prompt_id, tag_id)
                SELECT prompt_id, ? FROM prompt_tags WHERE tag_id = ?
            ''', (target_id, source_id))

            # Delete old associations and tag
            cursor.execute('DELETE FROM prompt_tags WHERE tag_id = ?', (source_id,))
            cursor.execute('DELETE FROM tags WHERE id = ?', (source_id,))

        self.conn.commit()
        return True

    def get_stats(self) -> dict:
        """Get library statistics"""
        cursor = self.conn.cursor()

        # Total prompts
        cursor.execute('SELECT COUNT(*) FROM prompts')
        total_prompts = cursor.fetchone()[0]

        # Category distribution
        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM prompts
            WHERE category IS NOT NULL
            GROUP BY category
            ORDER BY count DESC
        ''')
        categories = {row['category']: row['count'] for row in cursor.fetchall()}

        # Top tags
        cursor.execute('''
            SELECT t.name, COUNT(pt.prompt_id) as count
            FROM tags t
            JOIN prompt_tags pt ON t.id = pt.tag_id
            GROUP BY t.name
            ORDER BY count DESC
            LIMIT 10
        ''')
        top_tags = [(row['name'], row['count']) for row in cursor.fetchall()]

        # Average rating
        cursor.execute('SELECT AVG(rating) FROM prompts WHERE rating IS NOT NULL')
        avg_rating_row = cursor.fetchone()
        avg_rating = avg_rating_row[0] if avg_rating_row[0] else 0

        # Recent additions (last 7 days)
        cursor.execute('''
            SELECT COUNT(*) FROM prompts
            WHERE created_at >= datetime('now', '-7 days')
        ''')
        recent_count = cursor.fetchone()[0]

        return {
            'total_prompts': total_prompts,
            'categories': categories,
            'top_tags': top_tags,
            'avg_rating': avg_rating,
            'recent_count': recent_count
        }

    def increment_use_count(self, prompt_id: int):
        """Increment use count for a prompt"""
        cursor = self.conn.cursor()
        cursor.execute('UPDATE prompts SET use_count = use_count + 1 WHERE id = ?',
                      (prompt_id,))
        self.conn.commit()
