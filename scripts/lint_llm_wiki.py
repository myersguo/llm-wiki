#!/usr/bin/env python3
"""Lightweight structural lint for the llm_wiki markdown wiki.

Resolution order for the wiki root:
1. ``--root`` CLI argument
2. ``LLM_WIKI_ROOT`` environment variable
3. ``$HOME/.llm-wiki`` (default)
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

DEFAULT_ROOT = Path.home() / '.llm-wiki'
LINK_RE = re.compile(r'(?<!\!)\[[^\]]+\]\(([^)]+)\)')
CATEGORY_DIRS = {'topics', 'workflows', 'tools', 'decisions', 'sessions', 'sources', 'questions'}
FRONTMATTER_RE = re.compile(r'\A---\n(.*?)\n---\s*(?:\n|$)', re.DOTALL)
FRONTMATTER_FIELD_RE = re.compile(r'^([A-Za-z_][A-Za-z0-9_-]*):\s*(.*?)\s*$')
LOG_HEADING_RE = re.compile(
    r'^##\s+\[\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}\]\s+\S+\s+\|\s+\S',
    re.MULTILINE,
)
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
REQUIRED_FRONTMATTER = {'title', 'category', 'status', 'created', 'updated'}
VALID_STATUS = {'active', 'draft', 'archived'}


def resolve_root(cli_root: str | None) -> Path:
    if cli_root:
        return Path(cli_root).expanduser()
    env_root = os.environ.get('LLM_WIKI_ROOT')
    if env_root:
        return Path(env_root).expanduser()
    return DEFAULT_ROOT


def markdown_files(wiki: Path) -> list[Path]:
    if not wiki.exists():
        return []
    return sorted(p for p in wiki.rglob('*.md') if p.is_file())


def is_external(target: str) -> bool:
    return '://' in target or target.startswith('#') or target.startswith('mailto:')


def strip_anchor(target: str) -> str:
    return target.split('#', 1)[0]


def resolve_link(page: Path, raw_target: str) -> Path | None:
    target = strip_anchor(raw_target.strip())
    if not target or is_external(target):
        return None
    return (page.parent / target).resolve()


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        m = FRONTMATTER_FIELD_RE.match(line)
        if m:
            fields[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fields


def lint_frontmatter(rel: str, text: str, expected_category: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    fm = parse_frontmatter(text)
    if fm is None:
        errors.append(f'missing frontmatter: wiki/{rel}')
        return errors, warnings
    missing = REQUIRED_FRONTMATTER - fm.keys()
    if missing:
        errors.append(f'frontmatter missing fields {sorted(missing)}: wiki/{rel}')
    if 'category' in fm and fm['category'] != expected_category:
        errors.append(
            f"frontmatter category '{fm['category']}' does not match directory '{expected_category}': wiki/{rel}"
        )
    if 'status' in fm and fm['status'] not in VALID_STATUS:
        errors.append(
            f"frontmatter status '{fm['status']}' not in {sorted(VALID_STATUS)}: wiki/{rel}"
        )
    for date_field in ('created', 'updated'):
        if date_field in fm and not DATE_RE.match(fm[date_field]):
            warnings.append(f"frontmatter {date_field} not YYYY-MM-DD: wiki/{rel}")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--root', help='Wiki root directory; overrides LLM_WIKI_ROOT.')
    parser.add_argument('--strict', action='store_true', help='Treat warnings as errors.')
    args = parser.parse_args()

    root = resolve_root(args.root)
    wiki = root / 'wiki'
    required = [root / 'AGENTS.md', wiki / 'index.md', wiki / 'log.md']

    errors: list[str] = []
    warnings: list[str] = []

    for path in required:
        if not path.exists():
            errors.append(f'missing required file: {path}')

    files = markdown_files(wiki)
    index_path = wiki / 'index.md'
    log_path = wiki / 'log.md'

    indexed_pages: set[Path] = set()
    if index_path.exists():
        index_text = index_path.read_text(encoding='utf-8')
        for raw_target in LINK_RE.findall(index_text):
            resolved = resolve_link(index_path, raw_target)
            if resolved and resolved.exists():
                indexed_pages.add(resolved)

    if log_path.exists():
        log_text = log_path.read_text(encoding='utf-8')
        if not LOG_HEADING_RE.search(log_text):
            warnings.append(
                "wiki/log.md has no entry matching '## [YYYY-MM-DD HH:MM] <op> | <title>'"
            )

    wiki_resolved = wiki.resolve() if wiki.exists() else wiki
    linked: set[Path] = set()
    for page in files:
        rel = page.relative_to(wiki).as_posix()
        text = page.read_text(encoding='utf-8')

        for raw_target in LINK_RE.findall(text):
            resolved = resolve_link(page, raw_target)
            if resolved is None:
                continue
            if not resolved.exists():
                errors.append(f'broken link in wiki/{rel}: {raw_target}')
                continue
            try:
                resolved.relative_to(wiki_resolved)
            except ValueError:
                continue
            linked.add(resolved)

        if page.name in {'index.md', 'log.md'}:
            continue

        first = rel.split('/', 1)[0]
        if first not in CATEGORY_DIRS:
            warnings.append(f'uncategorized wiki page: wiki/{rel}')
            continue

        fm_errors, fm_warnings = lint_frontmatter(rel, text, first)
        errors.extend(fm_errors)
        warnings.extend(fm_warnings)

        if page.resolve() not in indexed_pages:
            warnings.append(f'page not listed in wiki/index.md: wiki/{rel}')

    for page in files:
        if page.name in {'index.md', 'log.md'}:
            continue
        page_resolved = page.resolve()
        if page_resolved not in linked and page_resolved not in indexed_pages:
            warnings.append(f'possible orphan page: wiki/{page.relative_to(wiki).as_posix()}')

    if errors:
        print('ERRORS:')
        for e in errors:
            print(f'- {e}')
    if warnings:
        print('WARNINGS:')
        for w in warnings:
            print(f'- {w}')
    if not errors and not warnings:
        print('OK: llm_wiki structure and links look healthy.')

    if errors:
        return 1
    if warnings and args.strict:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
