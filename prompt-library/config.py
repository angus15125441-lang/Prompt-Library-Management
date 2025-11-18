"""
Configuration file for Prompt Library Manager
"""
import os
from pathlib import Path

# Database configuration
BASE_DIR = Path(__file__).parent
DB_PATH = os.getenv('PROMPT_DB_PATH', BASE_DIR / 'prompts.db')

# Default categories
DEFAULT_CATEGORIES = [
    'automotive-design',
    'image-generation',
    'code-assistant',
    'writing',
    'research',
    'other'
]

# Application settings
APP_NAME = 'Prompt Library Manager'
APP_VERSION = '1.0.0'

# Display settings
DEFAULT_LIST_LIMIT = 20
TABLE_FORMAT = 'grid'  # for tabulate library

# Web interface settings (optional)
WEB_HOST = '0.0.0.0'
WEB_PORT = 5000
WEB_DEBUG = True
