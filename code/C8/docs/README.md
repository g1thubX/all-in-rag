# C8 Project Documentation

本目录包含 C8 Recipe RAG System 的完整文档。

## 📚 文档导航

### 核心文档

- **[CONFIG.md](./CONFIG.md)** - 环境配置完全指南
  - 详解所有环境变量
  - 多环境配置方案
  - 最佳实践和故障排查

### 快速参考

**快速开始配置**:
```bash
cp ../.env.example ../.env
# 编辑.env，填入MOONSHOT_API_KEY
python ../main.py
```

**配置验证**:
```bash
python -c "from config import DEFAULT_CONFIG; print(DEFAULT_CONFIG)"
```

## 🔧 配置方式速查

| 方式 | 复杂度 | 适用场景 |
|-----|--------|---------|
| .env文件 | ⭐ | 本地开发（推荐） |
| 系统环境变量 | ⭐⭐ | CI/CD、Docker |
| 代码中配置 | ⭐⭐ | 测试、动态配置 |
| 秘钥管理系统 | ⭐⭐⭐ | 生产环境 |

## 📖 详细文档

完整的配置文档请查看 [CONFIG.md](./CONFIG.md)

### 常见场景

**本地开发**:
```bash
cd code/C8
cp .env.example .env
# 编辑.env，设置MOONSHOT_API_KEY
python main.py
```

**容器部署**:
```bash
docker run -e MOONSHOT_API_KEY=sk-xxxxx my_rag_app
```

**自动化配置**:
```python
from config import RAGConfig
config = RAGConfig.from_env()
```

## ✅ 配置检查清单

- [ ] 复制 `.env.example` 到 `.env`
- [ ] 设置 `MOONSHOT_API_KEY`
- [ ] 验证 `DATA_PATH` 指向正确的数据文件夹
- [ ] 检查 `EMBEDDING_MODEL` 和 `LLM_MODEL`
- [ ] 调整 `TEMPERATURE` 和 `MAX_TOKENS` 参数
- [ ] 运行 `python main.py` 测试系统

## 🆘 需要帮助？

1. 查看 [CONFIG.md](./CONFIG.md) 的"故障排查"部分
2. 检查日志输出以获得详细错误信息
3. 确保所有依赖已正确安装

---

**关联文件**:
- `config.py` - 配置类实现
- `.env.example` - 环境变量模板
- `main.py` - 主程序入口
