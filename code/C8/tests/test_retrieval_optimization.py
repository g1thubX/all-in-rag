"""
检索优化模块的单元测试
测试混合检索、元数据过滤、RRF重排序算法
"""

from pathlib import Path
import pytest
from langchain_core.documents import Document

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_modules.retrieval_optimization import RetrievalOptimizationModule


class FakeRetriever:
    """模拟检索器，返回预设的文档列表"""

    def __init__(self, documents):
        self.documents = documents

    def get_relevant_documents(self, query):
        return self.documents


class FakeFAISS:
    """模拟FAISS向量存储"""

    def __init__(self, documents):
        self.documents = documents

    def as_retriever(self, search_type="similarity", search_kwargs=None):
        return FakeRetriever(self.documents[:search_kwargs.get("k", 5)])


class FakeBM25Retriever:
    """模拟BM25检索器"""

    def __init__(self, documents, k=5):
        self.documents = documents
        self.k = k

    @classmethod
    def from_documents(cls, documents, k=5):
        return cls(documents, k)

    def get_relevant_documents(self, query):
        return self.documents[:self.k]


@pytest.fixture
def sample_chunks():
    """提供测试用的文档块"""
    return [
        Document(
            page_content="宫保鸡丁是一道经典川菜",
            metadata={"dish_name": "宫保鸡丁", "category": "荤菜", "difficulty": "中等"}
        ),
        Document(
            page_content="清炒西兰花健康又美味",
            metadata={"dish_name": "清炒西兰花", "category": "素菜", "difficulty": "简单"}
        ),
        Document(
            page_content="红烧肉肥而不腻",
            metadata={"dish_name": "红烧肉", "category": "荤菜", "difficulty": "困难"}
        ),
        Document(
            page_content="番茄炒蛋家家必备",
            metadata={"dish_name": "番茄炒蛋", "category": "素菜", "difficulty": "简单"}
        ),
    ]


@pytest.fixture
def module_with_mocks(monkeypatch, sample_chunks):
    """创建带有mock依赖的检索模块"""
    monkeypatch.setattr(
        "rag_modules.retrieval_optimization.BM25Retriever",
        FakeBM25Retriever,
    )
    
    vectorstore = FakeFAISS(sample_chunks)
    module = RetrievalOptimizationModule(vectorstore=vectorstore, chunks=sample_chunks)
    
    # 手动设置fake retrievers
    module.vector_retriever = FakeRetriever(sample_chunks[:3])
    module.bm25_retriever = FakeBM25Retriever(sample_chunks[1:], k=3)
    
    return module


class TestRetrievalOptimizationModule:
    """检索优化模块测试套件"""

    def test_initialization(self, monkeypatch, sample_chunks):
        """测试模块初始化"""
        monkeypatch.setattr(
            "rag_modules.retrieval_optimization.BM25Retriever",
            FakeBM25Retriever,
        )
        
        vectorstore = FakeFAISS(sample_chunks)
        module = RetrievalOptimizationModule(vectorstore, sample_chunks)
        
        assert module.vectorstore is vectorstore
        assert module.chunks == sample_chunks
        assert hasattr(module, "vector_retriever")
        assert hasattr(module, "bm25_retriever")

    def test_hybrid_search_basic(self, module_with_mocks):
        """测试基本的混合检索功能"""
        results = module_with_mocks.hybrid_search("川菜推荐", top_k=2)
        
        assert len(results) <= 2
        assert all(isinstance(doc, Document) for doc in results)

    def test_hybrid_search_returns_top_k(self, module_with_mocks):
        """测试混合检索返回正确数量的结果"""
        results = module_with_mocks.hybrid_search("家常菜", top_k=3)
        
        assert len(results) == 3

    def test_rrf_rerank_combines_results(self, module_with_mocks):
        """测试RRF重排序合并两个检索器的结果"""
        vector_docs = [
            Document(page_content="文档A"),
            Document(page_content="文档B"),
        ]
        bm25_docs = [
            Document(page_content="文档B"),
            Document(page_content="文档C"),
        ]
        
        reranked = module_with_mocks._rrf_rerank(vector_docs, bm25_docs)
        
        # 应该去重并合并结果
        assert len(reranked) <= 3
        
        # 检查RRF分数是否被添加
        for doc in reranked:
            assert "rrf_score" in doc.metadata

    def test_rrf_rerank_assigns_scores(self, module_with_mocks):
        """测试RRF算法正确分配分数"""
        doc1 = Document(page_content="相同文档")
        doc2 = Document(page_content="不同文档")
        
        # 相同文档在两个列表中都出现
        reranked = module_with_mocks._rrf_rerank([doc1], [doc1, doc2])
        
        # doc1应该获得更高的分数（因为出现在两个检索器的结果中）
        scores = [doc.metadata["rrf_score"] for doc in reranked]
        assert max(scores) > min(scores)

    def test_metadata_filtered_search_by_category(self, module_with_mocks):
        """测试按分类过滤检索结果"""
        results = module_with_mocks.metadata_filtered_search(
            query="推荐菜品",
            filters={"category": "素菜"},
            top_k=2
        )
        
        # 所有结果都应该是素菜
        for doc in results:
            assert doc.metadata.get("category") == "素菜"

    def test_metadata_filtered_search_by_difficulty(self, module_with_mocks):
        """测试按难度过滤检索结果"""
        results = module_with_mocks.metadata_filtered_search(
            query="简单的菜",
            filters={"difficulty": "简单"},
            top_k=5
        )
        
        for doc in results:
            assert doc.metadata.get("difficulty") == "简单"

    def test_metadata_filtered_search_with_multiple_filters(self, module_with_mocks):
        """测试多个过滤条件同时生效"""
        results = module_with_mocks.metadata_filtered_search(
            query="菜品",
            filters={"category": "荤菜", "difficulty": "中等"},
            top_k=5
        )
        
        for doc in results:
            assert doc.metadata.get("category") == "荤菜"
            assert doc.metadata.get("difficulty") == "中等"

    def test_metadata_filtered_search_with_list_values(self, module_with_mocks):
        """测试过滤器值为列表的情况"""
        results = module_with_mocks.metadata_filtered_search(
            query="菜品",
            filters={"difficulty": ["简单", "中等"]},
            top_k=5
        )
        
        for doc in results:
            assert doc.metadata.get("difficulty") in ["简单", "中等"]

    def test_metadata_filtered_search_returns_max_top_k(self, module_with_mocks):
        """测试过滤结果不超过top_k限制"""
        results = module_with_mocks.metadata_filtered_search(
            query="任意查询",
            filters={"category": "素菜"},
            top_k=1
        )
        
        assert len(results) <= 1

    def test_rrf_rerank_with_empty_lists(self, module_with_mocks):
        """测试空列表的RRF重排序"""
        reranked = module_with_mocks._rrf_rerank([], [])
        
        assert len(reranked) == 0

    def test_rrf_rerank_with_one_empty_list(self, module_with_mocks):
        """测试一个空列表的RRF重排序"""
        docs = [Document(page_content="测试文档")]
        
        reranked = module_with_mocks._rrf_rerank(docs, [])
        
        assert len(reranked) == 1
        assert "rrf_score" in reranked[0].metadata

    def test_rrf_score_calculation_formula(self, module_with_mocks):
        """测试RRF分数计算公式的正确性"""
        # RRF(d) = sum(1 / (k + rank(d)))
        # 使用默认k=60
        doc = Document(page_content="测试")
        
        # 文档在第0位
        reranked = module_with_mocks._rrf_rerank([doc], [], k=60)
        expected_score = 1.0 / (60 + 0 + 1)  # 1/61
        
        assert abs(reranked[0].metadata["rrf_score"] - expected_score) < 0.0001
