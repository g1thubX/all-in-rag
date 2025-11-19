"""
数据准备模块的单元测试
测试覆盖：文档加载、元数据增强、分块逻辑、过滤功能
"""

import pytest
from pathlib import Path
from langchain_core.documents import Document

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag_modules.data_preparation import DataPreparationModule


class TestDataPreparationModule:
    """测试数据准备模块的核心功能"""

    def test_initialization(self, markdown_recipe_dir):
        """测试模块初始化"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        assert module.data_path == str(markdown_recipe_dir)
        assert module.documents == []
        assert module.chunks == []
        assert module.parent_child_map == {}

    def test_load_documents_success(self, markdown_recipe_dir):
        """测试成功加载文档"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        docs = module.load_documents()

        # 应该加载两个食谱文件
        assert len(docs) == 2
        
        # 验证文档内容
        dish_names = {doc.metadata.get("dish_name") for doc in docs}
        assert "garlic_spinach" in dish_names
        assert "red_braised_pork" in dish_names

        # 验证parent_id存在
        for doc in docs:
            assert "parent_id" in doc.metadata
            assert "doc_type" in doc.metadata
            assert doc.metadata["doc_type"] == "parent"

    def test_load_documents_empty_dir(self, tmp_path):
        """测试从空目录加载文档"""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        
        module = DataPreparationModule(data_path=str(empty_dir))
        docs = module.load_documents()
        
        assert len(docs) == 0

    def test_enhance_metadata_category(self, markdown_recipe_dir):
        """测试元数据增强 - 分类提取"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()

        # 检查分类是否正确提取
        categories = {doc.metadata["category"] for doc in module.documents}
        assert "素菜" in categories
        assert "荤菜" in categories

    def test_enhance_metadata_difficulty(self, markdown_recipe_dir):
        """测试元数据增强 - 难度提取"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()

        # 验证难度星级解析
        difficulties = {doc.metadata["difficulty"] for doc in module.documents}
        assert "非常困难" in difficulties  # 5星
        assert "中等" in difficulties      # 3星

    def test_chunk_documents_basic(self, markdown_recipe_dir):
        """测试基本的文档分块功能"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()
        chunks = module.chunk_documents()

        # 应该生成多个子块
        assert len(chunks) > 0
        
        # 验证每个chunk都有必要的元数据
        for chunk in chunks:
            assert "chunk_id" in chunk.metadata
            assert "parent_id" in chunk.metadata
            assert "doc_type" in chunk.metadata
            assert chunk.metadata["doc_type"] == "child"

    def test_chunk_documents_parent_child_mapping(self, markdown_recipe_dir):
        """测试父子文档映射关系"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()
        module.chunk_documents()

        # 验证映射关系
        assert len(module.parent_child_map) > 0
        
        # 每个子块ID都应该映射到一个父文档ID
        for child_id, parent_id in module.parent_child_map.items():
            assert isinstance(child_id, str)
            assert isinstance(parent_id, str)
            assert parent_id in {doc.metadata["parent_id"] for doc in module.documents}

    def test_filter_documents_by_category(self, markdown_recipe_dir):
        """测试按分类过滤文档"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()

        veggie_docs = module.filter_documents_by_category("素菜")
        assert len(veggie_docs) == 1
        assert veggie_docs[0].metadata["dish_name"] == "garlic_spinach"

    def test_filter_documents_by_difficulty(self, markdown_recipe_dir):
        """测试按难度过滤文档"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()

        easy_docs = module.filter_documents_by_difficulty("中等")
        assert len(easy_docs) == 1

    def test_get_statistics(self, markdown_recipe_dir):
        """测试统计信息生成"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()
        module.chunk_documents()

        stats = module.get_statistics()

        assert "total_documents" in stats
        assert "total_chunks" in stats
        assert "categories" in stats
        assert "difficulties" in stats
        assert stats["total_documents"] == 2
        assert stats["total_chunks"] > 0

    def test_get_parent_documents(self, sample_documents):
        """测试从子块获取父文档"""
        # 创建模拟的父子结构
        module = DataPreparationModule(data_path="dummy_path")
        
        # 设置父文档
        parent_doc = Document(
            page_content="# 完整食谱内容",
            metadata={"parent_id": "parent_123", "dish_name": "测试菜品", "doc_type": "parent"}
        )
        module.documents = [parent_doc]
        
        # 创建子块
        child_chunk = Document(
            page_content="## 制作步骤",
            metadata={"parent_id": "parent_123", "chunk_id": "child_456", "doc_type": "child"}
        )
        
        # 调用方法
        parents = module.get_parent_documents([child_chunk])
        
        assert len(parents) == 1
        assert parents[0].metadata["parent_id"] == "parent_123"

    def test_get_parent_documents_deduplication(self):
        """测试父文档去重功能"""
        module = DataPreparationModule(data_path="dummy_path")
        
        # 设置父文档
        parent_doc = Document(
            page_content="# 完整食谱",
            metadata={"parent_id": "parent_123", "dish_name": "测试菜品"}
        )
        module.documents = [parent_doc]
        
        # 创建多个指向同一父文档的子块
        child_chunks = [
            Document(page_content="块1", metadata={"parent_id": "parent_123"}),
            Document(page_content="块2", metadata={"parent_id": "parent_123"}),
            Document(page_content="块3", metadata={"parent_id": "parent_123"}),
        ]
        
        parents = module.get_parent_documents(child_chunks)
        
        # 应该只返回一个父文档（去重）
        assert len(parents) == 1

    def test_get_supported_categories(self):
        """测试获取支持的分类标签"""
        categories = DataPreparationModule.get_supported_categories()
        
        assert isinstance(categories, list)
        assert len(categories) > 0
        assert "荤菜" in categories
        assert "素菜" in categories

    def test_get_supported_difficulties(self):
        """测试获取支持的难度标签"""
        difficulties = DataPreparationModule.get_supported_difficulties()
        
        assert isinstance(difficulties, list)
        assert len(difficulties) == 5
        assert "非常简单" in difficulties
        assert "非常困难" in difficulties

    def test_chunk_documents_without_load(self):
        """测试未加载文档时分块应该抛出异常"""
        module = DataPreparationModule(data_path="dummy_path")
        
        with pytest.raises(ValueError, match="请先加载文档"):
            module.chunk_documents()

    def test_export_metadata(self, markdown_recipe_dir, tmp_path):
        """测试元数据导出功能"""
        module = DataPreparationModule(data_path=str(markdown_recipe_dir))
        module.load_documents()

        output_file = tmp_path / "metadata.json"
        module.export_metadata(str(output_file))

        # 验证文件已创建
        assert output_file.exists()
        
        # 验证JSON格式
        import json
        with open(output_file, "r", encoding="utf-8") as f:
            metadata = json.load(f)
        
        assert isinstance(metadata, list)
        assert len(metadata) == 2

    def test_markdown_header_split_preserves_structure(self, tmp_path):
        """测试Markdown分割器保留标题结构"""
        # 创建包含清晰标题结构的测试文件
        recipe_dir = tmp_path / "recipes"
        recipe_dir.mkdir()
        
        structured_md = recipe_dir / "test_recipe.md"
        structured_md.write_text(
            """# 测试菜品

## 必备原料
食材1
食材2

## 制作步骤
步骤1
步骤2

### 简易版本
简化步骤

### 复杂版本
详细步骤
""",
            encoding="utf-8",
        )
        
        module = DataPreparationModule(data_path=str(recipe_dir))
        module.load_documents()
        chunks = module.chunk_documents()
        
        # 应该根据标题结构分成多个块
        assert len(chunks) >= 3
        
        # 验证块中保留了标题信息
        chunk_contents = "".join([chunk.page_content for chunk in chunks])
        assert "必备原料" in chunk_contents
        assert "制作步骤" in chunk_contents
