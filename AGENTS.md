# AGENTS.md - Agent Coding Guidelines

This file provides guidelines for agentic coding agents working in this repository.

## Output Language
- Output in Russian
- Generate AGENTS.md in Russian using the /init command

## Project Overview

Python console application for parsing and storing table tennis match statistics. Fetches HTML data, parses match information, and saves it to a PostgreSQL database.

## Tech Stack

- **Python**: 3.14
- **Database**: PostgreSQL (via SQLAlchemy ORM)
- **HTML Parsing**: BeautifulSoup4
- **HTTP**: requests
- **Config**: python-dotenv
- **DB Driver**: psycopg2-binary

---

## Build & Run Commands

### Setup

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv venv
uv sync

cp .example.env .env
```

### Run

```bash
uv run python parser.py                    # Show help
uv run python parser.py -p 6490cf5         # Load player data
```

### Testing

**No test framework configured.** To add tests:

```bash
uv add --dev pytest pytest-cov

uv run pytest                              # Run all tests
uv run pytest tests/test_parser.py          # Run single file
uv run pytest tests/test_parser.py::test_parse_html  # Run single function
uv run pytest -k "test_parse"               # Run matching pattern
```

## uv Usage Guidelines

- Always use `uv run python` instead of bare `python` or `python3`
- Use `uv add <package>` or `uv add --dev <package>` to install dependencies
- Never use bare `pip install` — it bypasses the lockfile

---

## Code Style Guidelines

### Imports

Standard library first, then third-party, then local. Separate groups with blank lines. Sort alphabetically.

```python
import sys
from datetime import datetime

import requests
from bs4 import BeautifulSoup
from sqlalchemy import create_engine

from config import config
from database import db
from models import Match
```

### Naming Conventions

- Variables/functions: snake_case (`fetch_html`, `match_data`)
- Classes: PascalCase (`MatchParser`, `Database`)
- Constants: UPPER_SNAKE_CASE (`DATABASE_URL`)
- Private members: prefix with underscore (`_private_method`)

### Type Hints

Use type hints for function parameters and return values:

```python
def fetch_html(self, url: str) -> str: ...
def parse_html(self, html_content: str) -> List[Match]: ...
def get_player_name(player_id: Optional[str] = None) -> str: ...
```

### Docstrings

Use docstrings for public methods and classes.

### Error Handling

Catch specific exceptions, always close resources in `finally` blocks.

```python
try:
    response = self.session.get(url)
    response.raise_for_status()
    return response.text
except requests.RequestException as e:
    raise Exception(f"Error fetching URL {url}: {e}")
```

### Database Patterns

Use singleton `db` from `database.py`. Always close sessions in `finally`, rollback on error, commit on success.

```python
def get_matches(self, player_id=None):
    session = self.get_session()
    try:
        query = session.query(Match)
        if player_id:
            query = query.filter(
                (Match.player1_id == player_id) | 
                (Match.player2_id == player_id)
            )
        return query.all()
    finally:
        session.close()
```

### Formatting

Форматирование и линтинг управляются через ruff. Конфигурация и правила
определены в `[tool.ruff]` секции `pyproject.toml`.

**Команды:**
```bash
uv run ruff check .           # Проверка
uv run ruff format .          # Форматирование
uv run ruff check --fix .     # Автоисправление
```

Pre-commit hooks автоматически запускают линтинг и форматирование
(`.pre-commit-config.yaml`).

### Миграции базы данных
- для миграций используется alembic
- настройки alembic находятся в pyproject.toml

### SQLAlchemy Models

Define in `models.py`, use declarative base, define `__repr__` for debugging.

```python
class Match(Base):
    __tablename__ = 'matches'
    id = Column(Integer, primary_key=True)
    tournament_id = Column(String(10), nullable=False)
```

---

## Commit Message Convention

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
type(scope): description

[optional body]
```

**Types:**
- `feat` — new feature
- `fix` — bug fix
- `docs` — documentation
- `style` — formatting
- `refactor` — code refactoring
- `test` — tests
- `chore` — dependencies, CI/CD

---

## Pre-commit Checklist

Before committing:
- [ ] Run `uv run ruff check .` — lint must pass
- [ ] Run `uv run ruff format .` — format if needed
- [ ] Run `uv run pytest` — all tests must pass
- [ ] Перед тем, как выполнить ```git commit```, выведи commit message и запроси подтверждение пользователя.

---

## Project Structure

```
/Users/dp/ttw-py/
├── config.py          # Configuration class with env vars
├── database.py        # Database singleton and operations
├── models.py          # SQLAlchemy ORM models
├── parser.py          # Main application (HTML parsing)
├── uv.lock            # Locked dependencies
├── .env               # Local configuration (not committed)
├── .example.env       # Environment template
├── examples/           # Sample/test data files
└── README.md          # Project documentation
```

---

## Configuration

Edit `.env`:

```bash
DATABASE_URL=postgresql://user:password@localhost/dbname
PLAYER_ID=your_player_id
```

Validate at startup with `Config.validate()`.

---

## Adding New Features

1. Import modules appropriately
2. Follow naming and type hint conventions
3. Add docstrings to new public methods
4. Handle errors appropriately
5. Test new functionality or add pytest tests
