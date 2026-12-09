from langchain_text_splitters import RecursiveCharacterTextSplitter


splitter = RecursiveCharacterTextSplitter(
    chunk_size=800,
    chunk_overlap=100,
    separators=["\n\n", "\n", " ", ""]
)


def create_chunks(pages: list[dict]) -> list[dict]:

    chunks = []

    for page in pages:

        fragments = splitter.split_text(page["content"])

        for fragment in fragments:
            chunks.append({
                "content": fragment,
                "page_number": page["page_number"]
            })

    return chunks