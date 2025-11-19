"""
生成集成模块的单元测试
重点验证：LLM初始化约束、上下文构建、列表回答逻辑
"""

import os
from pathlib import Path

import pytest
from langchain_core.documents import Document

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_modules.generation_integration import GenerationIntegrationModule


def make_module_without_llm():
    """创建跳过LLM初始化的模块实例"""
    module = GenerationIntegrationModule.__new__(GenerationIntegrationModule)
    module.model_name = "fake-model"
    module.temperature = 0.1
    module.max_tokens = 256
    module.llm = None
    return module


def test_setup_llm_requires_api_key(monkeypatch):
    """没有配置API key时应该抛出异常"""
    monkeypatch.delenv("MOONSHOT_API_KEY", raising=False)

    with pytest.raises(ValueError):
        GenerationIntegrationModule(model_name="test-model")


def test_build_context_with_documents():
    module = make_module_without_llm()
    docs = [
        Document(
            page_content="内容1",
            metadata={"dish_name": "菜品1", "category": "素菜", "difficulty": "简单"}
        ),
        Document(
            page_content="内容2",
            metadata={"dish_name": "菜品2", "category": "荤菜", "difficulty": "中等"}
        ),
    ]

    context = module._build_context(docs, max_length=1000)

    assert "菜品1" in context
    assert "菜品2" in context
    assert "素菜" in context
    assert "荤菜" in context
    assert context.count("=") >= 50  # 分隔符


def test_build_context_empty_docs():
    module = make_module_without_llm()

    context = module._build_context([])

    assert context == "暂无相关食谱信息。"


def test_build_context_respects_max_length():
    module = make_module_without_llm()
    long_text = "内容" * 500
    docs = [
        Document(page_content=long_text, metadata={"dish_name": "超长菜谱"}),
        Document(page_content="额外内容", metadata={"dish_name": "第二个菜"}),
    ]

    context = module._build_context(docs, max_length=100)

    # 第二个文档应该被截断
    assert "第二个菜" not in context


def test_generate_list_answer_returns_formatted_result():
    module = make_module_without_llm()
    docs = [
        Document(metadata={"dish_name": "菜1"}, page_content=""),
        Document(metadata={"dish_name": "菜2"}, page_content=""),
        Document(metadata={"dish_name": "菜3"}, page_content=""),
    ]

    answer = module.generate_list_answer("推荐菜", docs)

    assert "1." in answer
    assert "菜1" in answer
    assert "菜2" in answer


def test_generate_list_answer_handles_single_item():
    module = make_module_without_llm()
    docs = [Document(metadata={"dish_name": "唯一菜品"}, page_content="")]

    answer = module.generate_list_answer("推荐", docs)

    assert "唯一菜品" in answer


def test_generate_list_answer_handles_many_items():
    module = make_module_without_llm()
    docs = [Document(metadata={"dish_name": f"菜{i}"}, page_content="") for i in range(1, 6)]

    answer = module.generate_list_answer("推荐多个", docs)

    assert "还有其他" in answer
    assert answer.count("菜") >= 3


def test_generate_list_answer_no_docs():
    module = make_module_without_llm()

    answer = module.generate_list_answer("推荐", [])

    assert "抱歉" in answer
