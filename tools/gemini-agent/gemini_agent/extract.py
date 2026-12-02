"""Clean Gemini output into a validatable answer body. Browser I/O is separate."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser

import yaml

from gemini_agent.writer import normalize_difficulty, normalize_tags

FENCE_RE = re.compile(r"^```(?:markdown|md)?\n([\s\S]*)\n```\s*$")
FRONTMATTER_RE = re.compile(r"^---\n([\s\S]*?)\n---\n?([\s\S]*)$")
TRAILING_CHROME_RE = re.compile(
    r"(?im)^(sure[,.]?|let me know|would you like|i hope (this|that) helps|"
    r"happy to (help|go deeper)|anything else)\b.*$"
)
CHROME_LINE_RE = re.compile(
    r"(?i)^(chatgpt said:|you said:|writing|response complete)$"
)
GUIDE_H2 = (
    "Short answer",
    "Detailed explanation",
    "Example",
    "Pitfalls",
    "Follow-up questions",
    "Key takeaways",
)
LANG_LABELS = {
    "c#": "csharp",
    "csharp": "csharp",
    "cs": "csharp",
    "sql": "sql",
    "t-sql": "sql",
    "tsql": "sql",
    "transact-sql": "sql",
    "typescript": "typescript",
    "ts": "typescript",
    "angular": "typescript",
    "javascript": "javascript",
    "js": "javascript",
    "html": "html",
    "dockerfile": "dockerfile",
    "bash": "bash",
    "shell": "bash",
    "sh": "bash",
    "console": "bash",
    "terminal": "bash",
    "zsh": "bash",
    "yaml": "yaml",
    "yml": "yaml",
    "json": "json",
    "plain text": "text",
    "text": "text",
}
TAG_LINE_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,40}$")


@dataclass
class Cleaned:
    difficulty: str
    tags: list[str]
    body: str
    raw_yaml: dict = field(default_factory=dict)


def looks_like_markdown(text: str) -> bool:
    """True iff body has '## Short answer' and (a fence or '### Q:')."""
    if "## Short answer" not in text:
        return False
    return "```" in text or "### Q:" in text


def heading_markers() -> tuple[str, ...]:
    return tuple(f"## {h}" for h in GUIDE_H2)


def present_headings(body: str) -> list[str]:
    text = body or ""
    return [h for h in heading_markers() if h in text]


def missing_headings(body: str) -> list[str]:
    text = body or ""
    return [h for h in heading_markers() if h not in text]


def stitch(first_body: str, continuation_body: str) -> str:
    """Join a truncated first response with a remainder (or keep a full rewrite).

    Copy always returns the last turn. A continue-repair is remainder-only, so
    the orchestrator must keep the earlier headings. If the model ignored that
    and restarted at Short answer, prefer the rewrite.
    """
    first = (first_body or "").strip()
    cont = (continuation_body or "").strip()
    if not cont:
        return first + ("\n" if first else "")
    if not first:
        return cont + "\n"
    if "## Short answer" in cont:
        return cont + "\n"
    missing = missing_headings(first)
    if not missing:
        return first + "\n"
    hits = [(cont.find(h), h) for h in missing if h in cont]
    if not hits:
        return first + "\n\n" + cont + "\n"
    idx, _ = min(hits, key=lambda item: item[0])
    prefix = cont[:idx].strip()
    rest = cont[idx:].strip()
    parts = [first]
    if prefix:
        parts.append(prefix)
    parts.append(rest)
    return "\n\n".join(parts).strip() + "\n"


def looks_like_envelope(text: str) -> bool:
    """True when clipboard is the pasted prompt, not the model answer."""
    t = text or ""
    return (
        "BEGIN MENTOR ROLE" in t
        or "Adopt the mentor role below" in t
        or "----- BEGIN MENTOR ROLE -----" in t
    )


def _start_of_document(text: str) -> str:
    stripped = text.strip()
    if stripped.startswith("---") or stripped.startswith("## Short answer"):
        return stripped
    fm = re.search(r"(?m)^---\s*$", stripped)
    sa = stripped.find("## Short answer")
    cuts = []
    if fm:
        cuts.append(fm.start())
    if sa != -1:
        cuts.append(sa)
    if not cuts:
        return stripped
    return stripped[min(cuts) :].lstrip()


def _is_guide_h2(line: str) -> bool:
    return line.strip() in GUIDE_H2 or line.strip() in {f"## {h}" for h in GUIDE_H2}


def _lang_of(line: str) -> str | None:
    key = line.strip().lower()
    return LANG_LABELS.get(key)


_SQL_TYPES = (
    r"IDENTITY|PRIMARY|FOREIGN|CONSTRAINT|NVARCHAR|VARCHAR|NCHAR|"
    r"DECIMAL|NUMERIC|INT|BIGINT|SMALLINT|TINYINT|BIT|DATETIME2|"
    r"DATETIME|UNIQUEIDENTIFIER|CLUSTERED|NONCLUSTERED|REFERENCES|"
    r"NOT\s+NULL"
)


def _looks_like_code(line: str) -> bool:
    raw = line
    s = line.strip()
    if not s:
        return True
    if re.search(
        r"[{};]|=>|^\s*(public|private|protected|internal|using|namespace|"
        r"class|record|interface|void|async|await|var|return|if|for|"
        r"foreach|while|new|import|export|const|let|@Component|"
        r"@Injectable)\b|^\s*(app|builder)\.",
        s,
    ):
        return True
    if re.match(
        r"^\s*(FROM|COPY|ADD|RUN|WORKDIR|ENV|ARG|LABEL|EXPOSE|USER|VOLUME|"
        r"HEALTHCHECK|CMD|ENTRYPOINT|STOPSIGNAL|SHELL|ONBUILD|MAINTAINER)\b",
        s,
    ):
        return True
    if re.match(
        r"^\s*(docker|docker-compose|dockerd|containerd|nerdctl|podman|"
        r"buildah|ctr|runc|buildctl|buildx|systemctl|curl|git|gh|glab)\b",
        s,
    ):
        return True
    if re.search(
        r"^\s*(CREATE|ALTER|DROP|SELECT|INSERT|UPDATE|DELETE|DECLARE|BEGIN|"
        r"END|EXEC|EXECUTE|MERGE|TRUNCATE|GRANT|WITH|FROM|WHERE|JOIN|GO|"
        r"SET|USE|COMMIT|ROLLBACK|TRY|CATCH|PRINT|VALUES|INTO)\b",
        s,
        re.I,
    ):
        return True
    sql_type = re.search(rf"\b({_SQL_TYPES})\b", s, re.I)
    if sql_type and (raw[:1] in " \t" or len(s.split()) <= 7):
        return True
    if re.match(r"^[\s\(\)\[\];,]+$", s):
        return True
    if s.startswith(("//", "/*", "*", "#", "--")):
        return True
    if s.startswith("@@"):
        return True
    if re.match(r"^[|v^<>\-\s]+$", s, re.I):
        return True
    return False


def _looks_like_prose(line: str) -> bool:
    s = line.strip()
    if not s or _is_guide_h2(s) or _lang_of(s):
        return False
    if _looks_like_code(line):
        return False
    if re.match(r"^[A-Z][A-Za-z][A-Za-z ]{0,40}:$", s):
        return True
    if re.match(r"^\d+\.\s+[A-Z]", s):
        return True
    words = s.split()
    return len(words) >= 5 and s[0].isupper()


def promote_plain_guide(text: str) -> str:
    """Turn ChatGPT inner_text (no ##) into CONTENT-GUIDE markdown.

    Live Q011 bubble Copy/dom_text: 'ChatGPT said:' then 'Short answer' as a
    bare line, 'C#' as a language label, 'Q:' follow-ups without ###.
    """
    if not text or "## Short answer" in text:
        return text
    if "Short answer" not in text:
        return text
    lines = text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    in_followups = False
    while i < len(lines):
        stripped0 = lines[i].strip()
        if not stripped0 or CHROME_LINE_RE.match(stripped0):
            i += 1
            continue
        break
    # Loose 'difficulty:' / 'tags:' block before Short answer.
    fm_diff = ""
    fm_tags: list[str] = []
    if i < len(lines) and re.match(r"(?i)^difficulty:\s*\w+\s*$", lines[i].strip()):
        fm_diff = lines[i].split(":", 1)[1].strip()
        i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i < len(lines) and re.match(r"(?i)^tags:\s*$", lines[i].strip()):
            i += 1
            while i < len(lines):
                raw = lines[i].strip().lstrip("- ").strip()
                if not raw:
                    i += 1
                    continue
                if _is_guide_h2(raw) or _lang_of(raw):
                    break
                if TAG_LINE_RE.match(raw):
                    fm_tags.append(raw)
                    i += 1
                    continue
                break
        if fm_diff or fm_tags:
            out.append("---")
            if fm_diff:
                out.append(f"difficulty: {fm_diff}")
            if fm_tags:
                out.append("tags:")
                out.extend(f"  - {t}" for t in fm_tags)
            out.append("---")
            out.append("")
    while i < len(lines):
        stripped = lines[i].strip()
        lang = _lang_of(stripped)
        if _is_guide_h2(stripped):
            heading = stripped[3:].strip() if stripped.startswith("## ") else stripped
            out.append(f"## {heading}")
            in_followups = heading == "Follow-up questions"
            i += 1
            continue
        if in_followups and re.match(r"^Q:\s+\S", stripped):
            out.append(f"### {stripped}")
            i += 1
            continue
        if lang:
            i += 1
            code: list[str] = []
            while i < len(lines):
                nxt = lines[i].strip()
                if _is_guide_h2(nxt) or _lang_of(nxt):
                    break
                if in_followups and re.match(r"^Q:\s+\S", nxt):
                    break
                if code and _looks_like_prose(lines[i]):
                    break
                code.append(lines[i])
                i += 1
            body = "\n".join(code).strip("\n")
            out.append(f"```{lang}")
            out.append(body)
            out.append("```")
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out).strip() + "\n"


def promote_lang_labels(text: str) -> str:
    """Fence a standalone language label even when ## Short answer is present.

    ChatGPT Copy for SQL Server often emits a `SQL` line then T-SQL, while the
    six headings are already `## `. Docker Copy emits `dockerfile` / `Bash` /
    `YAML` the same way. Git Copy emits `Bash` / `shell` / `console` for CLI.
    promote_plain_guide skips those bodies.
    """
    if not text:
        return text
    lines = text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i = 0
    in_fence = False
    changed = False
    while i < len(lines):
        stripped = lines[i].strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            out.append(lines[i])
            i += 1
            continue
        lang = None if in_fence else _lang_of(stripped)
        if lang:
            start = i
            i += 1
            code: list[str] = []
            while i < len(lines):
                nxt = lines[i].strip()
                if nxt.startswith("```") or _is_guide_h2(nxt) or _lang_of(nxt):
                    break
                if code and _looks_like_prose(lines[i]):
                    break
                code.append(lines[i])
                i += 1
            body = "\n".join(code).strip("\n")
            if body:
                out.append(f"```{lang}")
                out.append(body)
                out.append("```")
                changed = True
                continue
            out.append(lines[start])
            continue
        out.append(lines[i])
        i += 1
    if not changed:
        return text
    return "\n".join(out)


def _strip_thinking(text: str) -> str:
    return _start_of_document(text)


def _unwrap_whole_fence(text: str) -> str:
    m = FENCE_RE.match(text.strip())
    return m.group(1).strip() if m else text.strip()


def _strip_preamble(text: str) -> str:
    return _start_of_document(text)


def _strip_trailing_chrome(text: str) -> str:
    lines = text.rstrip().split("\n")
    while lines:
        last = lines[-1].strip()
        if last == "":
            lines.pop()
            continue
        if TRAILING_CHROME_RE.match(last):
            lines.pop()
            continue
        break
    return "\n".join(lines).rstrip() + "\n"


def _loose_yaml_override(block: str) -> dict:
    """Recover difficulty/tags from ChatGPT YAML that PyYAML rejects.

    Live s18-q203 listed tags as bare slug lines with blank lines and no dashes:

        tags:

        git

        code-review
    """
    out: dict = {}
    lines = (block or "").split("\n")
    i = 0
    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        m_diff = re.match(r"(?i)^difficulty:\s*(\S+)\s*$", stripped)
        if m_diff:
            out["difficulty"] = m_diff.group(1)
            i += 1
            continue
        m_tags = re.match(r"(?i)^tags:\s*(.*)$", stripped)
        if m_tags:
            rest = m_tags.group(1).strip()
            tags: list[str] = []
            if rest:
                rest = rest.strip("[]")
                for part in rest.split(","):
                    slug = part.strip().lstrip("- ").strip()
                    if TAG_LINE_RE.match(slug):
                        tags.append(slug)
            else:
                i += 1
                while i < len(lines):
                    raw = lines[i].strip().lstrip("- ").strip()
                    if not raw:
                        i += 1
                        continue
                    if re.match(
                        r"(?i)^(difficulty|id|number|title|order|status|"
                        r"reviewed|aliasOf)\s*:",
                        raw,
                    ):
                        break
                    if TAG_LINE_RE.match(raw):
                        tags.append(raw)
                        i += 1
                        continue
                    break
                out["tags"] = tags
                continue
            out["tags"] = tags
            i += 1
            continue
        i += 1
    return out


def _load_override_yaml(block: str) -> dict:
    try:
        raw = yaml.safe_load(block) or {}
    except yaml.YAMLError:
        return _loose_yaml_override(block)
    if not isinstance(raw, dict):
        return {}
    return raw


def _parse_yaml_override(text: str) -> tuple[dict, str]:
    m = FRONTMATTER_RE.match(text.strip() + ("\n" if not text.endswith("\n") else ""))
    if not m:
        # FRONTMATTER_RE needs trailing content; try without requiring body
        m2 = re.match(r"^---\n([\s\S]*?)\n---\n?([\s\S]*)$", text.strip())
        if not m2:
            return {}, text
        m = m2
    raw = _load_override_yaml(m.group(1))
    body = re.sub(r"^\n+", "", m.group(2))
    kept = {}
    if "difficulty" in raw:
        kept["difficulty"] = raw["difficulty"]
    if "tags" in raw:
        kept["tags"] = raw["tags"]
    return kept, body


def clean(text: str) -> Cleaned:
    text = (text or "").strip()
    text = promote_plain_guide(text)
    text = _strip_thinking(text)
    text = _unwrap_whole_fence(text)
    text = _strip_preamble(text)
    text = _strip_trailing_chrome(text)
    override, body = _parse_yaml_override(text)
    body = body.strip()
    if not body.startswith("## Short answer") and "## Short answer" in body:
        body = body[body.find("## Short answer") :].strip()
    body = promote_lang_labels(body)
    difficulty = normalize_difficulty(override.get("difficulty"))
    tags = normalize_tags(override.get("tags") or [])
    return Cleaned(difficulty=difficulty, tags=tags, body=body, raw_yaml=override)


def from_clipboard(page, previous: str = "", timeout_s: float = 6.0, *, click_copy=None) -> str:
    """Click Copy on the last model turn, then wait for a *new* clipboard payload.

    A leftover previous answer is already > 200 chars. Returning on first
    length check would write QN's markdown into QN+1.
    """
    import time

    if click_copy is None:
        from gemini_agent.locators import click_copy_last_response as click_copy

    before = (previous or "").strip()
    try:
        page.evaluate("navigator.clipboard.writeText('')")
        before = ""
    except Exception:
        try:
            before = (page.evaluate("navigator.clipboard.readText()") or before).strip()
        except Exception:
            pass
    click_copy(page)
    deadline = time.monotonic() + timeout_s
    text = ""
    while time.monotonic() < deadline:
        try:
            text = page.evaluate("navigator.clipboard.readText()") or ""
        except Exception:
            text = ""
        stripped = text.strip()
        if len(stripped) > 200 and stripped != before:
            return text
        page.wait_for_timeout(200)
    return text


class _MdBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip = 0
        self._in_pre = False
        self._in_code = False
        self._code_lang = ""
        self._code: list[str] = []
        self._li = 0
        self._heading = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("script", "style"):
            self._skip += 1
            return
        if self._skip:
            return
        ad = {k: v or "" for k, v in attrs}
        if tag in ("h1", "h2", "h3", "h4"):
            self._heading = int(tag[1])
            self.parts.append("\n\n" + "#" * self._heading + " ")
        elif tag == "p":
            self.parts.append("\n\n")
        elif tag == "br":
            self.parts.append("\n")
        elif tag == "li":
            self._li += 1
            self.parts.append("\n- ")
        elif tag == "pre":
            self._in_pre = True
            self._code = []
        elif tag == "code":
            self._in_code = True
            klass = ad.get("class", "")
            lang = ""
            for piece in klass.split():
                if piece.startswith("language-"):
                    lang = piece[len("language-") :]
            if self._in_pre:
                if lang:
                    self._code_lang = LANG_LABELS.get(lang.lower(), lang)
                elif "csharp" in klass.lower():
                    self._code_lang = "csharp"
                elif "typescript" in klass.lower() or "language-ts" in klass.lower():
                    self._code_lang = "typescript"
                elif "sql" in klass.lower():
                    self._code_lang = "sql"
                else:
                    self._code_lang = ""
            elif not self._in_pre:
                self.parts.append("`")
        elif tag == "strong" or tag == "b":
            self.parts.append("**")
        elif tag == "em" or tag == "i":
            self.parts.append("*")

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style"):
            self._skip = max(0, self._skip - 1)
            return
        if self._skip:
            return
        if tag in ("h1", "h2", "h3", "h4"):
            self._heading = 0
            self.parts.append("\n")
        elif tag == "li":
            self._li = max(0, self._li - 1)
        elif tag == "code":
            if self._in_pre:
                pass
            else:
                self.parts.append("`")
            self._in_code = False
        elif tag == "pre":
            lang = self._code_lang or ""
            body = "".join(self._code).strip("\n")
            fence = f"```{lang}\n{body}\n```"
            self.parts.append("\n\n" + fence + "\n")
            self._in_pre = False
            self._code_lang = ""
            self._code = []
        elif tag == "strong" or tag == "b":
            self.parts.append("**")
        elif tag == "em" or tag == "i":
            self.parts.append("*")

    def handle_data(self, data: str) -> None:
        if self._skip:
            return
        if self._in_pre:
            self._code.append(data)
            return
        self.parts.append(data)


def from_html(html: str) -> str:
    """Headings/lists/pre>code → markdown. Stdlib only."""
    parser = _MdBuilder()
    parser.feed(html or "")
    parser.close()
    text = "".join(parser.parts)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text + ("\n" if text else "")
