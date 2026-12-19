# SEO Formats, Metadata, and Schema

Read this when planning the article format, writing metadata, or recommending schema.

## Metadata targets

| Field | Target | Notes |
| --- | --- | --- |
| Title tag | 50–60 characters | Primary keyword near the front; specific promise; no clickbait or brand-stuffed suffix. |
| Meta description | 140–160 characters | What the reader gets and why this version is different. Do not repeat the title word-for-word. |
| URL slug | 3–6 words | Lowercase, hyphenated, no dates or stop words unless needed for clarity. |
| H1 | One only | Can differ slightly from the title tag; must match the article's actual promise. |

These ranges are practical targets, not ranking factors. If a brand name pushes the title slightly over 60 characters, keep the useful promise and shorten the brand suffix first.

## Query-to-format fit

Choose the format from the dominant search intent, not from preference.

| Query signals | Usually fits | Must include |
| --- | --- | --- |
| "how to", "fix", "set up", "steps" | How-to or tutorial | Prerequisites, ordered steps, expected result, troubleshooting, when the method is a poor fit |
| "best", "vs", "alternatives", "compare" | Comparison or roundup | Clear criteria, comparison table, who each option fits, a real drawback for each, how the options were evaluated |
| "what is", "why", "meaning", "does" | Explainer | Direct answer, mechanism or example, edge cases, practical consequence |
| "review", "tested", brand + model | Review | What was tested and how (only if known), specs that affect use, trade-offs, alternatives, verified pricing or warranty details |
| "checklist", "template", "examples" | Resource or listicle | Usable artifact or concrete examples, context for when each item applies, common mistakes |
| Existing article losing relevance or accuracy | Refresh | Updated facts, removed fluff, new subtopics from changed intent, preserved URL and working links |

For a listicle, never give every item the same paragraph shape ("stands out for its X, making it ideal for Y"). Each entry needs a specific use case, a limitation, and the fact that matters most for the decision.

For a comparison, do not invent hands-on testing. If the article is based on specs and documentation, say that; it is more credible than implying first-hand use.

## Search-results research

When browsing is available:

1. Read the query the way a searcher would. Note whether results are guides, product pages, forums, videos, or tools.
2. Inspect the top 5–10 organic results. Record recurring questions, subtopics, content depth, and publishing dates.
3. Find gaps: outdated facts, missing examples, vague comparisons, no cost math, no failure modes, no template, absent niche context.
4. Open and read sources you plan to cite. Prefer primary sources: documentation, original research, government or standards bodies, manufacturer specs, and named experts with relevant experience.
5. Note dates on statistics and changing facts. Use the newest reliable source and say what period the data covers.

Do not copy a competitor's outline or phrasing. Use the research to understand what the reader expects, then organize around the reader's task.

## Keyword and entity use

- Place the primary keyword in the title tag, H1, first 100 words, and at least one H2, plus naturally elsewhere.
- Add related terms and entities a subject-matter reader would expect. Cover the topic; do not repeat the keyword until it reads like a template.
- Use descriptive anchor text for internal links ("pricing comparison," "setup checklist") rather than "click here" or exact-match spam.
- Never invent URLs. Write `[INTERNAL LINK: destination/topic]` when the destination is unknown.
- Do not set a keyword-density target. Use the keyword where it is the clearest phrase, then trust pronouns and synonyms.

## Images and alt text

Suggest an image, screenshot, table, or diagram only when it helps the reader understand or act. Alt text should describe the image's content or function in plain language; include the keyword only if it naturally describes the image.

## Schema recommendations

Recommend structured data only for content actually visible on the page and eligible under current search-engine guidelines. Never invent ratings, reviews, prices, FAQs, or author credentials to satisfy a schema type.

| Page type | Likely type | Requirement |
| --- | --- | --- |
| Blog post, guide, news article | `Article` or `BlogPosting` | Real headline, author, publisher, dates |
| Step-by-step tutorial | `HowTo` | Real ordered steps visible on the page; only if the format qualifies |
| Product page or review | `Product` / `Review` | Genuine product details; reviews must reflect real evaluation |
| Q&A section | `FAQPage` | Visible questions and answers; do not add an FAQ just to get schema |
| Site navigation | `BreadcrumbList` | Reflects real hierarchy |

State the recommendation briefly in the metadata or notes. Do not dump JSON-LD unless the user asks for it.

## Rewrite and refresh notes

When updating an existing article:

- Keep the URL unless the user asks to redirect it.
- Preserve facts, quotes, and examples that are still accurate and useful.
- Replace outdated dates, prices, screenshots, and product names only after verification.
- Compare the outline against current intent; add missing subtopics and remove sections that no longer serve the reader.
- Report the substantive changes: what was updated, removed, and added, and what still needs verification.
