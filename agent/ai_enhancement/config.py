"""
Configuration management for AI Enhancement module
"""

import os
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
import json
import logging

from .types import OptimizationConfig, ContextAwarenessConfig

logger = logging.getLogger(__name__)


@dataclass
class AIEnhancementConfig:
    """AI增强模块总配置"""
    # 功能开关
    enable_prompt_optimization: bool = True
    enable_context_awareness: bool = True
    
    # 子模块配置
    optimization_config: OptimizationConfig = None
    context_awareness_config: ContextAwarenessConfig = None
    
    # 性能配置
    max_processing_time_ms: int = 5000
    enable_caching: bool = True
    cache_ttl_seconds: int = 3600
    
    # 日志配置
    log_level: str = "INFO"
    enable_performance_logging: bool = True
    enable_debug_logging: bool = False
    
    def __post_init__(self):
        if self.optimization_config is None:
            self.optimization_config = OptimizationConfig()
        if self.context_awareness_config is None:
            self.context_awareness_config = ContextAwarenessConfig()


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: Optional[str] = None):
        self.config_file = config_file or "ai_enhancement_config.json"
        self._config: Optional[AIEnhancementConfig] = None
        self._load_config()

    def _load_config(self):
        """加载配置"""
        try:
            # 尝试从文件加载
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                self._config = self._dict_to_config(config_data)
                logger.info(f"Loaded configuration from {self.config_file}")
            else:
                # 使用默认配置
                self._config = AIEnhancementConfig()
                logger.info("Using default configuration")
                
            # 从环境变量覆盖配置
            self._load_from_env()
            
        except Exception as e:
            logger.error(f"Failed to load configuration: {e}")
            self._config = AIEnhancementConfig()

    def _load_from_env(self):
        """从环境变量加载配置"""
        env_mappings = {
            "AI_ENHANCEMENT_ENABLE_PROMPT_OPT": ("enable_prompt_optimization", bool),
            "AI_ENHANCEMENT_ENABLE_CONTEXT_AWARE": ("enable_context_awareness", bool),
            "AI_ENHANCEMENT_MAX_PROCESSING_TIME": ("max_processing_time_ms", int),
            "AI_ENHANCEMENT_ENABLE_CACHING": ("enable_caching", bool),
            "AI_ENHANCEMENT_CACHE_TTL": ("cache_ttl_seconds", int),
            "AI_ENHANCEMENT_LOG_LEVEL": ("log_level", str),
            "AI_ENHANCEMENT_ENABLE_PERF_LOG": ("enable_performance_logging", bool),
            "AI_ENHANCEMENT_ENABLE_DEBUG_LOG": ("enable_debug_logging", bool),
        }
        
        for env_key, (attr_name, attr_type) in env_mappings.items():
            env_value = os.getenv(env_key)
            if env_value is not None:
                try:
                    if attr_type == bool:
                        value = env_value.lower() in ('true', '1', 'yes', 'on')
                    elif attr_type == int:
                        value = int(env_value)
                    else:
                        value = env_value
                    
                    setattr(self._config, attr_name, value)
                    logger.debug(f"Override config {attr_name} = {value} from env {env_key}")
                except ValueError as e:
                    logger.warning(f"Invalid env value for {env_key}: {env_value}, error: {e}")

    def _dict_to_config(self, config_dict: Dict[str, Any]) -> AIEnhancementConfig:
        """将字典转换为配置对象"""
        # 处理嵌套的配置对象
        if "optimization_config" in config_dict:
            opt_config_dict = config_dict["optimization_config"]
            config_dict["optimization_config"] = OptimizationConfig(**opt_config_dict)
        
        if "context_awareness_config" in config_dict:
            ctx_config_dict = config_dict["context_awareness_config"]
            config_dict["context_awareness_config"] = ContextAwarenessConfig(**ctx_config_dict)
        
        return AIEnhancementConfig(**config_dict)

    def get_config(self) -> AIEnhancementConfig:
        """获取配置"""
        return self._config

    def save_config(self, config: Optional[AIEnhancementConfig] = None):
        """保存配置到文件"""
        try:
            config_to_save = config or self._config
            config_dict = asdict(config_to_save)
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Configuration saved to {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")

    def update_config(self, **kwargs):
        """更新配置"""
        for key, value in kwargs.items():
            if hasattr(self._config, key):
                setattr(self._config, key, value)
                logger.debug(f"Updated config {key} = {value}")
            else:
                logger.warning(f"Unknown config key: {key}")

    def reset_to_default(self):
        """重置为默认配置"""
        self._config = AIEnhancementConfig()
        logger.info("Configuration reset to default")

    def validate_config(self) -> bool:
        """验证配置有效性"""
        try:
            config = self._config
            
            # 验证基本配置
            if config.max_processing_time_ms <= 0:
                logger.error("max_processing_time_ms must be positive")
                return False
            
            if config.cache_ttl_seconds <= 0:
                logger.error("cache_ttl_seconds must be positive")
                return False
            
            if config.log_level not in ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]:
                logger.error(f"Invalid log_level: {config.log_level}")
                return False
            
            # 验证优化配置
            opt_config = config.optimization_config
            if opt_config.min_confidence_threshold < 0 or opt_config.min_confidence_threshold > 1:
                logger.error("min_confidence_threshold must be between 0 and 1")
                return False
            
            if opt_config.max_optimization_iterations <= 0:
                logger.error("max_optimization_iterations must be positive")
                return False
            
            # 验证上下文感知配置
            ctx_config = config.context_awareness_config
            if ctx_config.learning_rate <= 0 or ctx_config.learning_rate > 1:
                logger.error("learning_rate must be between 0 and 1")
                return False
            
            if ctx_config.max_history_items <= 0:
                logger.error("max_history_items must be positive")
                return False
            
            if ctx_config.recommendation_threshold < 0 or ctx_config.recommendation_threshold > 1:
                logger.error("recommendation_threshold must be between 0 and 1")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            return False


# 全局配置管理器实例
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """获取全局配置管理器"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def get_config() -> AIEnhancementConfig:
    """获取当前配置"""
    return get_config_manager().get_config()


def update_config(**kwargs):
    """更新配置"""
    get_config_manager().update_config(**kwargs)


def save_config():
    """保存配置"""
    get_config_manager().save_config()


def reset_config():
    """重置配置"""
    get_config_manager().reset_to_default()


def validate_config() -> bool:
    """验证配置"""
    return get_config_manager().validate_config()


# 配置示例
def create_example_config() -> Dict[str, Any]:
    """创建示例配置"""
    return {
        "enable_prompt_optimization": True,
        "enable_context_awareness": True,
        "optimization_config": {
            "enable_intent_analysis": True,
            "enable_context_enhancement": True,
            "enable_quality_assessment": True,
            "min_confidence_threshold": 0.7,
            "max_optimization_iterations": 3,
            "language_preference": None
        },
        "context_awareness_config": {
            "enable_user_learning": True,
            "enable_project_analysis": True,
            "enable_intelligent_recommendations": True,
            "learning_rate": 0.1,
            "max_history_items": 100,
            "recommendation_threshold": 0.6
        },
        "max_processing_time_ms": 5000,
        "enable_caching": True,
        "cache_ttl_seconds": 3600,
        "log_level": "INFO",
        "enable_performance_logging": True,
        "enable_debug_logging": False
    }


def save_example_config(filename: str = "ai_enhancement_config_example.json"):
    """保存示例配置文件"""
    try:
        example_config = create_example_config()
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(example_config, f, indent=2, ensure_ascii=False)
        logger.info(f"Example configuration saved to {filename}")
    except Exception as e:
        logger.error(f"Failed to save example configuration: {e}")


if __name__ == "__main__":
    # 创建示例配置文件
    save_example_config()
    
    # 测试配置管理器
    config_manager = ConfigManager()
    config = config_manager.get_config()
    
    print("Current configuration:")
    print(json.dumps(asdict(config), indent=2, ensure_ascii=False))
    
    # 验证配置
    is_valid = config_manager.validate_config()
    print(f"Configuration is valid: {is_valid}")