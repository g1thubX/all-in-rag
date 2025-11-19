import os
from pathlib import Path

import pytest
from langchain_core.documents import Document


@pytest.fixture
def markdown_recipe_dir(tmp_path: Path) -> Path:
    """创建包含示例Markdown食谱的临时目录。"""
    root = tmp_path / "data"
    (root / "vegetable_dish").mkdir(parents=True)
    (root / "meat_dish").mkdir(parents=True)

    veggie_md = root / "vegetable_dish" / "garlic_spinach.md"
    veggie_md.write_text(
        """# 蒜蓉菠菜\n\n## 必备原料\n菠菜 300g\n\n## 制作步骤\n1. 焯水\n2. 快速翻炒\n\n★★★★★""",
        encoding="utf-8",
    )

    meat_md = root / "meat_dish" / "red_braised_pork.md"
    meat_md.write_text(
        """# 红烧肉\n\n## 必备原料\n五花肉 500g\n\n## 制作步骤\n1. 焯水\n2. 炖煮\n\n★★★""",
        encoding="utf-8",
    )

    return root


@pytest.fixture
def sample_documents() -> list[Document]:
    """提供一组简化的文档对象。"""
    return [
        Document(
            page_content="# 宫保鸡丁\n## 步骤\n切丁 -> 炒制",
            metadata={"dish_name": "宫保鸡丁", "category": "荤菜", "difficulty": "中等"},
        ),
        Document(
            page_content="# 清炒西兰花\n## 步骤\n焯水 -> 快炒",
            metadata={"dish_name": "清炒西兰花", "category": "素菜", "difficulty": "简单"},
        ),
    ]
