import os

import httpx


API_URL = os.getenv(
    "API_URL",
    "http://localhost:8000"
).rstrip("/")


def request(method: str, endpoint: str, **kwargs):

    response = httpx.request(
        method,
        f"{API_URL}{endpoint}",
        timeout=120.0,
        **kwargs
    )

    response.raise_for_status()

    if response.status_code == 204:
        return None

    return response.json()


def check_health():
    return request("GET", "/health")


def upload_document(filename: str, content: bytes):

    return request(
        "POST",
        "/documents",
        files={
            "file": (
                filename,
                content,
                "application/pdf"
            )
        }
    )


def list_documents():
    return request("GET", "/documents")


def delete_document(document_id: int):
    return request("DELETE", f"/documents/{document_id}")


def search_documents(query: str, top_k: int = 5):

    return request(
        "POST",
        "/search",
        json={
            "query": query,
            "top_k": top_k
        }
    )


def chat(question: str):

    return request(
        "POST",
        "/chat",
        json={"question": question}
    )