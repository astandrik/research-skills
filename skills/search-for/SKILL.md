---
name: search-for
description: Use when the user asks to search_for, search-for, or perform source-backed internet research, especially for current facts, multi-source comparison, or parallel research lines.
---

# Search For

## Overview

Use You.com MCP for source-backed research. Prefer `you-search` plus `you-contents`; use `you-research` when managed multi-step research improves coverage. The main agent owns synthesis and evidence quality.

## Workflow

1. Define the topic, time/geography, source constraints, required facets, and output.
2. Inspect callable schemas. If tools are missing, use `tool_search` and disclose the fallback or unavailable line.
3. Use `you-contents` for known URLs and `you-search` for narrow facts. For non-trivial research, create 2-4 lines covering primary evidence, independent context, and counterevidence.
4. Delegate only independent lines when parallelism adds value. Forbid nested delegation and edits; require URLs, dates, extraction status, contradictions, and uncertainty.
5. Use focused queries and bounded counts. Deduplicate URLs and source families. Treat snippets as discovery unless `livecrawl` returned usable content; otherwise call `you-contents`.
6. Use `you-research` when managed synthesis adds value. Verify material claims against its sources.
7. Check freshness, lifecycle, scope, contradictions, and independence. Retry failed items only. Stop at coverage saturation and distinguish fact, inference, conflict, and unavailable evidence.

For tool routing, parameter selection, extraction failure handling, budgets, and evaluation, read [references/you-research.md](references/you-research.md).

## Subagent Prompt

```text
Research: <question>. Current date: <YYYY-MM-DD>. Use You.com as the primary web path. Search only this line: <distinct angle>. Prefer primary sources. Extract every material URL before relying on it. Return concise findings with URL, published/updated or observed date, extraction status, contradictions, and confidence. Report failed searches or extractions. Do not edit files or spawn subagents.
```

## You.com Quality Contract

- Use `you-search` for web/news discovery. Set freshness, locale, or short domain filters only when needed; start with 5-8 results per line.
- Use `livecrawl` when returned page content is needed with search results. Treat an empty `contents` field as a failed extraction.
- Use `you-contents` for known URLs. Prefer Markdown for text analysis, HTML for layout fidelity, and metadata only when structured page metadata is needed.
- Choose the lowest `you-research` effort that covers the question; verify sources instead of treating generated synthesis as primary evidence.
- Do not invent search depth, site-map, recursive-crawl, chunk, or usage parameters absent from the callable schema.
- Call `you-balance` only when the user asks about credits or a budget decision materially depends on it. Use `you-discover` only to find agent integrations, not for general web research.
- Assign confidence from extracted support, authority, freshness, independence, and unresolved conflicts—not relevance scores or URL counts.

## Final Answer

- Lead with the answer, link material claims, and separate confirmed facts from inference.
- Give exact dates for time-sensitive facts.
- State important limits: unavailable tools, failed extraction, stale sources, conflicts, or budget stops.

## Common Mistakes

- Citing snippets when full page context matters.
- Treating `you-research` output as independently verified.
- Giving agents the same broad query.
- Assuming unadvertised crawl or map tools exist.
