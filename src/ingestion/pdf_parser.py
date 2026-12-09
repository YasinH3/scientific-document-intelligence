from pathlib import Path

import pymupdf


def extract_pages(file_path: str | Path) -> list[dict]:

    pages = []

    with pymupdf.open(file_path) as document:
        for i, page in enumerate(document):

            content = page.get_text(sort=True).strip()

            if content:
                pages.append({
                    "page_number": i + 1,
                    "content": content
                })

    return pages