# llm-wiki

A portable skill that maintains a persistent, compounding LLM-maintained markdown wiki for daily AI conversations and curated sources. Inspired by [Karpathy's LLM Wiki pattern](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f).

Instead of treating every chat as throwaway, treat each notable AI exchange as a raw source and let the LLM compile durable knowledge into a maintained wiki: topics, workflows, tools, decisions, sessions, sources, and open questions.

## Layout

```
SKILL.md                # the skill entrypoint (read first)
references/
  karpathy-pattern.md   # rationale and operating concepts
scripts/
  bootstrap_llm_wiki.py # create wiki structure (idempotent)
  lint_llm_wiki.py      # structural + frontmatter + link health check
agents/
  openai.yaml           # UI metadata for agent surfaces
```

## Wiki root resolution

Both scripts share the same root resolution order:

1. `--root <path>` CLI flag
2. `LLM_WIKI_ROOT` environment variable
3. `$HOME/.llm-wiki` (default)

## Quick start

```bash
# 1. clone this skill repo somewhere
git clone https://github.com/myersguo/llm-wiki.git
cd llm-wiki

# 2. bootstrap your wiki (default: ~/.llm-wiki)
python3 scripts/bootstrap_llm_wiki.py

# 3. or pick a custom location
export LLM_WIKI_ROOT=/path/to/your/wiki
python3 scripts/bootstrap_llm_wiki.py

# 4. health check
python3 scripts/lint_llm_wiki.py
python3 scripts/lint_llm_wiki.py --strict   # CI mode: warnings -> exit 1
```

## Using as a skill

Point your agent (Claude Code, Codex, Trae CLI, etc.) at `SKILL.md`. The skill then drives ingest/query/lint workflows on whatever directory `LLM_WIKI_ROOT` resolves to.

## Wiki structure

```
<LLM_WIKI_ROOT>/
  AGENTS.md              # operating schema (auto-created)
  raw/
    conversations/       # immutable AI chat captures
    sources/             # immutable external sources
    assets/              # immutable binaries (images, pdfs)
  wiki/
    index.md             # content catalog (read first for queries)
    log.md               # append-only chronological log
    topics/              # durable concepts and factual knowledge
    workflows/           # repeatable procedures and playbooks
    tools/               # tools, commands, products, APIs, libraries
    decisions/           # explicit choices, tradeoffs, and rationale
    sessions/            # notable AI conversation/session summaries
    sources/             # external source-document summaries
    questions/           # open questions and investigation backlog
```

## Lint coverage

`scripts/lint_llm_wiki.py` checks:

- required files: `AGENTS.md`, `wiki/index.md`, `wiki/log.md`
- broken markdown links (relative paths only)
- pages outside the recognized category directories
- pages missing from `wiki/index.md`
- orphan pages (not linked from any other page or the index)
- frontmatter: required fields (`title/category/status/created/updated`), category matches directory, valid `status` enum, date format
- `wiki/log.md` has at least one heading matching `## [YYYY-MM-DD HH:MM] <op> | <title>`

## License

MIT — see [LICENSE](./LICENSE).
