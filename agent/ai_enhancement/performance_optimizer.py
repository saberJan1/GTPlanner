"""AI Enhancement Performance Optimizer

This module provides performance optimization features for AI enhancement,
including advanced caching, concurrency control, and performance monitoring.
"""

import asyncio
import time
import hashlib
import json
from typing import Dict, Any, Optional, Callable, List, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import defaultdict, deque
import logging

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """缓存条目"""
    value: Any
    created_at: datetime
    last_accessed: datetime
    access_count: int = 0
    ttl: Optional[int] = None
    
    def is_expired(self) -> bool:
        """检查是否过期"""
        if self.ttl is None:
            return False
        return datetime.now() > self.created_at + timedelta(seconds=self.ttl)
    
    def touch(self):
        """更新访问时间"""
        self.last_accessed = datetime.now()
        self.access_count += 1


@dataclass
class PerformanceMetrics:
    """性能指标"""
    total_requests: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    total_processing_time: float = 0.0
    avg_processing_time: float = 0.0
    max_processing_time: float = 0.0
    min_processing_time: float = float('inf')
    error_count: int = 0
    concurrent_requests: int = 0
    max_concurrent_requests: int = 0
    
    @property
    def cache_hit_rate(self) -> float:
        """缓存命中率"""
        total = self.cache_hits + self.cache_misses
        return self.cache_hits / total if total > 0 else 0.0
    
    @property
    def error_rate(self) -> float:
        """错误率"""
        return self.error_count / self.total_requests if self.total_requests > 0 else 0.0
    
    def update_processing_time(self, processing_time: float):
        """更新处理时间统计"""
        self.total_processing_time += processing_time
        self.total_requests += 1
        self.avg_processing_time = self.total_processing_time / self.total_requests
        self.max_processing_time = max(self.max_processing_time, processing_time)
        self.min_processing_time = min(self.min_processing_time, processing_time)


class AdvancedCache:
    """高级缓存系统"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: Dict[str, CacheEntry] = {}
        self._access_order = deque()  # LRU跟踪
        self._lock = asyncio.Lock()
        
    def _generate_key(self, *args, **kwargs) -> str:
        """生成缓存键"""
        key_data = {
            'args': args,
            'kwargs': sorted(kwargs.items())
        }
        key_str = json.dumps(key_data, sort_keys=True, default=str)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        async with self._lock:
            if key not in self._cache:
                return None
            
            entry = self._cache[key]
            if entry.is_expired():
                del self._cache[key]
                if key in self._access_order:
                    self._access_order.remove(key)
                return None
            
            entry.touch()
            # 更新LRU顺序
            if key in self._access_order:
                self._access_order.remove(key)
            self._access_order.append(key)
            
            return entry.value
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        async with self._lock:
            # 检查是否需要清理空间
            if len(self._cache) >= self.max_size and key not in self._cache:
                await self._evict_lru()
            
            ttl = ttl or self.default_ttl
            entry = CacheEntry(
                value=value,
                created_at=datetime.now(),
                last_accessed=datetime.now(),
                ttl=ttl
            )
            
            self._cache[key] = entry
            if key in self._access_order:
                self._access_order.remove(key)
            self._access_order.append(key)
    
    async def _evict_lru(self) -> None:
        """清理最少使用的条目"""
        if not self._access_order:
            return
        
        lru_key = self._access_order.popleft()
        if lru_key in self._cache:
            del self._cache[lru_key]
    
    async def clear(self) -> None:
        """清空缓存"""
        async with self._lock:
            self._cache.clear()
            self._access_order.clear()
    
    async def cleanup_expired(self) -> int:
        """清理过期条目"""
        async with self._lock:
            expired_keys = []
            for key, entry in self._cache.items():
                if entry.is_expired():
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self._cache[key]
                if key in self._access_order:
                    self._access_order.remove(key)
            
            return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return {
            'size': len(self._cache),
            'max_size': self.max_size,
            'usage_rate': len(self._cache) / self.max_size,
            'entries': [
                {
                    'key': key[:8] + '...',
                    'created_at': entry.created_at.isoformat(),
                    'access_count': entry.access_count,
                    'ttl': entry.ttl
                }
                for key, entry in list(self._cache.items())[:10]  # 只显示前10个
            ]
        }


class ConcurrencyController:
    """并发控制器"""
    
    def __init__(self, max_concurrent: int = 10):
        self.max_concurrent = max_concurrent
        self._semaphore = asyncio.Semaphore(max_concurrent)
        self._active_tasks: Dict[str, asyncio.Task] = {}
        self._lock = asyncio.Lock()
    
    async def acquire(self, task_id: str) -> bool:
        """获取执行权限"""
        try:
            await self._semaphore.acquire()
            async with self._lock:
                if task_id in self._active_tasks:
                    self._semaphore.release()
                    return False
                return True
        except Exception:
            return False
    
    def release(self, task_id: str) -> None:
        """释放执行权限"""
        try:
            self._semaphore.release()
            asyncio.create_task(self._remove_task(task_id))
        except Exception:
            pass
    
    async def _remove_task(self, task_id: str) -> None:
        """移除任务记录"""
        async with self._lock:
            self._active_tasks.pop(task_id, None)
    
    async def register_task(self, task_id: str, task: asyncio.Task) -> None:
        """注册任务"""
        async with self._lock:
            self._active_tasks[task_id] = task
    
    async def cancel_task(self, task_id: str) -> bool:
        """取消任务"""
        async with self._lock:
            if task_id in self._active_tasks:
                task = self._active_tasks[task_id]
                task.cancel()
                del self._active_tasks[task_id]
                return True
            return False
    
    def get_active_count(self) -> int:
        """获取活跃任务数量"""
        return len(self._active_tasks)
    
    def get_stats(self) -> Dict[str, Any]:
        """获取并发统计"""
        return {
            'max_concurrent': self.max_concurrent,
            'active_tasks': len(self._active_tasks),
            'available_slots': self.max_concurrent - len(self._active_tasks),
            'utilization_rate': len(self._active_tasks) / self.max_concurrent
        }


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self.metrics = PerformanceMetrics()
        self._request_history = deque(maxlen=1000)  # 保留最近1000次请求
        self._lock = asyncio.Lock()
    
    async def record_request_start(self, request_id: str) -> None:
        """记录请求开始"""
        async with self._lock:
            self.metrics.concurrent_requests += 1
            self.metrics.max_concurrent_requests = max(
                self.metrics.max_concurrent_requests,
                self.metrics.concurrent_requests
            )
    
    async def record_request_end(
        self,
        request_id: str,
        processing_time: float,
        success: bool = True,
        cache_hit: bool = False
    ) -> None:
        """记录请求结束"""
        async with self._lock:
            self.metrics.concurrent_requests = max(0, self.metrics.concurrent_requests - 1)
            self.metrics.update_processing_time(processing_time)
            
            if cache_hit:
                self.metrics.cache_hits += 1
            else:
                self.metrics.cache_misses += 1
            
            if not success:
                self.metrics.error_count += 1
            
            # 记录请求历史
            self._request_history.append({
                'request_id': request_id,
                'timestamp': datetime.now(),
                'processing_time': processing_time,
                'success': success,
                'cache_hit': cache_hit
            })
    
    def get_metrics(self) -> Dict[str, Any]:
        """获取性能指标"""
        return {
            'total_requests': self.metrics.total_requests,
            'cache_hit_rate': self.metrics.cache_hit_rate,
            'error_rate': self.metrics.error_rate,
            'avg_processing_time': self.metrics.avg_processing_time,
            'max_processing_time': self.metrics.max_processing_time,
            'min_processing_time': self.metrics.min_processing_time if self.metrics.min_processing_time != float('inf') else 0,
            'concurrent_requests': self.metrics.concurrent_requests,
            'max_concurrent_requests': self.metrics.max_concurrent_requests
        }
    
    def get_recent_performance(self, minutes: int = 5) -> Dict[str, Any]:
        """获取最近N分钟的性能数据"""
        cutoff_time = datetime.now() - timedelta(minutes=minutes)
        recent_requests = [
            req for req in self._request_history
            if req['timestamp'] > cutoff_time
        ]
        
        if not recent_requests:
            return {'period_minutes': minutes, 'request_count': 0}
        
        total_time = sum(req['processing_time'] for req in recent_requests)
        success_count = sum(1 for req in recent_requests if req['success'])
        cache_hits = sum(1 for req in recent_requests if req['cache_hit'])
        
        return {
            'period_minutes': minutes,
            'request_count': len(recent_requests),
            'avg_processing_time': total_time / len(recent_requests),
            'success_rate': success_count / len(recent_requests),
            'cache_hit_rate': cache_hits / len(recent_requests),
            'requests_per_minute': len(recent_requests) / minutes
        }
    
    async def reset(self) -> None:
        """重置统计数据"""
        async with self._lock:
            self.metrics = PerformanceMetrics()
            self._request_history.clear()


class PerformanceOptimizer:
    """性能优化器主类"""
    
    def __init__(
        self,
        cache_max_size: int = 1000,
        cache_ttl: int = 3600,
        max_concurrent: int = 10
    ):
        self.cache = AdvancedCache(cache_max_size, cache_ttl)
        self.concurrency_controller = ConcurrencyController(max_concurrent)
        self.monitor = PerformanceMonitor()
        
        # 启动后台任务
        self._cleanup_task = None
        self._start_background_tasks()
    
    def _start_background_tasks(self) -> None:
        """启动后台任务"""
        try:
            # 只在有事件循环时启动后台任务
            loop = asyncio.get_running_loop()
            self._cleanup_task = loop.create_task(self._periodic_cleanup())
        except RuntimeError:
            # 没有运行的事件循环，跳过后台任务
            self._cleanup_task = None
    
    async def _periodic_cleanup(self) -> None:
        """定期清理任务"""
        while True:
            try:
                await asyncio.sleep(300)  # 每5分钟清理一次
                expired_count = await self.cache.cleanup_expired()
                if expired_count > 0:
                    logger.debug(f"Cleaned up {expired_count} expired cache entries")
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in periodic cleanup: {e}")
    
    def cached_async(
        self,
        ttl: Optional[int] = None,
        key_func: Optional[Callable] = None
    ):
        """异步函数缓存装饰器"""
        def decorator(func):
            async def wrapper(*args, **kwargs):
                # 生成缓存键
                if key_func:
                    cache_key = key_func(*args, **kwargs)
                else:
                    cache_key = self.cache._generate_key(func.__name__, *args, **kwargs)
                
                # 尝试从缓存获取
                cached_result = await self.cache.get(cache_key)
                if cached_result is not None:
                    await self.monitor.record_request_end(
                        cache_key, 0.0, True, cache_hit=True
                    )
                    return cached_result
                
                # 执行函数
                start_time = time.time()
                request_id = f"{func.__name__}_{int(start_time * 1000)}"
                
                await self.monitor.record_request_start(request_id)
                
                try:
                    result = await func(*args, **kwargs)
                    processing_time = time.time() - start_time
                    
                    # 缓存结果
                    await self.cache.set(cache_key, result, ttl)
                    
                    await self.monitor.record_request_end(
                        request_id, processing_time, True, cache_hit=False
                    )
                    
                    return result
                
                except Exception as e:
                    processing_time = time.time() - start_time
                    await self.monitor.record_request_end(
                        request_id, processing_time, False, cache_hit=False
                    )
                    raise
            
            return wrapper
        return decorator
    
    def rate_limited(self, max_concurrent: Optional[int] = None):
        """并发限制装饰器"""
        def decorator(func):
            async def wrapper(*args, **kwargs):
                task_id = f"{func.__name__}_{id(args)}_{id(kwargs)}"
                
                # 获取执行权限
                if not await self.concurrency_controller.acquire(task_id):
                    raise RuntimeError(f"Task {task_id} is already running")
                
                try:
                    # 创建任务
                    task = asyncio.create_task(func(*args, **kwargs))
                    await self.concurrency_controller.register_task(task_id, task)
                    
                    result = await task
                    return result
                
                finally:
                    self.concurrency_controller.release(task_id)
            
            return wrapper
        return decorator
    
    async def get_comprehensive_stats(self) -> Dict[str, Any]:
        """获取综合统计信息"""
        return {
            'cache': self.cache.get_stats(),
            'concurrency': self.concurrency_controller.get_stats(),
            'performance': self.monitor.get_metrics(),
            'recent_performance': self.monitor.get_recent_performance(5),
            'timestamp': datetime.now().isoformat()
        }
    
    async def optimize_config(self) -> Dict[str, Any]:
        """基于性能数据优化配置建议"""
        stats = await self.get_comprehensive_stats()
        suggestions = []
        
        # 缓存优化建议
        cache_hit_rate = stats['performance']['cache_hit_rate']
        if cache_hit_rate < 0.3:
            suggestions.append({
                'type': 'cache',
                'issue': 'Low cache hit rate',
                'suggestion': 'Consider increasing cache TTL or size',
                'current_hit_rate': cache_hit_rate
            })
        
        # 并发优化建议
        utilization = stats['concurrency']['utilization_rate']
        if utilization > 0.8:
            suggestions.append({
                'type': 'concurrency',
                'issue': 'High concurrency utilization',
                'suggestion': 'Consider increasing max_concurrent_requests',
                'current_utilization': utilization
            })
        
        # 性能优化建议
        avg_time = stats['performance']['avg_processing_time']
        if avg_time > 5.0:
            suggestions.append({
                'type': 'performance',
                'issue': 'High average processing time',
                'suggestion': 'Consider optimizing algorithms or adding more caching',
                'avg_processing_time': avg_time
            })
        
        return {
            'suggestions': suggestions,
            'stats': stats
        }
    
    async def shutdown(self) -> None:
        """关闭优化器"""
        if self._cleanup_task:
            self._cleanup_task.cancel()
            try:
                await self._cleanup_task
            except asyncio.CancelledError:
                pass


# 全局性能优化器实例
_global_optimizer: Optional[PerformanceOptimizer] = None


def get_performance_optimizer() -> PerformanceOptimizer:
    """获取全局性能优化器实例"""
    global _global_optimizer
    if _global_optimizer is None:
        _global_optimizer = PerformanceOptimizer()
    return _global_optimizer


def reset_performance_optimizer() -> None:
    """重置全局性能优化器"""
    global _global_optimizer
    if _global_optimizer:
        asyncio.create_task(_global_optimizer.shutdown())
    _global_optimizer = None