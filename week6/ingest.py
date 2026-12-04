"""Load the Kubernetes workload docs, split them into chunks, embed them and store them in Chroma."""
import re
from pathlib import Path

from rag_common import DOCS_DIR, DOCS_URL, embed, get_collection

MAX_CHARS = 1500   # roughly 300-400 tokens per chunk
OVERLAP = 200      # characters repeated from the previous chunk
BATCH = 32         # chunks embedded per call

FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)
TITLE = re.compile(r"^title:\s*(.+)$", re.M)
TOOLTIP = re.compile(r"{{<\s*glossary_tooltip([^>]*)>}}")
SHORTCODE = re.compile(r"{{[<%].*?[>%]}}", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
WHATSNEXT = re.compile(r'{{%\s*heading\s+"whatsnext"\s*%}}')
HEADING_ID = re.compile(r"\s*{#([\w-]+)}\s*$")   # custom anchor, e.g. "## Success policy {#success-policy}"


def tooltip_text(match: re.Match) -> str:
    """Replace a glossary tooltip with its visible word."""
    args = match.group(1)
    text = re.search(r'text="([^"]+)"', args)
    term = re.search(r'term_id="([^"]+)"', args)
    if text:
        return text.group(1)
    return term.group(1).replace("-", " ") if term else ""


def clean(raw: str) -> tuple[str, str]:
    """Return (title, plain markdown) without the page settings and Hugo template codes."""
    title = ""
    meta = FRONT_MATTER.match(raw)
    if meta:
        found = TITLE.search(meta.group(1))
        title = found.group(1).strip().strip('"') if found else ""
        raw = raw[meta.end():]
    text = TOOLTIP.sub(tooltip_text, raw)
    text = WHATSNEXT.sub("What's next", text)
    text = SHORTCODE.sub("", text)
    text = COMMENT.sub("", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return title, text.strip()


def split_sections(text: str) -> list[tuple[str, str, str]]:
    """Split a page on its level-2 headings: [(heading, anchor, section text), ...]."""
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    sections = [("Overview", "", parts[0])]
    for i in range(1, len(parts), 2):
        heading = parts[i].strip()
        custom = HEADING_ID.search(heading)
        if custom:
            heading, anchor = heading[:custom.start()], custom.group(1)
        else:
            anchor = slug(heading)
        sections.append((heading, anchor, parts[i + 1]))
    return [(heading, anchor, body.strip()) for heading, anchor, body in sections if body.strip()]


def chunk(body: str) -> list[str]:
    """Cut a section into pieces of at most MAX_CHARS at paragraph breaks, with a small overlap."""
    chunks, current = [], ""
    for paragraph in body.split("\n\n"):
        if current and len(current) + len(paragraph) > MAX_CHARS:
            chunks.append(current)
            tail = current[-OVERLAP:]
            current = tail[tail.find(" ") + 1:] + "\n\n" + paragraph
        else:
            current = f"{current}\n\n{paragraph}" if current else paragraph
    if current:
        chunks.append(current)
    return chunks


def slug(heading: str) -> str:
    """Turn a heading into the anchor the website uses, e.g. 'Creating a Deployment' -> 'creating-a-deployment'."""
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def page_url(path: Path) -> str:
    """The kubernetes.io address of a docs file."""
    rel = path.relative_to(DOCS_DIR).with_suffix("")
    if rel.name == "_index":
        rel = rel.parent
    return DOCS_URL if str(rel) == "." else f"{DOCS_URL}{rel.as_posix()}/"


def main() -> None:
    files = sorted(DOCS_DIR.rglob("*.md"))
    ids, docs, metas = [], [], []
    for path in files:
        title, text = clean(path.read_text(encoding="utf-8"))
        url = page_url(path)
        rel = path.relative_to(DOCS_DIR).as_posix()
        n = 0
        for section, anchor, body in split_sections(text):
            for piece in chunk(body):
                ids.append(f"{rel}::{n:03d}")
                # the page title and section go into the text too, so they help the search
                docs.append(f"{title} > {section}\n\n{piece}")
                link = f"{url}#{anchor}" if anchor else url
                metas.append({"title": title, "section": section, "url": link})
                n += 1

    collection = get_collection()
    for start in range(0, len(ids), BATCH):
        batch = slice(start, start + BATCH)
        collection.upsert(ids=ids[batch], documents=docs[batch],
                          embeddings=embed(docs[batch], "document"), metadatas=metas[batch])
        print(f"Stored {min(start + BATCH, len(ids))} of {len(ids)} chunks")
    print(f"Done: {len(ids)} chunks from {len(files)} pages.")


if __name__ == "__main__":
    main()
