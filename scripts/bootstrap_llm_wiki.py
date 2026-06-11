#!/usr/bin/env python3
"""Create the llm_wiki structure without overwriting existing content.

Resolution order for the wiki root:
1. ``--root`` CLI argument
2. ``LLM_WIKI_ROOT`` environment variable
3. ``$HOME/.llm-wiki`` (default)
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

DEFAULT_ROOT = Path.home() / '.llm-wiki'
DIRS = [
    'raw/conversations', 'raw/sources', 'raw/assets',
    'wiki/topics', 'wiki/workflows', 'wiki/tools', 'wiki/decisions',
    'wiki/sessions', 'wiki/sources', 'wiki/questions',
]

AGENTS = """# AGENTS.md — llm_wiki schema

This directory follows the LLM Wiki pattern: raw sources are immutable, wiki pages are maintained synthesis, and this file is the operating schema.

## Layers

- `raw/`: source of truth. Do not rewrite existing files except to fix a capture error from the current turn.
- `wiki/`: LLM-maintained markdown synthesis.
- `wiki/index.md`: content catalog; update on every material wiki edit.
- `wiki/log.md`: append-only chronological operations log.

## Categories

- `topics`: durable concepts and factual knowledge
- `workflows`: repeatable procedures and playbooks
- `tools`: tools, commands, products, APIs, libraries
- `decisions`: explicit choices, tradeoffs, and rationale
- `sessions`: notable AI conversation/session summaries
- `sources`: external source-document summaries
- `questions`: open questions and investigation backlog

## Required workflow

1. Capture or identify raw evidence first.
2. Update existing wiki pages before creating new ones.
3. Link every durable claim to raw evidence or a source summary when possible.
4. Update `wiki/index.md` and append one `wiki/log.md` entry.
5. Run the lint script after material edits.
"""

INDEX = """# LLM Wiki Index

Content-oriented catalog. Read this first before answering questions from the wiki.

## Topics

## Workflows

## Tools

## Decisions

## Sessions

## Sources

## Questions
"""

LOG = """# LLM Wiki Log

Append-only chronological record. Use headings like `## [YYYY-MM-DD HH:MM] ingest | Title`.
"""


def resolve_root(cli_root: str | None) -> Path:
    if cli_root:
        return Path(cli_root).expanduser()
    env_root = os.environ.get('LLM_WIKI_ROOT')
    if env_root:
        return Path(env_root).expanduser()
    return DEFAULT_ROOT


def write_if_missing(path: Path, content: str) -> bool:
    if path.exists():
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + '\n', encoding='utf-8')
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--root', help='Wiki root directory; overrides LLM_WIKI_ROOT.')
    args = parser.parse_args()

    root = resolve_root(args.root)
    created: list[str] = []
    for rel in DIRS:
        p = root / rel
        if not p.exists():
            p.mkdir(parents=True, exist_ok=True)
            created.append(str(p))
    for rel, content in [('AGENTS.md', AGENTS), ('wiki/index.md', INDEX), ('wiki/log.md', LOG)]:
        if write_if_missing(root / rel, content):
            created.append(str(root / rel))
    print(f'Bootstrapped {root}')
    if created:
        print('Created:')
        for item in created:
            print(f'- {item}')
    else:
        print('No changes; structure already existed.')


if __name__ == '__main__':
    main()
