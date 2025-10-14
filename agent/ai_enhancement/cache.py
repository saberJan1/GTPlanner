"""
Caching system for AI Enhancement module
"""

import time
import hashlib
import json
import logging
from typing import Any, Optional, Dict, Tuple, Union
from dataclasses import dataclass, asdict
from threading import RLock
from collections import OrderedDict

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """缓存条目"""
    value: Any
    timestamp: float
    ttl: int  # Time to live in seconds
    access_count: int = 0
    last_access: float = 0.0
    
    def __post_init__(self):
        if self.last_access == 0.0:
            self.last_access = self.timestamp
    
    def is_expired(self) -> bool:
        """检查是否过期"""
        return time.time() - self.timestamp > self.ttl
    
    def access(self):
        """记录访问"""
        self.access_count += 1
        self.last_access = time.time()


class LRUCache:
    """LRU缓存实现"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self._lock = RLock()
        self._hits = 0
        self._misses = 0
    
    def _generate_key(self, key_data: Union[str, Dict, Tuple]) -> str:
        """生成缓存键"""
        if isinstance(key_data, str):
            return key_data
        
        # 对复杂数据结构生成哈希键
        if isinstance(key_data, dict):
            key_str = json.dumps(key_data, sort_keys=True, ensure_ascii=False)
        else:
            key_str = str(key_data)
        
        return hashlib.md5(key_str.encode('utf-8')).hexdigest()
    
    def get(self, key: Union[str, Dict, Tuple]) -> Optional[Any]:
        """获取缓存值"""
        cache_key = self._generate_key(key)
        
        with self._lock:
            if cache_key not in self._cache:
                self._misses += 1
                return None
            
            entry = self._cache[cache_key]
            
            # 检查是否过期
            if entry.is_expired():
                del self._cache[cache_key]
                self._misses += 1
                return None
            
            # 更新访问信息并移到末尾（最近使用）
            entry.access()
            self._cache.move_to_end(cache_key)
            self._hits += 1
            
            return entry.value
    
    def put(self, key: Union[str, Dict, Tuple], value: Any, ttl: Optional[int] = None):
        """设置缓存值"""
        cache_key = self._generate_key(key)
        ttl = ttl or self.default_ttl
        
        with self._lock:
            # 如果已存在，更新值
            if cache_key in self._cache:
                self._cache[cache_key] = CacheEntry(
                    value=value,
                    timestamp=time.time(),
                    ttl=ttl
                )
                self._cache.move_to_end(cache_key)
                return
            
            # 检查是否需要清理空间
            if len(self._cache) >= self.max_size:
                self._evict_lru()
            
            # 添加新条目
            self._cache[cache_key] = CacheEntry(
                value=value,
                timestamp=time.time(),
                ttl=ttl
            )
    
    def _evict_lru(self):
        """清理最少使用的条目"""
        if self._cache:
            # 移除最旧的条目
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
            logger.debug(f"Evicted LRU cache entry: {oldest_key}")
    
    def delete(self, key: Union[str, Dict, Tuple]):
        """删除缓存条目"""
        cache_key = self._generate_key(key)
        
        with self._lock:
            if cache_key in self._cache:
                del self._cache[cache_key]
    
    def clear(self):
        """清空缓存"""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0
    
    def cleanup_expired(self):
        """清理过期条目"""
        with self._lock:
            expired_keys = []
            for key, entry in self._cache.items():
                if entry.is_expired():
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self._cache[key]
            
            if expired_keys:
                logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        with self._lock:
            total_requests = self._hits + self._misses
            hit_rate = self._hits / total_requests if total_requests > 0 else 0.0
            
            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
                "total_requests": total_requests
            }
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """获取内存使用情况（估算）"""
        with self._lock:
            total_entries = len(self._cache)
            avg_key_size = sum(len(k.encode('utf-8')) for k in self._cache.keys()) / total_entries if total_entries > 0 else 0
            
            # 估算值大小（简化计算）
            estimated_value_size = 0
            for entry in list(self._cache.values())[:min(10, total_entries)]:  # 采样前10个
                try:
                    estimated_value_size += len(str(entry.value).encode('utf-8'))
                except:
                    estimated_value_size += 1000  # 默认估算
            
            avg_value_size = estimated_value_size / min(10, total_entries) if total_entries > 0 else 0
            estimated_total_size = total_entries * (avg_key_size + avg_value_size + 100)  # 100字节开销
            
            return {
                "total_entries": total_entries,
                "avg_key_size_bytes": avg_key_size,
                "avg_value_size_bytes": avg_value_size,
                "estimated_total_size_bytes": estimated_total_size,
                "estimated_total_size_mb": estimated_total_size / (1024 * 1024)
            }


class AIEnhancementCache:
    """AI增强模块专用缓存"""
    
    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        self._cache = LRUCache(max_size, default_ttl)
        self._enabled = True
    
    def enable(self):
        """启用缓存"""
        self._enabled = True
    
    def disable(self):
        """禁用缓存"""
        self._enabled = False
    
    def is_enabled(self) -> bool:
        """检查缓存是否启用"""
        return self._enabled
    
    # Intent Analysis Cache
    def get_intent_analysis(self, user_input: str, context: Dict) -> Optional[Any]:
        """获取意图分析缓存"""
        if not self._enabled:
            return None
        
        key = {
            "type": "intent_analysis",
            "input": user_input,
            "context_hash": hashlib.md5(str(context).encode()).hexdigest()
        }
        return self._cache.get(key)
    
    def cache_intent_analysis(self, user_input: str, context: Dict, result: Any, ttl: int = 1800):
        """缓存意图分析结果"""
        if not self._enabled:
            return
        
        key = {
            "type": "intent_analysis",
            "input": user_input,
            "context_hash": hashlib.md5(str(context).encode()).hexdigest()
        }
        self._cache.put(key, result, ttl)
    
    # Context Enhancement Cache
    def get_context_enhancement(self, intent: str, user_prefs: Dict, project_features: Dict) -> Optional[Any]:
        """获取上下文增强缓存"""
        if not self._enabled:
            return None
        
        key = {
            "type": "context_enhancement",
            "intent": intent,
            "user_prefs_hash": hashlib.md5(str(user_prefs).encode()).hexdigest(),
            "project_hash": hashlib.md5(str(project_features).encode()).hexdigest()
        }
        return self._cache.get(key)
    
    def cache_context_enhancement(self, intent: str, user_prefs: Dict, project_features: Dict, result: Any, ttl: int = 3600):
        """缓存上下文增强结果"""
        if not self._enabled:
            return
        
        key = {
            "type": "context_enhancement",
            "intent": intent,
            "user_prefs_hash": hashlib.md5(str(user_prefs).encode()).hexdigest(),
            "project_hash": hashlib.md5(str(project_features).encode()).hexdigest()
        }
        self._cache.put(key, result, ttl)
    
    # Quality Assessment Cache
    def get_quality_assessment(self, prompt: str, context: Dict) -> Optional[Any]:
        """获取质量评估缓存"""
        if not self._enabled:
            return None
        
        key = {
            "type": "quality_assessment",
            "prompt_hash": hashlib.md5(prompt.encode()).hexdigest(),
            "context_hash": hashlib.md5(str(context).encode()).hexdigest()
        }
        return self._cache.get(key)
    
    def cache_quality_assessment(self, prompt: str, context: Dict, result: Any, ttl: int = 1800):
        """缓存质量评估结果"""
        if not self._enabled:
            return
        
        key = {
            "type": "quality_assessment",
            "prompt_hash": hashlib.md5(prompt.encode()).hexdigest(),
            "context_hash": hashlib.md5(str(context).encode()).hexdigest()
        }
        self._cache.put(key, result, ttl)
    
    # User Preference Cache
    def get_user_preferences(self, user_id: str) -> Optional[Any]:
        """获取用户偏好缓存"""
        if not self._enabled:
            return None
        
        key = f"user_preferences_{user_id}"
        return self._cache.get(key)
    
    def cache_user_preferences(self, user_id: str, preferences: Any, ttl: int = 7200):
        """缓存用户偏好"""
        if not self._enabled:
            return
        
        key = f"user_preferences_{user_id}"
        self._cache.put(key, preferences, ttl)
    
    # Project Features Cache
    def get_project_features(self, project_context: Dict) -> Optional[Any]:
        """获取项目特征缓存"""
        if not self._enabled:
            return None
        
        key = {
            "type": "project_features",
            "context_hash": hashlib.md5(str(project_context).encode()).hexdigest()
        }
        return self._cache.get(key)
    
    def cache_project_features(self, project_context: Dict, features: Any, ttl: int = 3600):
        """缓存项目特征"""
        if not self._enabled:
            return
        
        key = {
            "type": "project_features",
            "context_hash": hashlib.md5(str(project_context).encode()).hexdigest()
        }
        self._cache.put(key, features, ttl)
    
    # Recommendation Cache
    def get_recommendations(self, context: Dict, preferences: Dict) -> Optional[Any]:
        """获取推荐缓存"""
        if not self._enabled:
            return None
        
        key = {
            "type": "recommendations",
            "context_hash": hashlib.md5(str(context).encode()).hexdigest(),
            "prefs_hash": hashlib.md5(str(preferences).encode()).hexdigest()
        }
        return self._cache.get(key)
    
    def cache_recommendations(self, context: Dict, preferences: Dict, recommendations: Any, ttl: int = 1800):
        """缓存推荐结果"""
        if not self._enabled:
            return
        
        key = {
            "type": "recommendations",
            "context_hash": hashlib.md5(str(context).encode()).hexdigest(),
            "prefs_hash": hashlib.md5(str(preferences).encode()).hexdigest()
        }
        self._cache.put(key, recommendations, ttl)
    
    # Cache Management
    def clear(self):
        """清空缓存"""
        self._cache.clear()
    
    def cleanup_expired(self):
        """清理过期条目"""
        self._cache.cleanup_expired()
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        stats = self._cache.get_stats()
        stats["enabled"] = self._enabled
        return stats
    
    def get_memory_usage(self) -> Dict[str, Any]:
        """获取内存使用情况"""
        return self._cache.get_memory_usage()


# 全局缓存实例
_global_cache: Optional[AIEnhancementCache] = None


def get_cache() -> AIEnhancementCache:
    """获取全局缓存实例"""
    global _global_cache
    if _global_cache is None:
        _global_cache = AIEnhancementCache()
    return _global_cache


def configure_cache(max_size: int = 1000, default_ttl: int = 3600, enabled: bool = True):
    """配置全局缓存"""
    global _global_cache
    _global_cache = AIEnhancementCache(max_size, default_ttl)
    if not enabled:
        _global_cache.disable()


def clear_cache():
    """清空全局缓存"""
    cache = get_cache()
    cache.clear()


def get_cache_stats() -> Dict[str, Any]:
    """获取缓存统计信息"""
    cache = get_cache()
    return cache.get_stats()


def cleanup_cache():
    """清理过期缓存"""
    cache = get_cache()
    cache.cleanup_expired()


if __name__ == "__main__":
    # 测试缓存功能
    cache = AIEnhancementCache(max_size=100, default_ttl=60)
    
    # 测试基本功能
    cache.cache_intent_analysis("test input", {"context": "test"}, {"intent": "test_intent"})
    result = cache.get_intent_analysis("test input", {"context": "test"})
    print(f"Cached result: {result}")
    
    # 测试统计信息
    stats = cache.get_stats()
    print(f"Cache stats: {stats}")
    
    memory_usage = cache.get_memory_usage()
    print(f"Memory usage: {memory_usage}")