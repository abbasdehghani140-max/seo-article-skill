#!/usr/bin/env python3
"""Non-destructive review helper for SEO articles.

Usage:
    python lint_article.py draft.md --keyword "primary keyword" \
        --title "Title tag" --meta "Meta description" --slug "url-slug"

Metadata is read from YAML frontmatter or a "Title tag:" / "Meta description:" /
"URL slug:" block before the H1. Use --title, --meta, and --slug when the draft
file contains only the article body.

The script flags likely issues for human or agent review. It never edits files
and always exits 0 when analysis succeeds, even when flags are present.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# (label, compiled pattern). These are review prompts, not automatic bans.
AI_TELL_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("delve", re.compile(r"\bdelv(?:e|es|ed|ing)\b", re.I)),
    ("dive in / deep dive", re.compile(r"\b(?:deep dive|dive into|let'?s dive|diving into)\b", re.I)),
    ("unlock", re.compile(r"\bunlock(?:s|ed|ing)?\b", re.I)),
    ("unleash", re.compile(r"\bunleash(?:es|ed|ing)?\b", re.I)),
    ("elevate", re.compile(r"\belevat(?:e|es|ed|ing)\b", re.I)),
    ("leverage", re.compile(r"\bleverag(?:e|es|ed|ing)\b", re.I)),
    ("seamless", re.compile(r"\bseamless(?:ly)?\b", re.I)),
    ("robust", re.compile(r"\brobust(?:ly)?\b", re.I)),
    ("game-changer", re.compile(r"\bgame[- ]chang(?:er|ers|ing)\b", re.I)),
    ("cutting-edge", re.compile(r"\bcutting[- ]edge\b", re.I)),
    ("revolutionize", re.compile(r"\brevolutioni[sz](?:e|es|ed|ing)\b", re.I)),
    ("transform your/the way", re.compile(r"\btransform(?:s|ed|ing)?\s+(?:your|the way)\b", re.I)),
    ("empower", re.compile(r"\bempower(?:s|ed|ing|ment)?\b", re.I)),
    ("harness", re.compile(r"\bharness(?:es|ed|ing)?\b", re.I)),
    ("supercharge / skyrocket", re.compile(r"\b(?:supercharg(?:e|ed|ing)|skyrocket(?:s|ed|ing)?)\b", re.I)),
    ("navigate the landscape/challenges", re.compile(r"\bnavigat(?:e|es|ed|ing)\b[^.!?\n]{0,40}\b(?:landscape|world|complexities|challenges)\b", re.I)),
    ("in today's ... world/landscape", re.compile(r"\bin today'?s\b[^.!?\n]{0,50}\b(?:world|landscape|era|market|environment|age|economy)\b", re.I)),
    ("in an era of", re.compile(r"\bin an era of\b", re.I)),
    ("ever-evolving / fast-paced", re.compile(r"\b(?:ever[- ]evolving|fast[- ]paced)\b", re.I)),
    ("now more than ever", re.compile(r"\b(?:now\s+)?more than ever\b", re.I)),
    ("it's important/worth noting", re.compile(r"\bit(?:'s| is)\s+(?:important|worth)\s+noting\b|\bit(?:'s| is)\s+important to note\b", re.I)),
    ("when it comes to", re.compile(r"\bwhen it comes to\b", re.I)),
    ("at the end of the day", re.compile(r"\bat the end of the day\b", re.I)),
    ("needless to say / goes without saying", re.compile(r"\b(?:needless to say|it goes without saying|without further ado)\b", re.I)),
    ("let's explore / take a look", re.compile(r"\blet'?s\s+(?:explore|take a look|look at|get started)\b", re.I)),
    ("in this article / this guide will", re.compile(r"\b(?:in this (?:article|post|guide)|this (?:article|post|guide) will)\b", re.I)),
    ("in conclusion / final thoughts", re.compile(r"\b(?:in conclusion|to sum up|final thoughts|final words|wrapping up)\b", re.I)),
    ("the bottom line", re.compile(r"\bthe bottom line\b", re.I)),
    ("more than just", re.compile(r"\bmore than just\b", re.I)),
    ("not just/only X, but/it's Y", re.compile(r"\bnot (?:just|only|about) [^.!?\n]{1,60}?(?:[,;]\s*(?:it(?:'s| is)|but\b)|\s+but\b)", re.I)),
    ("whether you're X or Y", re.compile(r"\bwhether you(?:'re| are)\b[^.!?\n]{0,80}\bor\b", re.I)),
    ("look no further / rest assured", re.compile(r"\b(?:look no further|rest assured)\b", re.I)),
    ("comprehensive/ultimate guide", re.compile(r"\b(?:comprehensive|ultimate|definitive)\s+guide\b|\beverything you need to know\b", re.I)),
    ("key takeaways / key benefits", re.compile(r"\bkey (?:takeaways|benefits)\b", re.I)),
    ("take it to the next level", re.compile(r"\b(?:take it to the next level|next[- ]level)\b", re.I)),
    ("set yourself up for success", re.compile(r"\b(?:set (?:yourself|you|your team) up for success|well on your way)\b", re.I)),
    ("peace of mind", re.compile(r"\bpeace of mind\b", re.I)),
    ("stands as / testament to", re.compile(r"\b(?:stands as|serves as a testament|testament to)\b", re.I)),
    ("tapestry / realm / landscape", re.compile(r"\b(?:tapestry|realm|landscape)\b", re.I)),
    ("beacon / pivotal / paramount", re.compile(r"\b(?:beacon|pivotal|paramount)\b", re.I)),
    ("crucial / vital / essential", re.compile(r"\b(?:crucial(?:ly)?|vital(?:ly)?|essential(?:ly)?)\b", re.I)),
    ("myriad / plethora", re.compile(r"\b(?:myriad|plethora)\b", re.I)),
    ("first and foremost / last but not least", re.compile(r"\b(?:first and foremost|last but not least)\b", re.I)),
    ("in the world of", re.compile(r"\bin the world of\b", re.I)),
    ("a wide/vast range of / a variety of", re.compile(r"\ba (?:wide|vast) range of\b|\ba variety of\b|\ba number of\b", re.I)),
    ("vague authority", re.compile(r"\b(?:experts|studies|research|scientists)\s+(?:say|suggest|show|believe|agree|indicate|prove|confirm)\b", re.I)),
    ("imagine / picture this", re.compile(r"\b(?:imagine|picture this)\b", re.I)),
    ("by following these steps/tips", re.compile(r"\b(?:by (?:following|implementing|using) these (?:steps|tips)|with these (?:steps|tips)|following these tips)\b", re.I)),
    ("here's the thing / kicker", re.compile(r"\bhere(?:'s| is) (?:the thing|the kicker|the catch)\b", re.I)),
    ("streamline", re.compile(r"\bstreamlin(?:e|es|ed|ing)\b", re.I)),
    ("powerful solution/tool/platform", re.compile(r"\bpowerful\s+(?:solution|tool|platform|software|framework)s?\b", re.I)),
]

GENERIC_HEADING_PATTERNS: List[re.Pattern[str]] = [
    re.compile(
        r"^(?:introduction|overview|conclusion|final thoughts|final words|wrapping up|summary|"
        r"the bottom line|key takeaways|key benefits|faq|faqs|frequently asked questions)$",
        re.I,
    ),
    re.compile(r"^why .{1,45} matters\??$", re.I),
    re.compile(r"^benefits of .+$", re.I),
]

WORD_RE = re.compile(r"[A-Za-z0-9\u00C0-\u024F]+(?:['\u2019\-][A-Za-z0-9\u00C0-\u024F]+)*")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
STOP_SECTION_RE = re.compile(r"^##\s+(?:sources|references|assumptions(?:\s+and\s+gaps)?)\s*$", re.I)
LIST_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
META_LABEL_RE = re.compile(
    r"^(title tag|seo title|title|meta description|meta|description|url slug|slug)"
    r"\s*(?:\([^)]*\))?\s*:\s*(.+)$",
    re.I,
)
YAML_KEY_RE = re.compile(r"^([A-Za-z_][\w-]*)\s*:\s*(.*)$")


def strip_meta_value(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^[`*_\"']+", "", value)
    value = re.sub(r"[`*_\"']+$", "", value)
    return value.strip()


def clean_markdown(text: str) -> str:
    text = re.sub(r"!\[([^\]]*)\]\([^)]*\)", r"\1", text)       # images -> alt text
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)        # links -> anchor text
    text = re.sub(r"`([^`]*)`", r"\1", text)                     # inline code
    text = re.sub(r"<[^>]+>", " ", text)                         # html tags
    text = re.sub(r"[*_~]{1,3}", "", text)                       # emphasis markers
    text = text.replace("&nbsp;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", text).strip()


def extract_words(text: str) -> List[str]:
    return WORD_RE.findall(text)


def normalize_phrase(text: str) -> str:
    text = text.lower()
    text = text.replace("\u2019", "'")
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    text = re.sub(r"_", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def snippet(text: str, start: int, end: int, width: int = 90) -> str:
    left = max(0, start - 35)
    right = min(len(text), end + 45)
    out = text[left:right].strip()
    if left > 0:
        out = "..." + out
    if right < len(text):
        out = out + "..."
    return out[:width + 3]


def parse_frontmatter(lines: List[str]) -> Dict[str, str]:
    result: Dict[str, str] = {}
    if not lines or lines[0].strip() != "---":
        return result
    for line in lines[1:]:
        if line.strip() == "---":
            break
        match = YAML_KEY_RE.match(line)
        if not match:
            continue
        key = match.group(1).lower().replace("-", "_")
        value = strip_meta_value(match.group(2))
        if not value:
            continue
        if key in ("title", "title_tag", "seo_title") and "title" not in result:
            result["title"] = value
        elif key in ("description", "meta_description", "meta") and "meta" not in result:
            result["meta"] = value
        elif key in ("slug", "url_slug") and "slug" not in result:
            result["slug"] = value
    return result


def scan_headings(lines: List[str]) -> Tuple[List[Tuple[int, int, str]], List[bool]]:
    """Return headings (line_no, level, text) and a code-fence mask per line."""
    headings: List[Tuple[int, int, str]] = []
    in_code: List[bool] = []
    fence_marker: Optional[str] = None
    for idx, line in enumerate(lines, 1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(1)[0]
            if fence_marker is None:
                fence_marker = marker
                in_code.append(True)
                continue
            if marker == fence_marker:
                fence_marker = None
                in_code.append(True)
                continue
        if fence_marker is not None:
            in_code.append(True)
            continue
        in_code.append(False)
        match = HEADING_RE.match(line)
        if match:
            headings.append((idx, len(match.group(1)), match.group(2).strip()))
    return headings, in_code


def parse_metadata(lines: List[str], h1_index: Optional[int]) -> Dict[str, str]:
    meta = parse_frontmatter(lines)
    limit = h1_index if h1_index is not None else min(len(lines), 60)
    for idx in range(limit):
        scrubbed = lines[idx].strip()
        scrubbed = re.sub(r"^(?:[-*+]\s+)", "", scrubbed)
        scrubbed = scrubbed.replace("**", "").replace("__", "")
        match = META_LABEL_RE.match(scrubbed)
        if not match:
            continue
        label = match.group(1).lower()
        value = strip_meta_value(match.group(2))
        if label in ("title tag", "seo title", "title"):
            meta["title"] = value
        elif label in ("meta description", "meta", "description"):
            meta["meta"] = value
        elif label in ("url slug", "slug"):
            meta["slug"] = value
    return meta


def collect_blocks(lines: List[str], start: int, end: int, in_code: List[bool]) -> List[Dict[str, object]]:
    """Collect prose blocks between 0-based start and end line indices."""
    blocks: List[Dict[str, object]] = []
    current: Optional[Dict[str, object]] = None

    def flush() -> None:
        nonlocal current
        if current and str(current["text"]).strip():
            blocks.append(current)
        current = None

    for idx in range(start, end):
        if in_code[idx]:
            flush()
            continue
        raw = lines[idx]
        stripped = raw.strip()
        if not stripped or HEADING_RE.match(raw):
            flush()
            continue
        if stripped.startswith("<!--"):
            flush()
            continue
        if stripped.startswith("|") and TABLE_SEP_RE.match(stripped):
            continue
        if stripped.startswith("|"):
            flush()
            cleaned = clean_markdown(stripped)
            if cleaned:
                blocks.append({"line": idx + 1, "text": cleaned, "kind": "table"})
            continue
        if LIST_RE.match(raw) or stripped.startswith(">"):
            flush()
            cleaned = clean_markdown(LIST_RE.sub("", stripped, count=1).lstrip("> ").strip())
            if cleaned:
                blocks.append({"line": idx + 1, "text": cleaned, "kind": "list"})
            continue
        cleaned = clean_markdown(stripped)
        if not cleaned:
            flush()
            continue
        if current is None:
            current = {"line": idx + 1, "text": cleaned, "kind": "p"}
        else:
            current["text"] = f"{current['text']} {cleaned}"
    flush()
    return blocks


def split_sentences(text: str) -> List[str]:
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(\[])", text.strip())
    return [part.strip() for part in parts if part.strip()]


def find_ai_tells(
    lines: List[str], start: int, end: int, in_code: List[bool]
) -> List[Tuple[str, int, List[Tuple[int, str]]]]:
    results: List[Tuple[str, int, List[Tuple[int, str]]]] = []
    for label, pattern in AI_TELL_PATTERNS:
        total = 0
        examples: List[Tuple[int, str]] = []
        for idx in range(start, end):
            if in_code[idx]:
                continue
            line = lines[idx]
            matches = list(pattern.finditer(line))
            if not matches:
                continue
            total += len(matches)
            first = matches[0]
            examples.append((idx + 1, snippet(line, first.start(), first.end())))
        if total:
            results.append((label, total, examples))
    results.sort(key=lambda item: (-item[1], item[0]))
    return results


def lint_article(
    path: Path, keyword: Optional[str], metadata_overrides: Optional[Dict[str, str]] = None
) -> int:
    try:
        raw = path.read_text(encoding="utf-8-sig")
    except OSError as exc:
        print(f"Error reading {path}: {exc}", file=sys.stderr)
        return 2

    lines = raw.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    in_code = scan_headings(lines)[1]
    all_headings, _ = scan_headings(lines)
    h1s = [h for h in all_headings if h[1] == 1]
    h1_index = h1s[0][0] - 1 if h1s else None
    metadata = parse_metadata(lines, h1_index)
    for key, value in (metadata_overrides or {}).items():
        if value:
            metadata[key] = strip_meta_value(value)

    body_start = h1_index if h1_index is not None else 0
    body_end = len(lines)
    for idx in range(body_start + 1, len(lines)):
        if not in_code[idx] and STOP_SECTION_RE.match(lines[idx]):
            body_end = idx
            break

    body_headings = [h for h in all_headings if body_start + 1 <= h[0] <= body_end]
    blocks = collect_blocks(lines, body_start, body_end, in_code)
    prose_blocks = [b for b in blocks if b["kind"] != "table"]

    # Headings are excluded from prose-only keyword matching but included in total words.
    body_raw = "\n".join(lines[i] for i in range(body_start, body_end) if not in_code[i])
    body_clean = clean_markdown(body_raw)
    body_words = extract_words(body_clean)
    total_words = len(body_words)

    heading_text_by_line = {h[0]: h[2] for h in body_headings}
    after_h1_tokens: List[str] = []
    after_h1_parts: List[str] = []
    for idx in range((h1_index + 1) if h1_index is not None else 0, body_end):
        if in_code[idx]:
            continue
        cleaned = clean_markdown(lines[idx])
        if idx + 1 in heading_text_by_line:
            after_h1_parts.append(heading_text_by_line[idx + 1])
        elif cleaned:
            after_h1_parts.append(cleaned)
        after_h1_tokens.extend(extract_words(cleaned))
    after_h1_norm = normalize_phrase(" ".join(after_h1_parts))

    print("SEO Article Lint")
    print("=" * 72)
    print(f"File: {path}")
    print(f"Keyword: {keyword if keyword else '(not supplied)'}")
    print(f"Words in body: {total_words:,}")
    print()

    # ---------------- Metadata ----------------
    print("METADATA")
    title = metadata.get("title", "")
    meta = metadata.get("meta", "")
    slug = metadata.get("slug", "")
    if title:
        status = "OK" if 50 <= len(title) <= 60 else "WARN"
        print(f"[{status}] Title tag: {len(title)} chars (target 50-60) - {title}")
    else:
        print("[WARN] Title tag not found (expected a 'Title tag:' line or YAML title).")
    if meta:
        status = "OK" if 140 <= len(meta) <= 160 else "WARN"
        print(f"[{status}] Meta description: {len(meta)} chars (target 140-160) - {meta}")
    else:
        print("[WARN] Meta description not found (expected a 'Meta description:' line or YAML description).")
    if slug:
        slug_ok = re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) is not None
        slug_words = len(slug.split("-")) if slug.strip() else 0
        if not slug_ok:
            print(f"[WARN] URL slug: '{slug}' - use lowercase letters, digits, and single hyphens only.")
        elif not 3 <= slug_words <= 6:
            print(f"[WARN] URL slug: '{slug}' ({slug_words} words, target 3-6).")
        else:
            print(f"[OK] URL slug: '{slug}' ({slug_words} words)")
    else:
        print("[WARN] URL slug not found (expected a 'URL slug:' line or YAML slug).")
    print()

    # ---------------- Keyword placement ----------------
    if keyword and keyword.strip():
        kw_norm = normalize_phrase(keyword)
        print("KEYWORD PLACEMENT")
        if not kw_norm:
            print("[WARN] Keyword contains no searchable words; skipping keyword checks.")
        else:
            kw_pattern = re.compile(r"(?<!\w)" + re.escape(kw_norm) + r"(?!\w)")

            def contains_kw(text: str) -> bool:
                return bool(kw_pattern.search(normalize_phrase(text)))

            first100 = normalize_phrase(" ".join(after_h1_tokens[:100]))
            h2s = [h[2] for h in body_headings if h[1] == 2]
            checks = [
                ("Title tag", contains_kw(title) if title else None),
                ("H1", contains_kw(h1s[0][2]) if h1s else None),
                ("First 100 words after H1", bool(kw_pattern.search(first100))),
                ("At least one H2", any(contains_kw(h) for h in h2s) if h2s else False),
            ]
            for label, passed in checks:
                if passed is True:
                    print(f"[OK] {label}: exact keyword found")
                elif passed is False:
                    print(f"[WARN] {label}: exact keyword not found")
                else:
                    print(f"[WARN] {label}: cannot check (field missing)")

            occurrences = len(kw_pattern.findall(after_h1_norm))
            density = (occurrences / total_words * 100) if total_words else 0.0
            density_status = "WARN" if density > 3.0 else "OK"
            print(
                f"[{density_status}] Exact-match body usage (after H1): {occurrences} "
                f"occurrence(s), about {density:.1f}% of body words"
            )
            if density > 3.0:
                print("       High exact-match rate: check for forced repetition and use synonyms.")
            print()

    # ---------------- Structure ----------------
    print("STRUCTURE")
    h1_count = len(h1s)
    print(f"[{'OK' if h1_count == 1 else 'WARN'}] H1 count: {h1_count}")
    h2_count = sum(1 for h in body_headings if h[1] == 2)
    h3_count = sum(1 for h in body_headings if h[1] == 3)
    if h2_count:
        print(f"[OK] H2 count: {h2_count} | H3 count: {h3_count}")
    else:
        print(f"[{'WARN' if total_words > 200 else 'INFO'}] No H2 headings found")

    prev_level: Optional[int] = None
    jumps: List[str] = []
    for line_no, level, text in body_headings:
        if prev_level is not None and level > prev_level + 1:
            jumps.append(f"line {line_no}: H{prev_level} -> H{level} ('{text}')")
        prev_level = level
    if jumps:
        for jump in jumps:
            print(f"[WARN] Heading level jump: {jump}")
    else:
        print("[OK] No heading level jumps")

    generic = []
    for line_no, level, text in body_headings:
        if level >= 2 and any(p.match(text.strip()) for p in GENERIC_HEADING_PATTERNS):
            generic.append((line_no, text))
    print()

    # ---------------- Prose stats ----------------
    print("PROSE STATS")
    all_sentences: List[Tuple[int, int, str]] = []
    for block in prose_blocks:
        for sentence in split_sentences(str(block["text"])):
            all_sentences.append((int(block["line"]), len(extract_words(sentence)), sentence))
    sentence_lengths = [item[1] for item in all_sentences if item[1] > 0]
    avg_len = sum(sentence_lengths) / len(sentence_lengths) if sentence_lengths else 0.0
    if avg_len > 24:
        print(f"[WARN] Average sentence length: {avg_len:.1f} words (consider splitting long sentences)")
    else:
        print(f"[OK] Average sentence length: {avg_len:.1f} words across {len(sentence_lengths)} sentence(s)")

    long_sentences = sorted([s for s in all_sentences if s[1] > 35], key=lambda s: -s[1])
    if long_sentences:
        print(f"[WARN] Long sentences (>35 words): {len(long_sentences)}")
        for line_no, word_count, sentence in long_sentences[:3]:
            preview = re.sub(r"\s+", " ", sentence)
            print(f"       line {line_no}, {word_count} words: {preview[:110]}{'...' if len(preview) > 110 else ''}")
    else:
        print("[OK] No sentences over 35 words in prose blocks")

    long_paragraphs: List[Tuple[int, int, int]] = []
    for block in prose_blocks:
        if block["kind"] != "p":
            continue
        words = len(extract_words(str(block["text"])))
        sentences = len(split_sentences(str(block["text"])))
        if sentences > 5 or words > 120:
            long_paragraphs.append((int(block["line"]), sentences, words))
    if long_paragraphs:
        print(f"[WARN] Long paragraphs (>5 sentences or >120 words): {len(long_paragraphs)}")
        for line_no, sentences, words in long_paragraphs[:5]:
            print(f"       line {line_no}: {sentences} sentences, {words} words")
    else:
        print("[OK] No paragraphs over 5 sentences or 120 words")

    em_dashes = body_raw.count("\u2014")
    exclamations = len(re.findall(r"!(?!\[)", body_raw))
    print(f"[{'OK' if em_dashes <= 2 else 'WARN'}] Em dashes: {em_dashes} (keep to 1-2 in a typical article)")
    print(f"[{'OK' if exclamations == 0 else 'WARN'}] Exclamation marks in body: {exclamations}")
    print()

    # ---------------- AI tells ----------------
    print("STYLE FLAGS (review prompts, not automatic edits)")
    tells = find_ai_tells(lines, body_start, body_end, in_code)
    if not tells:
        print("[OK] No listed AI-tell phrases detected")
    else:
        total_flags = sum(total for _, total, _ in tells)
        print(f"Found {total_flags} match(es) across {len(tells)} pattern(s):")
        for label, total, examples in tells[:25]:
            line_no, preview = examples[0]
            more = f" (+{total - 1} more)" if total > 1 else ""
            print(f"[FLAG] {label} x{total}{more} - line {line_no}: \"{preview}\"")
        if len(tells) > 25:
            print(f"       ... and {len(tells) - 25} more pattern(s)")
    print()

    # ---------------- Generic headings ----------------
    print("HEADINGS TO REVIEW")
    if not generic:
        print("[OK] No obviously generic headings detected")
    else:
        for line_no, text in generic:
            print(f"[FLAG] line {line_no}: '{text}' - make the heading specific or remove it")
    print()

    # ---------------- Placeholders ----------------
    print("PLACEHOLDERS")
    placeholder_patterns = [
        ("VERIFY", re.compile(r"\[VERIFY\b[^\]]*\]", re.I)),
        ("INTERNAL LINK", re.compile(r"\[INTERNAL LINK\b[^\]]*\]", re.I)),
    ]
    found_any = False
    for name, pattern in placeholder_patterns:
        hits: List[Tuple[int, str]] = []
        for idx, line in enumerate(lines, 1):
            for match in pattern.finditer(line):
                hits.append((idx, match.group(0)))
        if hits:
            found_any = True
            print(f"[NOTE] {len(hits)} {name} placeholder(s) left for the author:")
            for line_no, text in hits[:10]:
                print(f"       line {line_no}: {text}")
    if not found_any:
        print("[OK] No [VERIFY] or [INTERNAL LINK] placeholders")

    print()
    print("Reminder: flags are review prompts, not automatic edits. Fix real problems;")
    print("keep a flagged term when it is the clearest technical choice or user voice.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Review an SEO article draft for common issues.")
    parser.add_argument("path", help="Path to the Markdown draft")
    parser.add_argument("--keyword", default="", help="Primary keyword to check placement for")
    parser.add_argument("--title", default="", help="Title tag (overrides metadata in the file)")
    parser.add_argument(
        "--meta", "--description", dest="meta", default="",
        help="Meta description (overrides metadata in the file)",
    )
    parser.add_argument("--slug", default="", help="URL slug (overrides metadata in the file)")
    args = parser.parse_args()
    overrides = {"title": args.title.strip(), "meta": args.meta.strip(), "slug": args.slug.strip()}
    return lint_article(Path(args.path), args.keyword.strip() or None, overrides)


if __name__ == "__main__":
    raise SystemExit(main())
