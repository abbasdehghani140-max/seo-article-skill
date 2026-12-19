# SEO Article Skill

A portable Agent Skill for **Claude Code** and **Codex** that writes, rewrites, and outlines research-backed SEO articles without generic AI slop.

Most AI-written SEO drafts fail in the same ways: a slow intro, invented facts, repeated keywords, fake balance, and no reason to exist beyond the target query. This skill forces a short research and planning pass, requires a real information gain, and applies a practical anti-slop edit before delivery.

## What's included

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Core workflow: search intent, planning, drafting, anti-slop editing, output format, and final quality gate |
| `references/seo-formats.md` | Format playbooks, metadata targets, SERP research, keyword use, alt text, schema, and refresh rules |
| `references/slop-field-guide.md` | Pattern catalog, phrase list, calibration examples, and editing tests |
| `scripts/lint_article.py` | Optional non-destructive draft reviewer for metadata, keyword placement, structure, prose stats, AI-tell phrases, and placeholders |
| `agents/openai.yaml` | Codex interface metadata and default prompt |

## Install

The folder must be named `seo-article` inside your skills directory. Replace `YOUR_GITHUB_USERNAME` with your GitHub username.

### Claude Code

Personal install on macOS or Linux:

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/seo-article-skill ~/.claude/skills/seo-article
```

Personal install on Windows PowerShell:

```powershell
git clone https://github.com/YOUR_GITHUB_USERNAME/seo-article-skill "$env:USERPROFILE\.claude\skills\seo-article"
```

Project-only install (run from the project root):

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/seo-article-skill .claude/skills/seo-article
```

### Codex

Personal install on macOS or Linux:

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/seo-article-skill ~/.codex/skills/seo-article
```

Personal install on Windows PowerShell:

```powershell
git clone https://github.com/YOUR_GITHUB_USERNAME/seo-article-skill "$env:USERPROFILE\.codex\skills\seo-article"
```

If `CODEX_HOME` is set, clone into `$CODEX_HOME/skills/seo-article` instead.

### Without git

Copy this repository folder into your skills directory and rename the folder to `seo-article`:

- Claude Code: `~/.claude/skills/seo-article/`
- Codex: `~/.codex/skills/seo-article/`

Restart or reload the agent if the skill does not appear immediately.

## Usage

**Codex**

```text
$seo-article Write a 1,500-word SEO article targeting "best time tracking app for freelancers" for solo designers in the US.
```

**Claude Code**

```text
/seo-article Write a 1,500-word SEO article targeting "best time tracking app for freelancers" for solo designers in the US.
```

You can also ask in plain language: "Use the seo-article skill to write..."

Useful details to include in a request: primary keyword, audience, market and language, preferred format, word count, product or brand angle, internal links, source material, and voice samples. Missing non-critical details are inferred and listed under "Assumptions and gaps."

## What it produces

By default, a full article response includes:

1. A short content brief (keyword, intent, reader, angle)
2. SEO metadata (title tag, meta description, URL slug, secondary terms)
3. The finished article
4. Sources
5. Assumptions and gaps, including any `[VERIFY]` claims and `[INTERNAL LINK]` placeholders

The skill never invents first-hand experience, statistics, quotes, sources, URLs, or product details. Missing proof becomes a visible placeholder instead of a fabricated claim.

## Draft linter

The linter is optional and uses only the Python standard library. It never edits files.

```bash
python scripts/lint_article.py draft.md --keyword "primary keyword"
```

If the draft file contains only the article body, pass metadata on the command line:

```bash
python scripts/lint_article.py draft.md \
  --keyword "primary keyword" \
  --title "Title tag" \
  --meta "Meta description" \
  --slug "url-slug"
```

It reviews:

- Title tag, meta description, and URL slug lengths
- Exact keyword placement in the title, H1, first 100 words, and at least one H2
- Exact-match keyword usage rate
- H1 count, heading hierarchy, and generic headings
- Average sentence length, long sentences, and long paragraphs
- Em dashes and exclamation marks
- Suspected AI-tell phrases and vague authority claims
- Remaining `[VERIFY]` and `[INTERNAL LINK]` placeholders

Flags are review prompts, not automatic bans. A flagged term can stay when it is the clearest technical choice or matches the user's voice. The linter always exits with code `0` when analysis succeeds, even when it reports flags.

## Requirements

- Claude Code or Codex with Agent Skills support
- Python 3.9+ only if you want to run the optional linter

## Customize

- Add your brand voice and formatting rules to `SKILL.md`.
- Add niche-specific phrase bans or examples to `references/slop-field-guide.md`.
- Adjust metadata targets and format guidance in `references/seo-formats.md`.
- Keep the folder name `seo-article` unless you also rename the `name` field in `SKILL.md`.

## License

No license has been chosen yet. Add a `LICENSE` file if you plan to share the skill or accept contributions.
