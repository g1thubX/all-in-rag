# C8 Recipe RAG System - 配置文档

## 目录
1. [快速开始](#快速开始)
2. [环境变量详解](#环境变量详解)
3. [配置方法](#配置方法)
4. [最佳实践](#最佳实践)
5. [故障排查](#故障排查)
6. [多环境配置](#多环境配置)

## 快速开始

### 1. 复制配置文件
```bash
cd /path/to/code/C8
cp .env.example .env
```

### 2. 填入必要的配置
最少需要填入以下项目：
```bash
# 必需 - 从 https://platform.moonshot.cn 获取
MOONSHOT_API_KEY=your_actual_api_key_here
```

### 3. 验证配置
```bash
python -c "from config import DEFAULT_CONFIG; print(DEFAULT_CONFIG)"
```

## 环境变量详解

### 核心配置（必需）

#### `MOONSHOT_API_KEY`
- **说明**: Moonshot LLM API密钥
- **获取方式**: 访问 https://platform.moonshot.cn，登录后在账户设置中生成
- **示例**: `MOONSHOT_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxx`
- **默认值**: 无（必须设置）

### 模型配置

#### `EMBEDDING_MODEL`
- **说明**: 文本嵌入模型
- **支持的模型**:
  - `BAAI/bge-small-zh-v1.5` (384维，推荐用于小规模应用) **[默认]**
  - `BAAI/bge-base-zh-v1.5` (768维，平衡性能和质量)
  - `BAAI/bge-large-zh-v1.5` (1024维，最高质量但更慢)
- **推荐**: 从small开始，根据需要升级
- **示例**: `EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5`

#### `LLM_MODEL`
- **说明**: 大语言模型
- **支持的模型**:
  - `kimi-k2-0711-preview` (快速响应) **[默认]**
  - `kimi-k2-1024-preview` (上下文更长)
- **示例**: `LLM_MODEL=kimi-k2-0711-preview`

### 路径配置

#### `DATA_PATH`
- **说明**: 食谱数据文件夹路径
- **默认值**: `../../data/C8/cook`
- **支持**: 相对路径或绝对路径
- **示例**: 
  - `DATA_PATH=../../data/C8/cook` (相对路径)
  - `DATA_PATH=/home/user/data/recipes` (绝对路径)

#### `INDEX_SAVE_PATH`
- **说明**: 向量索引保存路径
- **默认值**: `./vector_index`
- **说明**: 指定存储构建的FAISS索引的目录
- **示例**: `INDEX_SAVE_PATH=./vector_index`

#### `LOG_FILE` (可选)
- **说明**: 日志文件保存路径
- **默认值**: 无（仅输出到控制台）
- **示例**: `LOG_FILE=rag_system.log`

### 生成配置

#### `TEMPERATURE`
- **说明**: 生成的随机性程度
- **范围**: 0.0 - 2.0
  - `0.0`: 完全确定性，同一查询总是得到相同答案
  - `0.5-1.0`: 推荐范围，平衡质量和多样性
  - `1.5-2.0`: 高度随机，可能不相关
- **默认值**: `0.1`
- **推荐**: 对于烹饪建议，使用较低的温度（0.1-0.3）
- **示例**: `TEMPERATURE=0.1`

#### `MAX_TOKENS`
- **说明**: 生成回答的最大长度
- **范围**: 100 - 32000
- **默认值**: `2048`
- **推荐**: 
  - 快速应用: 512-1024
  - 详细答案: 2048-4096
  - 完整教程: 4096+
- **示例**: `MAX_TOKENS=2048`

### 检索配置

#### `TOP_K`
- **说明**: 单次检索返回的最大结果数
- **默认值**: `3`
- **范围**: 1 - 20
- **推荐**: 
  - 快速模式: 1-3
  - 平衡模式: 3-5
  - 详细模式: 5-10
- **示例**: `TOP_K=3`

### 日志配置

#### `LOG_LEVEL`
- **说明**: 日志输出级别
- **可选值**:
  - `DEBUG`: 最详细，包含所有调试信息
  - `INFO`: 普通日志，推荐用于生产 **[默认]**
  - `WARNING`: 仅警告和错误
  - `ERROR`: 仅错误
  - `CRITICAL`: 仅严重错误
- **示例**: `LOG_LEVEL=INFO`

### 高级配置（可选）

#### 缓存配置

##### `CACHE_ENABLED`
- **说明**: 是否启用缓存机制
- **默认值**: `false`
- **示例**: `CACHE_ENABLED=true`

##### `CACHE_TYPE`
- **说明**: 缓存类型
- **可选值**: `memory` (内存) 或 `redis` (Redis)
- **默认值**: `memory`
- **示例**: `CACHE_TYPE=redis`

##### `CACHE_TTL`
- **说明**: 缓存过期时间（秒）
- **默认值**: `3600` (1小时)
- **示例**: `CACHE_TTL=7200` (2小时)

#### Redis配置（当`CACHE_TYPE=redis`时）

##### `REDIS_HOST`
- **说明**: Redis服务器地址
- **默认值**: `localhost`
- **示例**: `REDIS_HOST=127.0.0.1`

##### `REDIS_PORT`
- **说明**: Redis服务器端口
- **默认值**: `6379`
- **示例**: `REDIS_PORT=6379`

##### `REDIS_DB`
- **说明**: Redis数据库编号
- **默认值**: `0`
- **示例**: `REDIS_DB=0`

#### 调试模式

##### `DEBUG`
- **说明**: 是否启用调试模式
- **默认值**: `false`
- **效果**:
  - 启用详细日志输出
  - 捕获更多性能指标
  - 保存中间结果用于分析
- **示例**: `DEBUG=true`

## 配置方法

### 方法1: 使用环境变量文件（推荐）

这是最安全、最灵活的方法。

```bash
# 1. 创建.env文件
cp .env.example .env

# 2. 编辑.env文件
vim .env

# 3. 在Python代码中自动加载
from config import DEFAULT_CONFIG
print(DEFAULT_CONFIG)
```

**优点**:
- 安全: 敏感信息不会提交到版本控制
- 灵活: 轻松切换不同环境
- 标准: 遵循12-factor app原则

### 方法2: 从环境变量加载

```bash
export MOONSHOT_API_KEY="sk-xxxxx"
export EMBEDDING_MODEL="BAAI/bge-small-zh-v1.5"
export LLM_MODEL="kimi-k2-0711-preview"

python main.py
```

### 方法3: 程序中动态创建配置

```python
from config import RAGConfig

# 从字典创建
config = RAGConfig.from_dict({
    'embedding_model': 'BAAI/bge-large-zh-v1.5',
    'temperature': 0.05,
    'top_k': 5
})

# 创建系统
system = RecipeRAGSystem(config)
```

### 方法4: Docker环境

```bash
# 方式1: 使用.env文件
docker run -v $(pwd)/.env:/app/.env my_rag_app

# 方式2: 使用环境变量
docker run \
  -e MOONSHOT_API_KEY="sk-xxxxx" \
  -e EMBEDDING_MODEL="BAAI/bge-small-zh-v1.5" \
  my_rag_app

# 方式3: 使用docker-compose
docker-compose up
```

## 最佳实践

### 1. 本地开发环境

```bash
# .env.local (不提交到Git)
MOONSHOT_API_KEY=sk-dev-xxxxx
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5
LOG_LEVEL=DEBUG
DEBUG=true
```

```bash
# 在代码中
import os
from dotenv import load_dotenv

if os.path.exists('.env.local'):
    load_dotenv('.env.local')
else:
    load_dotenv('.env')
```

### 2. 测试环境

```bash
# .env.test
MOONSHOT_API_KEY=sk-test-xxxxx
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5
DATA_PATH=./test_data
INDEX_SAVE_PATH=./test_index
LOG_LEVEL=WARNING
TOP_K=1
```

### 3. 生产环境

```bash
# 使用系统环境变量或密钥管理系统
# 不要使用.env文件

# 建议配置
MOONSHOT_API_KEY=$(aws secretsmanager get-secret-value --secret-id moonshot/api-key)
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5  # 最高质量
LLM_MODEL=kimi-k2-1024-preview  # 更长的上下文
TEMPERATURE=0.1  # 低温度，确定性
MAX_TOKENS=1024  # 平衡质量和速度
CACHE_ENABLED=true  # 启用缓存
CACHE_TYPE=redis  # 使用Redis分布式缓存
LOG_LEVEL=WARNING  # 仅记录重要信息
DEBUG=false
```

### 4. 性能调优

**快速模式**（适合演示）：
```bash
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5
TOP_K=1
MAX_TOKENS=512
TEMPERATURE=0.1
```

**平衡模式**（推荐）：
```bash
EMBEDDING_MODEL=BAAI/bge-base-zh-v1.5
TOP_K=3
MAX_TOKENS=1024
TEMPERATURE=0.1
```

**高质量模式**（深度研究）：
```bash
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5
TOP_K=5
MAX_TOKENS=2048
TEMPERATURE=0.2
```

## 故障排查

### 问题1: "MOONSHOT_API_KEY未设置"

```
ValueError: 缺少必要的环境变量: MOONSHOT_API_KEY
```

**解决方案**:
1. 检查.env文件是否存在
2. 确认MOONSHOT_API_KEY已正确设置
3. 重新加载环境变量: `source .env`

### 问题2: "数据路径不存在"

```
FileNotFoundError: 数据路径不存在: ../../data/C8/cook
```

**解决方案**:
1. 检查DATA_PATH配置是否正确
2. 使用绝对路径替代相对路径
3. 确保数据文件夹存在

### 问题3: 配置值在代码中不生效

**原因**: 
- .env文件未被加载
- 环境变量被系统变量覆盖

**解决方案**:
```python
from config import RAGConfig

# 清除缓存的DEFAULT_CONFIG
from config import RAGConfig
config = RAGConfig.from_env()  # 重新加载
```

### 问题4: 性能缓慢

**检查清单**:
1. EMBEDDING_MODEL是否设置为small（推荐）
2. TOP_K是否设置过高（建议≤3）
3. CACHE_ENABLED是否启用
4. 硬件资源是否充足

## 多环境配置

### Makefile自动化

```makefile
.PHONY: env-dev env-prod env-test

env-dev:
	cp .env.example .env
	sed -i 's/MOONSHOT_API_KEY=.*/MOONSHOT_API_KEY=sk-dev-xxxxx/' .env
	sed -i 's/LOG_LEVEL=.*/LOG_LEVEL=DEBUG/' .env

env-prod:
	@echo "使用系统环境变量，不创建.env文件"

env-test:
	cp .env.example .env.test
	sed -i 's/MOONSHOT_API_KEY=.*/MOONSHOT_API_KEY=sk-test-xxxxx/' .env.test
	sed -i 's/DATA_PATH=.*/DATA_PATH=.\/test_data/' .env.test

run-dev:
	source .env && python main.py

run-prod:
	python main.py

run-test:
	source .env.test && pytest
```

### Python环境加载器

```python
import os
from pathlib import Path
from config import RAGConfig

class EnvironmentManager:
    """环境管理器"""
    
    @staticmethod
    def load_environment(env_name: str = 'development'):
        """加载指定环境的配置"""
        env_file = f'.env.{env_name}'
        
        if Path(env_file).exists():
            from dotenv import load_dotenv
            load_dotenv(env_file)
        
        return RAGConfig.from_env()

# 使用
if __name__ == '__main__':
    env = os.getenv('ENVIRONMENT', 'development')
    config = EnvironmentManager.load_environment(env)
    print(f"已加载 {env} 环境配置: {config}")
```

## 参考资源

- [12-Factor App - Configuration](https://12factor.net/config)
- [python-dotenv 文档](https://python-dotenv.readthedocs.io/)
- [Moonshot API文档](https://platform.moonshot.cn/docs)
- [BAAI BGE模型](https://huggingface.co/BAAI/bge-small-zh-v1.5)

---

**最后更新**: 2024年
**维护者**: CTO智能决策系统
