"""
Streaming support for AI Enhancement module
"""

from typing import Dict, Any, Optional, Callable, Awaitable
from dataclasses import dataclass
import asyncio
import logging

logger = logging.getLogger(__name__)


@dataclass
class StreamingEvent:
    """流式事件数据结构"""
    event_type: str
    data: Dict[str, Any]
    timestamp: float
    session_id: Optional[str] = None


class StreamingSession:
    """流式会话管理器"""
    
    def __init__(self, session_id: str):
        self.session_id = session_id
        self._callbacks: Dict[str, Callable[[StreamingEvent], Awaitable[None]]] = {}
        self._active = True
    
    async def emit(self, event_type: str, data: Dict[str, Any]) -> None:
        """发送事件"""
        if not self._active:
            return
        
        event = StreamingEvent(
            event_type=event_type,
            data=data,
            timestamp=asyncio.get_event_loop().time(),
            session_id=self.session_id
        )
        
        # 调用注册的回调函数
        for callback in self._callbacks.values():
            try:
                await callback(event)
            except Exception as e:
                logger.error(f"Error in streaming callback: {e}")
    
    def register_callback(self, name: str, callback: Callable[[StreamingEvent], Awaitable[None]]) -> None:
        """注册回调函数"""
        self._callbacks[name] = callback
    
    def unregister_callback(self, name: str) -> None:
        """取消注册回调函数"""
        self._callbacks.pop(name, None)
    
    def close(self) -> None:
        """关闭会话"""
        self._active = False
        self._callbacks.clear()


class MockStreamingSession(StreamingSession):
    """模拟流式会话（用于测试）"""
    
    def __init__(self, session_id: str = "test_session"):
        super().__init__(session_id)
        self.events = []
    
    async def emit(self, event_type: str, data: Dict[str, Any]) -> None:
        """记录事件而不是发送"""
        event = StreamingEvent(
            event_type=event_type,
            data=data,
            timestamp=asyncio.get_event_loop().time(),
            session_id=self.session_id
        )
        self.events.append(event)
    
    def get_events(self) -> list:
        """获取所有记录的事件"""
        return self.events.copy()
    
    def clear_events(self) -> None:
        """清空事件记录"""
        self.events.clear()


class StreamEventBuilder:
    """流式事件构建器"""
    
    @staticmethod
    def create_processing_event(message: str, progress: float = 0.0) -> Dict[str, Any]:
        """创建处理中事件"""
        return {
            "message": message,
            "progress": progress,
            "status": "processing"
        }
    
    @staticmethod
    def create_success_event(message: str, result: Any = None) -> Dict[str, Any]:
        """创建成功事件"""
        return {
            "message": message,
            "result": result,
            "status": "success"
        }
    
    @staticmethod
    def create_error_event(message: str, error: str) -> Dict[str, Any]:
        """创建错误事件"""
        return {
            "message": message,
            "error": error,
            "status": "error"
        }