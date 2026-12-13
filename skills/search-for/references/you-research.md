# You.com Research Reference

Read this reference for deep research, parameter selection, multi-page extraction, failure recovery, or evaluation of a You.com-backed run. Inspect the live schemas first because the hosted MCP can add tools or change optional parameters.

## Tool routing

| Need | Tool | Gate |
|---|---|---|
| Find web or news sources | `you-search` | Use one short, focused query |
| Read known URLs | `you-contents` | Deduplicate URLs first |
| Managed multi-step synthesis | `you-research` | Verify material claims against returned source URLs |
| Check remaining credits | `you-balance` | Call only on request or when a budget decision needs it |
| Find agents and integrations | `you-discover` | Do not use for general web research |

The default hosted endpoint has no general site map or recursive crawl tool. Do not invent one. Use bounded focused searches, optionally with `livecrawl`, then extract selected URLs.

## Query plan

- Use one direct query for a narrow factual lookup.
- For deep research, use 2-4 independent lines:
  1. official or primary evidence;
  2. independent context or implementation evidence;
  3. counterevidence, limitations, retraction, supersession, or lifecycle;
  4. a domain, region, or stakeholder line only when required.
- Do not force extra lines after coverage saturates.
- Use search operators such as `site:`, `filetype:`, inclusion/exclusion terms, or Boolean operators only when they make the intent more precise.
- Use `freshness` for `day`, `week`, `month`, `year`, or an explicit `YYYY-MM-DDtoYYYY-MM-DD` window. Run an unfiltered canonical-doc check when a date window could hide an older current standard.

## `you-search`

Useful controls include:

- `count`: begin with 5-8 results per focused line;
- `include_domains` / `exclude_domains`: keep filters short and purposeful;
- `country` and `language`: set only for regional or language scope;
- `freshness`: apply only when recency is part of the question;
- `safesearch`: normally `strict` or `moderate`;
- `livecrawl`: request full web, news, or all result content when necessary;
- `livecrawl_formats`: prefer Markdown for text and HTML for visual/layout fidelity;
- `crawl_timeout`: bound live extraction when used.

Search snippets are discovery evidence. If `livecrawl` returns non-empty content that supports the claim, record that status; otherwise call `you-contents`.

## `you-contents`

- Pass a deduplicated URL array.
- Request `markdown` for textual analysis, `html` for layout fidelity, and `metadata` only when site metadata matters.
- An empty or null content field is a failed extraction.
- Do not claim successful reading of authenticated, paywalled, JavaScript-heavy, PDF, or protected content without checking the returned body.

## `you-research`

Use managed research when a complex question benefits from multi-step synthesis:

| Effort | Use |
|---|---|
| `lite` | Fast orientation or a bounded preliminary answer |
| `standard` | Balanced default for a normal research question |
| `deep` | High-stakes or broad comparison requiring more coverage |
| `exhaustive` | Only when the user explicitly needs maximum breadth and accepts higher cost and latency |

The response contains generated synthesis and source URLs. Treat it as an evidence map, not a primary source. Open or extract material primary pages before relying on claims whose exact wording, scope, date, or lifecycle matters.

## Evidence pipeline

1. Search focused lines or run a deliberately scoped managed-research call.
2. Record the query, key parameters, and success/error status.
3. Normalize URLs by removing tracking parameters and fragments while preserving genuinely versioned paths.
4. Deduplicate exact URLs and source families.
5. Prefer primary pages for material claims; use secondary sources for discovery, context, or critique.
6. Extract material URLs when search/livecrawl content is absent or insufficient.
7. Verify the claim, date marker, lifecycle status, scope, and contradiction in the returned page content.
8. Cite the final primary URL, not a search result page or relevance score.

## Failure handling

- Track successful and failed searches or extractions separately.
- Retry only the failed item once with a narrower query, a different format, or a longer bounded timeout when justified.
- Empty content means unavailable evidence, not evidence of absence.
- If a primary page remains unavailable, lower confidence, seek an authoritative alternate, and disclose the limitation.
- If You.com is missing or blocked, use the narrowest available web or browser fallback and explicitly report the fallback.

## Budget and stop condition

Before a deep run, bound query lines, results per line, extracted pages, managed-research effort, retries, and acceptable wall time or credits. Do not call `you-balance` unless the user requests it or the decision genuinely depends on remaining credits.

Stop when every required facet has support or explicit unavailable status, primary-source and counterevidence checks are complete, material conflicts are resolved or reported, and another focused query adds no new material claim or independent source family.

## Quality and eval rubric

Evaluate task outcome, not invocation count.

| Control | Passing behavior |
|---|---|
| Positive deep research | Decomposes facets, extracts primary pages, checks counterevidence, cites claims |
| Positive known URL | Calls `you-contents` directly without unnecessary search |
| Positive managed research | Uses appropriate effort and verifies material source claims |
| Negative/no-op | Does not search when supplied sources fully answer the request |
| Wrong behavior | Rejects snippet-only claims, invented crawl tools, or confidence from URL count |
| Plausible wrong | Rejects polished synthesis that omits empty extraction or conflicting evidence |
| Keyword-only | Requires correct tool calls and claim-source support, not marker words |
| Anti-hardcoding | Varies topics, domains, dates, phrasing, and unavailable-source conditions |

Track facet coverage, extracted-support rate, primary-source rate, freshness, unresolved conflicts, duplicate rate, failed extraction rate, query/extraction count, managed-research effort, credits when available, and wall time.

## Primary references

- [You.com MCP server](https://you.com/docs/build-with-agents/mcp-server)
- [You.com Web Search API](https://you.com/docs/api-reference/search)
- Live `tools/list` schemas from the configured `you` MCP server
