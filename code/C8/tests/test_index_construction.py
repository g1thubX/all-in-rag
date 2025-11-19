"""
索引构建模块单元测试
涵盖嵌入初始化、向量索引构建、增量更新、存储与加载
"""

from pathlib import Path
import pytest
from langchain_core.documents import Document

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_modules.index_construction import IndexConstructionModule


class FakeEmbeddings:
    """简化的嵌入模型，用于测试"""

    def __init__(self, *args, **kwargs):
        self.initialized_with = kwargs

    def embed_documents(self, texts):  # pragma: no cover - langchain接口兼容
        return [[float(index)] * 3 for index, _ in enumerate(texts)]


class FakeFAISS:
    """自定义的FAISS替身，用于模拟向量存储行为"""

    def __init__(self, documents, embedding):
        self.documents = list(documents)
        self.embedding = embedding
        self.saved_path = None

    @classmethod
    def from_documents(cls, documents, embedding):
        return cls(documents, embedding)

    def add_documents(self, new_documents):
        self.documents.extend(new_documents)

    def save_local(self, save_path):
        self.saved_path = save_path

    @classmethod
    def load_local(cls, load_path, embedding, allow_dangerous_deserialization=False):
        instance = cls([], embedding)
        instance.loaded_path = load_path
        return instance

    def similarity_search(self, query, k=5):
        return self.documents[:k]


@pytest.fixture(autouse=True)
def patch_dependencies(monkeypatch):
    """为所有测试替换昂贵的依赖"""
    monkeypatch.setattr(
        "rag_modules.index_construction.HuggingFaceEmbeddings",
        FakeEmbeddings,
    )
    monkeypatch.setattr("rag_modules.index_construction.FAISS", FakeFAISS)


@pytest.fixture
def sample_chunks():
    return [
        Document(page_content="食谱1", metadata={"chunk_id": "1"}),
        Document(page_content="食谱2", metadata={"chunk_id": "2"}),
        Document(page_content="食谱3", metadata={"chunk_id": "3"}),
    ]


def test_build_vector_index(sample_chunks):
    module = IndexConstructionModule(model_name="fake-model", index_save_path="./vector_index")
    vectorstore = module.build_vector_index(sample_chunks)

    assert vectorstore is module.vectorstore
    assert len(vectorstore.documents) == len(sample_chunks)


def test_build_vector_index_with_empty_chunks():
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")

    with pytest.raises(ValueError):
        module.build_vector_index([])


def test_add_documents_requires_vectorstore(sample_chunks):
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")

    with pytest.raises(ValueError):
        module.add_documents(sample_chunks)


def test_add_documents_success(sample_chunks):
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")
    module.vectorstore = FakeFAISS.from_documents([], module.embeddings)

    module.add_documents(sample_chunks)

    assert len(module.vectorstore.documents) == len(sample_chunks)


def test_save_index(sample_chunks, tmp_path):
    save_path = tmp_path / "faiss"
    module = IndexConstructionModule(model_name="fake", index_save_path=str(save_path))
    module.vectorstore = FakeFAISS.from_documents(sample_chunks, module.embeddings)

    module.save_index()

    assert module.vectorstore.saved_path == str(save_path)
    assert save_path.exists()


def test_save_index_without_store_raises(sample_chunks):
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")

    with pytest.raises(ValueError):
        module.save_index()


def test_load_index_when_path_exists(tmp_path):
    index_dir = tmp_path / "vector_index"
    index_dir.mkdir()

    module = IndexConstructionModule(model_name="fake", index_save_path=str(index_dir))
    vectorstore = module.load_index()

    assert isinstance(vectorstore, FakeFAISS)
    assert vectorstore.loaded_path == str(index_dir)


def test_load_index_when_path_missing(tmp_path, monkeypatch):
    index_dir = tmp_path / "missing"

    module = IndexConstructionModule(model_name="fake", index_save_path=str(index_dir))

    vectorstore = module.load_index()

    assert vectorstore is None


def test_similarity_search_uses_vectorstore(sample_chunks):
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")
    module.vectorstore = FakeFAISS.from_documents(sample_chunks, module.embeddings)

    results = module.similarity_search("家常菜", k=2)

    assert len(results) == 2
    assert all(isinstance(doc, Document) for doc in results)


def test_similarity_search_without_store():
    module = IndexConstructionModule(model_name="fake", index_save_path="./index")

    with pytest.raises(ValueError):
        module.similarity_search("任意查询")
