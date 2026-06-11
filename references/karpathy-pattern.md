# Karpathy LLM Wiki pattern

Source read: https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f

## Essential idea

A personal knowledge base should not behave like one-shot RAG where every answer re-discovers chunks from raw documents. Instead, the LLM incrementally builds a persistent markdown wiki: it reads each new source once, extracts durable information, integrates it into existing pages, updates cross-links, and flags contradictions. The wiki becomes a compounding artifact that keeps synthesis current.

## Three layers

1. Raw sources: curated immutable inputs such as articles, papers, transcripts, and images. The LLM reads but does not modify them.
2. Wiki: LLM-owned markdown synthesis: summaries, entity/concept pages, comparisons, overviews, and analysis.
3. Schema: operating instructions such as `AGENTS.md` or `CLAUDE.md` that define structure, conventions, and workflows.

## Core operations

- Ingest: read one source or conversation, create/update summary pages, update relevant entity/concept/workflow pages, update index, append log.
- Query: answer by reading index first, then relevant wiki pages; file reusable answers back into the wiki.
- Lint: periodically check contradictions, stale claims, orphan pages, missing cross-links, important concepts without pages, and source/data gaps.

## Special files

- `index.md`: content-oriented catalog of pages, organized by category with one-line summaries. Read this first for queries and update it on every ingest.
- `log.md`: chronological append-only record of ingests, queries, lint passes, and material edits. Use parseable headings such as `## [2026-04-02 10:30] ingest | Title`.

## Local adaptation for daily AI conversations

Treat each notable AI exchange as a raw source. Preserve enough context to reconstruct the decision or knowledge, but compile reusable content into categorized wiki pages. Prefer durable pages for repeated concepts, tools, workflows, and decisions; use session pages when the value is mainly chronological context.
