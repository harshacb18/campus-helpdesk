from rag import vector_store


class FakeCollection:
    def __init__(self):
        self.records = {}

    def get(self, where, include):
        records = {
            key: value for key, value in self.records.items()
            if value["metadata"]["document_id"] == where["document_id"]
        }
        return {
            "ids": list(records),
            "metadatas": [record["metadata"] for record in records.values()],
        }

    def upsert(self, ids, embeddings, documents, metadatas):
        for item_id, embedding, document, metadata in zip(ids, embeddings, documents, metadatas):
            self.records[item_id] = {
                "embedding": embedding,
                "document": document,
                "metadata": metadata,
            }

    def delete(self, ids):
        for item_id in ids:
            self.records.pop(item_id, None)


def test_reindexing_reuses_chunk_ids_and_updates_category(monkeypatch, tmp_path):
    fake_collection = FakeCollection()
    store = vector_store.CampusVectorStore.__new__(vector_store.CampusVectorStore)
    store.collection = fake_collection
    source = tmp_path / "attendance" / "sample_attendance_policy.pdf"
    source.parent.mkdir()
    source.touch()

    monkeypatch.setattr(
        vector_store,
        "load_pdf",
        lambda _: ([{
            "text": "Attendance minimum is 75%.",
            "page_number": 1,
            "filename": source.name,
            "document_id": source.stem,
        }], 1),
    )
    monkeypatch.setattr(vector_store, "embed_texts", lambda texts: [[0.1, 0.2] for _ in texts])
    monkeypatch.setattr(vector_store.database, "document_record", lambda *args: None)
    monkeypatch.setattr(vector_store.database, "audit", lambda *args: None)

    first = store.index_pdf(source, is_sample=True)
    first_ids = set(fake_collection.records)
    second = store.index_pdf(source, category="attendance", is_sample=True)

    assert first["chunk_count"] == second["chunk_count"] == 1
    assert set(fake_collection.records) == first_ids
    only_record = next(iter(fake_collection.records.values()))
    assert only_record["metadata"]["category"] == "attendance"
    assert only_record["metadata"]["is_sample"] is True
