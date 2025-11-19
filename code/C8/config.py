"""
RAG系统配置文件

支持两种配置方式：
1. 环境变量：通过.env文件或系统环境变量配置
2. 直接传递：通过RAGConfig类直接创建配置对象

环境变量优先级：环境变量 > 默认值

示例：
    from config import RAGConfig
    
    # 方式1：使用默认配置
    config = DEFAULT_CONFIG
    
    # 方式2：从环境变量自动加载
    config = RAGConfig.from_env()
    
    # 方式3：从字典加载
    config = RAGConfig.from_dict({
        'data_path': '../../data/C8/cook',
        'llm_model': 'kimi-k2-0711-preview'
    })
"""

import os
import logging
from dataclasses import dataclass
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class RAGConfig:
    """RAG系统配置类"""

    # 路径配置
    data_path: str = "../../data/C8/cook"
    index_save_path: str = "./vector_index"
    log_file: Optional[str] = None

    # 模型配置
    embedding_model: str = "BAAI/bge-small-zh-v1.5"
    llm_model: str = "kimi-k2-0711-preview"

    # 检索配置
    top_k: int = 3

    # 生成配置
    temperature: float = 0.1
    max_tokens: int = 2048

    # 日志配置
    log_level: str = "INFO"

    # 缓存配置（可选）
    cache_enabled: bool = False
    cache_type: str = "memory"  # memory 或 redis
    cache_ttl: int = 3600

    # Redis配置（当cache_type='redis'时使用）
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0

    # 调试模式
    debug: bool = False

    def __post_init__(self):
        """初始化后的处理"""
        self._validate_config()
    
    def _validate_config(self):
        """验证配置的有效性"""
        # 检查数据路径
        data_path_obj = Path(self.data_path)
        if not data_path_obj.exists():
            logger.warning(f"数据路径不存在: {self.data_path}")
        
        # 检查日志级别
        valid_levels = {'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'}
        if self.log_level.upper() not in valid_levels:
            logger.warning(f"无效的日志级别 {self.log_level}，使用默认值 INFO")
            self.log_level = "INFO"
        
        # 检查温度参数范围
        if not 0.0 <= self.temperature <= 2.0:
            logger.warning(f"温度参数 {self.temperature} 超出范围 [0.0, 2.0]，调整为 0.1")
            self.temperature = 0.1
        
        # 检查top_k范围
        if self.top_k < 1:
            logger.warning(f"top_k {self.top_k} 不能小于1，调整为3")
            self.top_k = 3
        
        # 检查max_tokens范围
        if self.max_tokens < 100:
            logger.warning(f"max_tokens {self.max_tokens} 太小，调整为2048")
            self.max_tokens = 2048
        
        # 检查缓存配置
        if self.cache_enabled and self.cache_type not in {'memory', 'redis'}:
            logger.warning(f"无效的缓存类型 {self.cache_type}，使用默认值 memory")
            self.cache_type = "memory"
    
    @classmethod
    def from_env(cls) -> 'RAGConfig':
        """
        从环境变量加载配置
        
        Returns:
            RAGConfig: 从环境变量加载的配置对象
        """
        # 加载.env文件
        try:
            from dotenv import load_dotenv
            load_dotenv()
        except ImportError:
            logger.debug("dotenv库未安装，跳过.env文件加载")
        
        # 获取环境变量，使用默认值
        config = cls(
            # 路径配置
            data_path=os.getenv('DATA_PATH', '../../data/C8/cook'),
            index_save_path=os.getenv('INDEX_SAVE_PATH', './vector_index'),
            log_file=os.getenv('LOG_FILE'),
            
            # 模型配置
            embedding_model=os.getenv('EMBEDDING_MODEL', 'BAAI/bge-small-zh-v1.5'),
            llm_model=os.getenv('LLM_MODEL', 'kimi-k2-0711-preview'),
            
            # 检索配置
            top_k=int(os.getenv('TOP_K', '3')),
            
            # 生成配置
            temperature=float(os.getenv('TEMPERATURE', '0.1')),
            max_tokens=int(os.getenv('MAX_TOKENS', '2048')),
            
            # 日志配置
            log_level=os.getenv('LOG_LEVEL', 'INFO'),
            
            # 缓存配置
            cache_enabled=os.getenv('CACHE_ENABLED', 'false').lower() == 'true',
            cache_type=os.getenv('CACHE_TYPE', 'memory'),
            cache_ttl=int(os.getenv('CACHE_TTL', '3600')),
            
            # Redis配置
            redis_host=os.getenv('REDIS_HOST', 'localhost'),
            redis_port=int(os.getenv('REDIS_PORT', '6379')),
            redis_db=int(os.getenv('REDIS_DB', '0')),
            
            # 调试模式
            debug=os.getenv('DEBUG', 'false').lower() == 'true'
        )
        
        logger.debug(f"从环境变量加载配置: {config.to_dict()}")
        return config
    
    @classmethod
    def from_dict(cls, config_dict: Dict[str, Any]) -> 'RAGConfig':
        """
        从字典创建配置对象
        
        Args:
            config_dict: 配置字典
        
        Returns:
            RAGConfig: 创建的配置对象
        """
        # 筛选有效的字段
        valid_fields = {f.name for f in cls.__dataclass_fields__.values()}
        filtered_dict = {k: v for k, v in config_dict.items() if k in valid_fields}
        
        return cls(**filtered_dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典
        
        Returns:
            Dict[str, Any]: 配置字典
        """
        return {
            # 路径配置
            'data_path': self.data_path,
            'index_save_path': self.index_save_path,
            'log_file': self.log_file,
            
            # 模型配置
            'embedding_model': self.embedding_model,
            'llm_model': self.llm_model,
            
            # 检索配置
            'top_k': self.top_k,
            
            # 生成配置
            'temperature': self.temperature,
            'max_tokens': self.max_tokens,
            
            # 日志配置
            'log_level': self.log_level,
            
            # 缓存配置
            'cache_enabled': self.cache_enabled,
            'cache_type': self.cache_type,
            'cache_ttl': self.cache_ttl,
            
            # Redis配置
            'redis_host': self.redis_host,
            'redis_port': self.redis_port,
            'redis_db': self.redis_db,
            
            # 调试模式
            'debug': self.debug
        }
    
    def validate_api_keys(self):
        """
        验证必要的API密钥是否已设置
        
        Raises:
            ValueError: 如果缺少必要的API密钥
        """
        if not os.getenv('MOONSHOT_API_KEY'):
            raise ValueError("缺少必要的环境变量: MOONSHOT_API_KEY")
    
    def __repr__(self) -> str:
        """配置对象的字符串表示"""
        return (
            f"RAGConfig("
            f"embedding_model={self.embedding_model}, "
            f"llm_model={self.llm_model}, "
            f"data_path={self.data_path}, "
            f"log_level={self.log_level}"
            f")"
        )


# 默认配置实例（从环境变量加载）
try:
    DEFAULT_CONFIG = RAGConfig.from_env()
except Exception as e:
    logger.debug(f"从环境变量加载配置失败: {e}，使用默认配置")
    DEFAULT_CONFIG = RAGConfig()
