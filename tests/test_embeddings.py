from rag import embeddings


class FakeVectors(list):
    def tolist(self):
        return list(self)


class FakeModel:
    def __init__(self):
        self.encoded_texts = None
        self.options = None

    def encode(self, texts, **kwargs):
        self.encoded_texts = texts
        self.options = kwargs
        return FakeVectors([[0.6, 0.8] for _ in texts])


def test_embed_texts_uses_normalized_sentence_transformer_embeddings(monkeypatch):
    model = FakeModel()
    monkeypatch.setattr(embeddings, "_get_model", lambda: model)

    result = embeddings.embed_texts(["tuition policy", "library hours"])

    assert result == [[0.6, 0.8], [0.6, 0.8]]
    assert model.encoded_texts == ["tuition policy", "library hours"]
    assert model.options == {
        "convert_to_numpy": True,
        "normalize_embeddings": True,
    }


def test_embed_texts_returns_empty_result_without_loading_model(monkeypatch):
    monkeypatch.setattr(
        embeddings,
        "_get_model",
        lambda: (_ for _ in ()).throw(AssertionError("model should not be loaded")),
    )

    assert embeddings.embed_texts([]) == []
