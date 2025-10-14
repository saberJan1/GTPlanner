"""
统一提示词管理器

提供统一的多语言提示词加载、缓存和管理功能。
集成现有的language_detection.py，实现动态语言切换。
集成AI增强功能，提供智能Prompt优化。
"""

import importlib
from typing import Dict, Optional, Any, Union
from functools import lru_cache
import logging

from utils.language_detection import LanguageDetector, SupportedLanguage
from .prompt_types import PromptTypeRegistry

# AI增强功能导入
try:
    from agent.ai_enhancement.prompt_optimizer import PromptOptimizer
    from agent.ai_enhancement.context_enhancer import ContextEnhancer
    from agent.ai_enhancement.types import OptimizationConfig, ContextAwarenessConfig
    from agent.ai_enhancement.config import AIEnhancementConfig
    AI_ENHANCEMENT_AVAILABLE = True
except ImportError:
    AI_ENHANCEMENT_AVAILABLE = False

logger = logging.getLogger(__name__)


class PromptManager:
    """统一提示词管理器"""
    
    def __init__(self):
        self.language_detector = LanguageDetector()
        self._template_cache: Dict[str, Dict[str, str]] = {}
        self._default_language = SupportedLanguage.CHINESE
        
        # AI增强功能初始化
        self._ai_enhancement_enabled = AI_ENHANCEMENT_AVAILABLE
        if self._ai_enhancement_enabled:
            try:
                self._ai_config = AIEnhancementConfig()
                self._prompt_optimizer = PromptOptimizer(
                    OptimizationConfig(
                        enable_intent_analysis=self._ai_config.prompt_optimizer.enable_intent_analysis,
                        enable_context_enhancement=self._ai_config.prompt_optimizer.enable_context_enhancement,
                        enable_quality_assessment=self._ai_config.prompt_optimizer.enable_quality_assessment
                    )
                ) if self._ai_config.prompt_optimizer.enabled else None
                self._context_enhancer = ContextEnhancer(
                    ContextAwarenessConfig(
                        enable_user_preference_learning=self._ai_config.context_awareness.enable_user_preference_learning,
                        enable_project_feature_extraction=self._ai_config.context_awareness.enable_project_feature_extraction,
                        enable_intelligent_recommendations=self._ai_config.context_awareness.enable_intelligent_recommendations
                    )
                ) if self._ai_config.context_awareness.enabled else None
                logger.info("AI enhancement features initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize AI enhancement features: {e}")
                self._ai_enhancement_enabled = False
                self._prompt_optimizer = None
                self._context_enhancer = None
        else:
            self._prompt_optimizer = None
            self._context_enhancer = None
    
    def get_prompt(self,
                   prompt_type: Union[str, Any],
                   language: Optional[Union[SupportedLanguage, str]] = None,
                   user_input: Optional[str] = None,
                   enable_ai_enhancement: bool = True,
                   user_context: Optional[Dict[str, Any]] = None,
                   **kwargs) -> str:
        """
        获取指定类型和语言的提示词模板（支持AI增强）

        Args:
            prompt_type: 提示词类型（枚举或字符串）
            language: 目标语言，支持 SupportedLanguage 枚举或字符串（如 'zh', 'en'）
            user_input: 用户输入，用于语言检测（仅在language为None时使用）
            enable_ai_enhancement: 是否启用AI增强功能
            user_context: 用户上下文信息，用于AI增强
            **kwargs: 模板参数，用于格式化提示词

        Returns:
            格式化后的提示词字符串
        """
        # 确定目标语言
        target_language = self._determine_language(language, user_input)
        
        # 获取基础提示词模板
        template = self._get_template(prompt_type, target_language)
        
        # 格式化模板
        if kwargs:
            try:
                formatted_template = template.format(**kwargs)
            except KeyError as e:
                raise ValueError(f"Missing template parameter: {e}")
        else:
            formatted_template = template
        
        # AI增强处理
        if (enable_ai_enhancement and 
            self._ai_enhancement_enabled and 
            self._prompt_optimizer and 
            user_input):
            try:
                # 使用AI增强功能优化prompt
                optimization_result = self._prompt_optimizer.optimize(
                    formatted_template,
                    user_input=user_input,
                    user_context=user_context or {}
                )
                
                if optimization_result.success:
                    logger.debug(f"AI enhancement applied: {optimization_result.optimization_reasons}")
                    return optimization_result.optimized_prompt
                else:
                    logger.debug(f"AI enhancement skipped: {optimization_result.optimization_reasons}")
                    
            except Exception as e:
                logger.warning(f"AI enhancement failed, using original prompt: {e}")
        
        return formatted_template
    
    def _determine_language(self,
                          explicit_language: Optional[Union[SupportedLanguage, str]],
                          user_input: Optional[str]) -> SupportedLanguage:
        """确定目标语言"""
        # 1. 显式指定的语言优先 - 直接返回，不需要检测
        if explicit_language:
            if isinstance(explicit_language, str):
                # 将字符串转换为 SupportedLanguage 枚举
                try:
                    return SupportedLanguage(explicit_language.lower())
                except ValueError:
                    # 如果字符串无效，使用默认语言
                    return self._default_language
            else:
                return explicit_language

        # 2. 从用户输入自动检测（仅在没有明确指定语言时）
        if user_input:
            detected = self.language_detector.detect_language(user_input)
            if detected != SupportedLanguage.ENGLISH:  # 如果检测到非英语
                return detected

        # 3. 使用默认语言
        return self._default_language
    
    @lru_cache(maxsize=128)
    def _get_template(self, prompt_type: Any, language: SupportedLanguage) -> str:
        """获取提示词模板（带缓存）"""
        # 转换为字符串键
        type_key = str(prompt_type.value) if hasattr(prompt_type, 'value') else str(prompt_type)
        cache_key = f"{type_key}_{language.value}"
        
        # 检查缓存
        if cache_key in self._template_cache:
            return self._template_cache[cache_key]
        
        # 加载模板
        template = self._load_template(prompt_type, language)
        
        # 缓存模板
        self._template_cache[cache_key] = template
        
        return template
    
    def _load_template(self, prompt_type: Any, language: SupportedLanguage) -> str:
        """从文件加载提示词模板"""
        try:
            # 获取模板路径
            template_path = PromptTypeRegistry.get_prompt_path(prompt_type)
            
            # 动态导入模板模块
            module_path = f"agent.prompts.templates.{template_path}"
            template_module = importlib.import_module(module_path)
            
            # 获取模板类
            class_name = self._get_template_class_name(template_path)
            template_class = getattr(template_module, class_name)
            
            # 获取语言特定的模板方法
            method_name = f"get_{prompt_type.value}_{language.value}"
            
            if hasattr(template_class, method_name):
                return getattr(template_class, method_name)()
            else:
                # 回退到中文模板
                fallback_method = f"get_{prompt_type.value}_zh"
                if hasattr(template_class, fallback_method):
                    return getattr(template_class, fallback_method)()
                else:
                    raise AttributeError(f"No template method found for {prompt_type}")
        
        except (ImportError, AttributeError) as e:
            raise ValueError(f"Failed to load template for {prompt_type}: {e}")
    
    def _get_template_class_name(self, template_path: str) -> str:
        """根据模板路径生成类名"""
        parts = template_path.split('.')
        # 将下划线分隔的单词也转换为驼峰命名
        class_parts = []
        for part in parts:
            if '_' in part:
                # 处理下划线分隔的单词，如 short_planning_node -> ShortPlanningNode
                sub_parts = part.split('_')
                class_parts.extend([word.capitalize() for word in sub_parts])
            else:
                class_parts.append(part.capitalize())
        return ''.join(class_parts) + "Templates"
    
    def get_enhanced_context(self, 
                           user_input: str,
                           current_context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        获取AI增强的上下文信息
        
        Args:
            user_input: 用户输入
            current_context: 当前上下文
            
        Returns:
            增强后的上下文信息
        """
        if not (self._ai_enhancement_enabled and self._context_enhancer):
            return current_context or {}
            
        try:
            enhanced_context = self._context_enhancer.enhance_context(
                user_input=user_input,
                current_context=current_context or {}
            )
            
            logger.debug(f"Context enhanced with: {enhanced_context.enhancement_reasons}")
            return enhanced_context.enhanced_context
            
        except Exception as e:
            logger.warning(f"Context enhancement failed: {e}")
            return current_context or {}
    
    def is_ai_enhancement_enabled(self) -> bool:
        """检查AI增强功能是否可用"""
        return self._ai_enhancement_enabled
    
    def get_ai_enhancement_stats(self) -> Dict[str, Any]:
        """获取AI增强功能的统计信息"""
        if not self._ai_enhancement_enabled:
            return {"enabled": False, "reason": "AI enhancement not available"}
            
        stats = {"enabled": True}
        
        if self._prompt_optimizer:
            stats["prompt_optimizer"] = {
                "enabled": True,
                "cache_stats": getattr(self._prompt_optimizer, 'get_cache_stats', lambda: {})()
            }
        else:
            stats["prompt_optimizer"] = {"enabled": False}
            
        if self._context_enhancer:
            stats["context_enhancer"] = {
                "enabled": True,
                "cache_stats": getattr(self._context_enhancer, 'get_cache_stats', lambda: {})()
            }
        else:
            stats["context_enhancer"] = {"enabled": False}
            
        return stats
    
    def set_default_language(self, language: SupportedLanguage):
        """设置默认语言"""
        self._default_language = language
    
    def clear_cache(self):
        """清空模板缓存"""
        self._template_cache.clear()
        self._get_template.cache_clear()
    
    def preload_templates(self, prompt_types: list, languages: list):
        """预加载指定的模板"""
        for prompt_type in prompt_types:
            for language in languages:
                try:
                    self._get_template(prompt_type, language)
                except Exception as e:
                    print(f"Warning: Failed to preload {prompt_type} for {language}: {e}")


# 全局单例实例
_prompt_manager_instance = None

def get_prompt_manager() -> PromptManager:
    """获取全局提示词管理器实例"""
    global _prompt_manager_instance
    if _prompt_manager_instance is None:
        _prompt_manager_instance = PromptManager()
    return _prompt_manager_instance


# 便捷函数
def get_prompt(prompt_type: Any,
               language: Optional[Union[SupportedLanguage, str]] = None,
               user_input: Optional[str] = None,
               enable_ai_enhancement: bool = True,
               user_context: Optional[Dict[str, Any]] = None,
               **kwargs) -> str:
    """
    便捷的提示词获取函数（支持AI增强）

    Args:
        prompt_type: 提示词类型
        language: 目标语言，支持 SupportedLanguage 枚举或字符串（如 'zh', 'en'）
        user_input: 用户输入，用于语言检测
        enable_ai_enhancement: 是否启用AI增强功能
        user_context: 用户上下文信息，用于AI增强
        **kwargs: 模板参数
    """
    return get_prompt_manager().get_prompt(
        prompt_type, language, user_input, enable_ai_enhancement, user_context, **kwargs
    )
