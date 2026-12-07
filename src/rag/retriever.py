"""Bulletin evidence retrieval. Retrieval supports citations; rules decide applicability."""
from pathlib import Path
import re
from src.repository.database import ROOT, get_bulletins


def _fallback_passages(query: str, bulletin_ids: list[str], limit: int = 4) -> list[dict]:
    terms = set(re.findall(r"[a-z0-9-]+", query.lower()))
    by_id = {b["bulletin_id"]: b for b in get_bulletins()}
    passages = []
    for bulletin_id in bulletin_ids:
        b = by_id.get(bulletin_id)
        if not b:
            continue
        path = ROOT / "data" / "bulletins" / b["source_file"]
        if not path.exists():
            continue
        if path.suffix.lower() == ".pdf":
            try:
                from pypdf import PdfReader
                text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
            except Exception:
                summary_path = path.with_suffix(".md")
                text = summary_path.read_text(encoding="utf-8") if summary_path.exists() else ""
        else:
            text = path.read_text(encoding="utf-8")
        score = len(terms.intersection(set(re.findall(r"[a-z0-9-]+", text.lower()))))
        passages.append({"bulletin_id": bulletin_id, "source": b["source_file"],
                         "section": b["source_section"], "text": text, "score": score})
    return sorted(passages, key=lambda p: p["score"], reverse=True)[:limit]


def retrieve_evidence(query: str, bulletin_ids: list[str], limit: int = 4) -> list[dict]:
    """Use LangChain loaders/splitter and Chroma when installed; always return cited evidence."""
    if not bulletin_ids:
        return []
    try:
        from langchain_community.document_loaders import TextLoader, PyPDFLoader
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        from langchain_core.embeddings import Embeddings
        try:
            from langchain_chroma import Chroma
        except ImportError:
            from langchain_community.vectorstores import Chroma

        class LocalHashEmbeddings(Embeddings):
            """Tiny deterministic embeddings keep the classroom demo local and key-free."""
            def _vector(self, text: str) -> list[float]:
                tokens = re.findall(r"[a-z0-9-]+", text.lower())
                vector = [0.0] * 128
                for token in tokens:
                    index = sum((i + 1) * ord(c) for i, c in enumerate(token)) % len(vector)
                    vector[index] += 1.0
                norm = sum(x * x for x in vector) ** 0.5 or 1.0
                return [x / norm for x in vector]
            def embed_documents(self, texts: list[str]) -> list[list[float]]:
                return [self._vector(t) for t in texts]
            def embed_query(self, text: str) -> list[float]:
                return self._vector(text)

        docs = []
        for b in get_bulletins():
            path = ROOT / "data" / "bulletins" / b["source_file"]
            if not path.exists():
                continue
            loaded = PyPDFLoader(str(path)).load() if path.suffix.lower() == ".pdf" else TextLoader(str(path), encoding="utf-8").load()
            for doc in loaded:
                doc.metadata.update(bulletin_id=b["bulletin_id"], source=b["source_file"], section=b["source_section"])
            docs.extend(loaded)
        chunks = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=80).split_documents(docs)
        if not chunks:
            return []
        store = Chroma(collection_name="maintenance_compliance_sources_v2", embedding_function=LocalHashEmbeddings(),
                       persist_directory=str(ROOT / "database" / "chroma"))
        if store._collection.count() == 0:
            store.add_documents(chunks)
        source_filter = {"bulletin_id": bulletin_ids[0]} if len(bulletin_ids) == 1 else {"bulletin_id": {"$in": bulletin_ids}}
        hits = store.similarity_search(query, k=limit, filter=source_filter)
        return [{"bulletin_id": d.metadata["bulletin_id"], "source": d.metadata["source"],
                 "section": d.metadata["section"], "text": d.page_content, "score": None} for d in hits]
    except Exception:
        # Optional retrieval dependencies may be unavailable; keep cited demo functional.
        return _fallback_passages(query, bulletin_ids, limit)
