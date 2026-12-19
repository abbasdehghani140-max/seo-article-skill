---
name: seo-article
description: Write, rewrite, or outline research-backed SEO articles that match search intent and avoid generic AI slop. Use for blog posts, how-tos, comparisons, reviews, listicles, and content refreshes. Not for keyword research only, technical SEO audits, or ad copy.
---

# SEO Article Writer

Write the article a knowledgeable practitioner would send to a colleague: direct, specific, and honest about what is known. Win the click by matching search intent, then keep the reader by saying something useful.

If the user asks only for an outline, metadata, or a rewrite, deliver that scope without expanding it into a full article.

## Inputs and truth rules

Work from what the user provides. Useful inputs: primary keyword or topic, reader, market and language, format, word count, product or brand angle, source material, internal links, and voice samples.

Infer sensible defaults for missing non-critical details and list them under "Assumptions and gaps." Ask up to three questions only when a missing answer would change the article's substance, such as which market or product the piece is about.

Never invent first-hand experience, test results, statistics, quotes, customers, product features, credentials, URLs, or dates. If the piece needs proof you do not have, write `[VERIFY: what is needed]`, use `[INTERNAL LINK: destination]`, or ask. A visible placeholder is better than a confident fabrication.

## Workflow

### 1. Diagnose the query

- Classify the dominant intent (informational, commercial investigation, transactional, navigational) and the sub-intent (learn, compare, troubleshoot, buy, calculate, template, and so on).
- If web browsing is available, inspect the top 5–10 organic results for the query and market. Note the dominant page format, recurring subtopics, freshness, and unanswered follow-up questions. Open sources before citing them; do not cite from snippets alone.
- Write one sentence: "This article will be the best answer because ___." Fill the blank with a real gap, not a synonym for "more comprehensive."
- If browsing is unavailable, state that under "Assumptions and gaps" and rely on the user's materials and stable knowledge. Never claim to have checked live SERPs or current rankings.

Read [references/seo-formats.md](references/seo-formats.md) when choosing the article format, writing metadata, or recommending schema.

### 2. Plan before drafting

Decide:

- **Reader:** one specific person with a job to do.
- **Promise:** what they can decide or do after reading.
- **Information gain:** original testing, a worked example, a template, cost math, failure modes, decision criteria, or niche context the top results lack.
- **Boundary:** what this article will not cover.
- **Outline:** H1 plus H2/H3 headings that each answer a real question or complete a real task. Avoid generic headings such as "Why It Matters" or "Key Benefits."
- **Evidence:** the sources, numbers, examples, or placeholders each major section needs.

Do not add an FAQ, table of contents, key-takeaways box, or conclusion by default. Include one only when it serves the reader.

### 3. Draft

- Answer the main question or state the core tension in the first 1–3 sentences. No warm-up, definitions, or history unless the reader needs them to act.
- Keep most paragraphs to 1–4 sentences and one idea. Prefer active voice, concrete nouns, and strong verbs.
- Give every major section at least one specific detail: a number, example, step, script, screenshot, code sample, comparison, or decision rule. If a section could be written about almost any topic in the niche, rewrite it.
- Use tables for comparisons, numbered lists for sequences, and bullets for genuine lists. Avoid turning entire sections into bullet points.
- Explain trade-offs, failure modes, and when the advice does not apply.
- Mention the user's product or service only where it genuinely fits. Include relevant limitations; do not turn the article into an ad.
- End with a concrete next step, decision rule, or unresolved trade-off, not a recap.

### 4. Edit for slop and accuracy

Read [references/slop-field-guide.md](references/slop-field-guide.md) before the final edit.

- Cut any sentence that only announces, transitions, restates, or adds emphasis without information.
- Delete generic openers, rhetorical-question openers, "Imagine..." setups, forced groups of three, binary "not just X, but Y" claims, and fake balance such as "While X has benefits, it also has drawbacks."
- Avoid default AI vocabulary: delve, unlock, elevate, leverage, seamless, robust, game-changer, cutting-edge, revolutionize, empower, harness, navigate the landscape, comprehensive guide, crucial, paramount, "it's important to note," "when it comes to," "in today's fast-paced world," "let's dive in," and "in conclusion." Keep a flagged word only when it is the clearest technical term or matches the user's voice, and use it at most once.
- Use em dashes sparingly (at most one or two in a typical article) and avoid exclamation marks in body copy.
- Vary paragraph shapes and sentence openings. If three sections start the same way, rewrite one.
- Check every number, name, date, quote, link, and product claim against the source or mark it `[VERIFY: ...]`.
- If a draft is saved to a file (or can be saved to a temporary file) and Python is available, run the bundled linter and review its flags. Resolve the script path from this skill's folder when your working directory is elsewhere:

```bash
python <skill-dir>/scripts/lint_article.py <draft.md> --keyword "<primary keyword>"
```

The linter reads metadata from YAML frontmatter or a "Title tag:" / "Meta description:" / "URL slug:" block before the H1. If the file contains only the article body, add `--title "<title tag>" --meta "<meta description>" --slug "<url-slug>"` (or just the flags that apply).

The linter checks metadata lengths, keyword placement, heading structure, sentence and paragraph length, and suspected AI-tell phrases. Treat flags as review prompts, not automatic edits. If Python or file saving is unavailable, do the same checks manually.

### 5. Deliver

Default format for a full article in chat or a document:

```markdown
## Content brief
- Primary keyword:
- Search intent:
- Reader:
- Angle / information gain:

## SEO metadata
- Title tag:
- Meta description:
- URL slug:
- Secondary terms and entities:

# [H1]

[Finished article]

## Sources
- [Source name](URL) — what it supports

## Assumptions and gaps
- Assumptions made
- Claims marked `[VERIFY]`
- Missing inputs, internal links, or expert details the user should supply
```

- Keep process narration, rule reminders, and tool output out of the article.
- If the user asks for a file, save the article (with its Sources section when research-backed) to that file and put the brief, metadata, and gaps in the reply. Add YAML frontmatter only if the user or target format asks for it.
- If the user asks for a rewrite or refresh, preserve the URL, facts, and useful passages that are still accurate; state what changed and why.

## Final gate

Do not return the draft until all of these are true:

- The first few sentences answer the query or frame the article's specific angle.
- Every H2 makes a specific promise and delivers it.
- Each major section has at least one concrete detail or actionable rule.
- No invented facts, fake experience, fake balance, or stock filler remains.
- Metadata is within its length targets and the primary keyword appears naturally in the title, H1, first 100 words, and at least one H2.
- The article would still be useful if every mention of the brand and exact keyword were removed.
- Unresolved claims and missing links are listed under "Assumptions and gaps."
