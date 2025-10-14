"""AI Enhancement Integration Module

This module provides the main integration interface for AI enhancement features,
including prompt optimization, context awareness, and performance monitoring.
"""

import asyncio
import time
import logging
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass

from .prompt_optimizer import PromptOptimizer
from .context_enhancer import ContextEnhancer
from .config import AIEnhancementConfig, ConfigManager
from .types import EnhancementResult, EnhancementError, EnhancementStatistics
from .utils import safe_get_nested, DataValidator, performance_monitor
from .streaming import StreamingSession, StreamEventBuilder
from datetime import datetime
from .performance_optimizer import get_performance_optimizer, PerformanceOptimizer
from ..context_types import Message, AgentContext

logger = logging.getLogger(__name__)


class AIEnhancementIntegrator:
    """AI增强功能集成器
    
    提供统一的AI增强功能接口，包括性能优化、缓存和监控。
    """
    
    def __init__(self, config: Optional[AIEnhancementConfig] = None):
        """初始化集成器"""
        self.config = config or ConfigManager().get_config()
        self.prompt_optimizer = PromptOptimizer(self.config.optimization_config)
        self.context_enhancer = ContextEnhancer(self.config.context_awareness_config)
        self.performance_optimizer = get_performance_optimizer()
        
        # 统计信息
        self._statistics = EnhancementStatistics()
        
        logger.info("AI Enhancement Integrator initialized")
    
    @property
    def statistics(self) -> EnhancementStatistics:
        """获取统计信息"""
        return self._statistics
    
    @performance_monitor
    async def enhance_user_input(
        self,
        user_input: str,
        context: AgentContext,
        streaming_session: Optional[StreamingSession] = None,
        language: Optional[str] = None
    ) -> Tuple[str, Dict[str, Any]]:
        """
        增强用户输入
        
        Args:
            user_input: 原始用户输入
            context: Agent上下文
            streaming_session: 流式会话（可选）
            language: 语言偏好（可选）
            
        Returns:
            (优化后的用户输入, 增强的上下文信息)
        """
        try:
            # 检查功能是否启用
            if not self.config.enable_prompt_optimization and not self.config.enable_context_awareness:
                return user_input, {}
            
            # 发送处理状态
            if streaming_session:
                await streaming_session.emit_event(
                    StreamEventBuilder.processing_status(
                        streaming_session.session_id,
                        "正在优化用户输入..."
                    )
                )
            
            # 验证输入
            is_valid, error_msg = DataValidator.validate_user_input(user_input)
            if not is_valid:
                logger.warning(f"Invalid user input: {error_msg}")
                return user_input, {"validation_error": error_msg}
            
            # 验证上下文
            context_dict = self._convert_context_to_dict(context)
            is_valid, error_msg = DataValidator.validate_context(context_dict)
            if not is_valid:
                logger.warning(f"Invalid context: {error_msg}")
                return user_input, {"validation_error": error_msg}
            
            enhanced_input = user_input
            enhancement_metadata = {}
            
            # 1. Prompt优化
            if self.config.enable_prompt_optimization:
                enhanced_input, opt_metadata = await self._optimize_prompt(
                    user_input, context_dict, language, streaming_session
                )
                enhancement_metadata.update(opt_metadata)
                self._statistics.optimization_count += 1
            
            # 2. 上下文感知增强
            if self.config.enable_context_awareness:
                context_metadata = await self._enhance_context_awareness(
                    enhanced_input, context_dict, streaming_session
                )
                enhancement_metadata.update(context_metadata)
                self._statistics.enhancement_count += 1
            
            # 发送完成状态
            if streaming_session:
                await streaming_session.emit_event(
                    StreamEventBuilder.processing_status(
                        streaming_session.session_id,
                        "用户输入优化完成"
                    )
                )
            
            logger.info(f"Enhanced user input: original_length={len(user_input)}, "
                       f"enhanced_length={len(enhanced_input)}")
            
            return enhanced_input, enhancement_metadata
            
        except Exception as e:
            logger.error(f"Error in enhance_user_input: {str(e)}")
            return user_input, {"error": str(e)}
    
    async def _optimize_prompt(
        self,
        user_input: str,
        context: Dict[str, Any],
        language: Optional[str],
        streaming_session: Optional[StreamingSession]
    ) -> Tuple[str, Dict[str, Any]]:
        """优化Prompt"""
        try:
            # 检查缓存
            cached_result = self.performance_optimizer.get_cached_result("prompt_optimization", user_input, context)
            if cached_result:
                self._statistics.cache_hit_count += 1
                logger.debug("Using cached prompt optimization result")
                return cached_result.get("optimized_prompt", user_input), cached_result
            
            # 发送处理状态
            if streaming_session:
                await streaming_session.emit_event(
                    StreamEventBuilder.processing_status(
                        streaming_session.session_id,
                        "正在分析用户意图..."
                    )
                )
            
            # 执行优化
            optimization_result = await asyncio.to_thread(
                self.prompt_optimizer.optimize,
                user_input,
                context,
                language
            )
            
            # 缓存结果
            cache_data = {
                "optimized_prompt": optimization_result.optimized_prompt,
                "intent_analysis": optimization_result.intent_analysis.__dict__,
                "context_enhancement": optimization_result.context_enhancement.__dict__,
                "quality_assessment": optimization_result.quality_assessment.__dict__,
                "confidence_score": optimization_result.confidence_score,
                "optimization_applied": optimization_result.optimization_applied
            }
            self.performance_optimizer.cache_result("prompt_optimization", user_input, context, cache_data)
            
            return optimization_result.optimized_prompt, {
                "prompt_optimization": cache_data,
                "optimization_time_ms": optimization_result.processing_time_ms
            }
            
        except Exception as e:
            logger.error(f"Error in prompt optimization: {str(e)}")
            return user_input, {"prompt_optimization_error": str(e)}
    
    async def _enhance_context_awareness(
        self,
        user_input: str,
        context: Dict[str, Any],
        streaming_session: Optional[StreamingSession]
    ) -> Dict[str, Any]:
        """增强上下文感知"""
        try:
            # 发送处理状态
            if streaming_session:
                await streaming_session.emit_event(
                    StreamEventBuilder.processing_status(
                        streaming_session.session_id,
                        "正在分析项目特征..."
                    )
                )
            
            # 执行上下文增强
            enhanced_context = await asyncio.to_thread(
                self.context_enhancer.enhance,
                user_input,
                context
            )
            
            return {
                "context_enhancement": {
                    "user_preferences": enhanced_context.user_preferences.__dict__,
                    "project_features": enhanced_context.project_features.__dict__,
                    "recommendations": enhanced_context.recommendations,
                    "confidence_score": enhanced_context.confidence_score
                },
                "enhancement_time_ms": enhanced_context.processing_time_ms
            }
            
        except Exception as e:
            logger.error(f"Error in context awareness enhancement: {str(e)}")
            return {"context_enhancement_error": str(e)}
    
    def _convert_context_to_dict(self, context: AgentContext) -> Dict[str, Any]:
        """将AgentContext转换为字典格式"""
        try:
            return {
                "session_id": context.session_id,
                "client_id": context.client_id,
                "dialogue_history": [
                    {
                        "role": msg.role.value,
                        "content": msg.content,
                        "timestamp": msg.timestamp.isoformat() if msg.timestamp else None,
                        "tool_calls": msg.tool_calls,
                        "tool_call_id": msg.tool_call_id
                    }
                    for msg in context.dialogue_history
                ],
                "tool_execution_results": context.tool_execution_results,
                "session_metadata": context.session_metadata
            }
        except Exception as e:
            logger.error(f"Error converting context to dict: {str(e)}")
            return {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "optimization_count": self._statistics.optimization_count,
            "enhancement_count": self._statistics.enhancement_count,
            "cache_hit_count": self._statistics.cache_hit_count,
            "config": {
                "prompt_optimization_enabled": self.config.enable_prompt_optimization,
                "context_awareness_enabled": self.config.enable_context_awareness,
                "caching_enabled": self.config.enable_caching
            }
        }
    
    def reset_statistics(self):
        """重置统计信息"""
        self._statistics = EnhancementStatistics()


class SharedDictEnhancer:
    """Shared字典增强器 - 用于在PocketFlow中集成AI增强功能"""
    
    @staticmethod
    async def enhance_shared_dict(
        shared: Dict[str, Any],
        integrator: AIEnhancementIntegrator
    ) -> Dict[str, Any]:
        """
        增强shared字典
        
        Args:
            shared: PocketFlow shared字典
            integrator: AI增强集成器
            
        Returns:
            增强后的shared字典
        """
        try:
            # 获取必要的数据
            messages = safe_get_nested(shared, ["dialogue_history", "messages"], [])
            session_id = shared.get("session_id", "unknown")
            language = shared.get("language")
            streaming_session = shared.get("streaming_session")
            
            if not messages:
                logger.warning("No messages found in shared dict")
                return shared
            
            # 获取最后一条用户消息
            user_messages = [msg for msg in messages if msg.get("role") == "user"]
            if not user_messages:
                logger.warning("No user messages found")
                return shared
            
            last_user_message = user_messages[-1]
            user_input = last_user_message.get("content", "")
            
            if not user_input:
                logger.warning("Empty user input")
                return shared
            
            # 构建AgentContext（简化版）
            context = SharedDictEnhancer._create_agent_context_from_shared(shared)
            
            # 执行增强
            enhanced_input, enhancement_metadata = await integrator.enhance_user_input(
                user_input, context, streaming_session, language
            )
            
            # 更新shared字典
            if enhanced_input != user_input:
                # 更新最后一条用户消息
                last_user_message["content"] = enhanced_input
                last_user_message["original_content"] = user_input
                logger.info(f"Enhanced user input in shared dict: {len(user_input)} -> {len(enhanced_input)} chars")
            
            # 添加增强元数据
            shared["ai_enhancement_metadata"] = enhancement_metadata
            shared["ai_enhancement_applied"] = True
            shared["ai_enhancement_timestamp"] = datetime.now().isoformat()
            
            return shared
            
        except Exception as e:
            logger.error(f"Error enhancing shared dict: {str(e)}")
            shared["ai_enhancement_error"] = str(e)
            return shared
    
    @staticmethod
    def _create_agent_context_from_shared(shared: Dict[str, Any]) -> AgentContext:
        """从shared字典创建AgentContext"""
        try:
            messages = safe_get_nested(shared, ["dialogue_history", "messages"], [])
            
            # 转换消息格式
            dialogue_history = []
            for msg in messages:
                role_str = msg.get("role", "user")
                try:
                    role = MessageRole(role_str)
                except ValueError:
                    role = MessageRole.USER
                
                message = Message(
                    role=role,
                    content=msg.get("content", ""),
                    timestamp=None,  # 简化处理
                    tool_calls=msg.get("tool_calls"),
                    tool_call_id=msg.get("tool_call_id")
                )
                dialogue_history.append(message)
            
            return AgentContext(
                session_id=shared.get("session_id", "unknown"),
                client_id=shared.get("client_id", "unknown"),
                dialogue_history=dialogue_history,
                tool_execution_results=shared.get("tool_execution_results", {}),
                session_metadata=shared.get("session_metadata", {})
            )
            
        except Exception as e:
            logger.error(f"Error creating AgentContext from shared dict: {str(e)}")
            # 返回最小化的上下文
            return AgentContext(
                session_id="unknown",
                client_id="unknown",
                dialogue_history=[],
                tool_execution_results={},
                session_metadata={}
            )


# 全局集成器实例
_global_integrator: Optional[AIEnhancementIntegrator] = None


def get_integrator() -> AIEnhancementIntegrator:
    """获取全局AI增强集成器"""
    global _global_integrator
    if _global_integrator is None:
        _global_integrator = AIEnhancementIntegrator()
    return _global_integrator


def create_ai_integrator() -> AIEnhancementIntegrator:
    """创建新的AI增强集成器实例"""
    return AIEnhancementIntegrator()


async def enhance_user_input(
    user_input: str,
    context: AgentContext,
    streaming_session: Optional[StreamingSession] = None,
    language: Optional[str] = None
) -> Tuple[str, Dict[str, Any]]:
    """
    增强用户输入的便捷函数
    
    Args:
        user_input: 原始用户输入
        context: Agent上下文
        streaming_session: 流式会话（可选）
        language: 语言偏好（可选）
        
    Returns:
        (优化后的用户输入, 增强的上下文信息)
    """
    integrator = get_integrator()
    return await integrator.enhance_user_input(user_input, context, streaming_session, language)


async def enhance_shared_dict(shared: Dict[str, Any]) -> Dict[str, Any]:
    """
    增强shared字典的便捷函数
    
    Args:
        shared: PocketFlow shared字典
        
    Returns:
        增强后的shared字典
    """
    integrator = get_integrator()
    return await SharedDictEnhancer.enhance_shared_dict(shared, integrator)


def get_enhancement_statistics() -> Dict[str, Any]:
    """获取AI增强统计信息"""
    integrator = get_integrator()
    return integrator.get_statistics()


def reset_enhancement_statistics():
    """重置AI增强统计信息"""
    integrator = get_integrator()
    integrator.reset_statistics()


if __name__ == "__main__":
    # 测试集成功能
    import asyncio
    from ..context_types import AgentContext, Message, MessageRole
    
    async def test_integration():
        # 创建测试上下文
        context = AgentContext(
            session_id="test_session",
            client_id="test_client",
            dialogue_history=[
                Message(
                    role=MessageRole.USER,
                    content="我想创建一个React项目"
                )
            ],
            tool_execution_results={},
            session_metadata={}
        )
        
        # 测试增强功能
        enhanced_input, metadata = await enhance_user_input(
            "帮我写个组件",
            context
        )
        
        print(f"Original: 帮我写个组件")
        print(f"Enhanced: {enhanced_input}")
        print(f"Metadata: {metadata}")
        
        # 获取统计信息
        stats = get_enhancement_statistics()
        print(f"Statistics: {stats}")
    
    # 运行测试
    asyncio.run(test_integration())