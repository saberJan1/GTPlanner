"""
Utility functions for AI Enhancement module
"""

import re
import time
import logging
import functools
from typing import List, Dict, Any, Optional, Callable, Union, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta
import hashlib
import json

logger = logging.getLogger(__name__)


@dataclass
class PerformanceMetrics:
    """性能指标"""
    function_name: str
    execution_time_ms: float
    memory_usage_mb: Optional[float] = None
    cache_hit: bool = False
    error_occurred: bool = False
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()


class PerformanceMonitor:
    """性能监控器"""
    
    def __init__(self):
        self._metrics: List[PerformanceMetrics] = []
        self._enabled = True
    
    def enable(self):
        """启用性能监控"""
        self._enabled = True
    
    def disable(self):
        """禁用性能监控"""
        self._enabled = False
    
    def record_metric(self, metric: PerformanceMetrics):
        """记录性能指标"""
        if self._enabled:
            self._metrics.append(metric)
            
            # 保持最近1000条记录
            if len(self._metrics) > 1000:
                self._metrics = self._metrics[-1000:]
    
    def get_metrics(self, function_name: Optional[str] = None, 
                   hours: int = 24) -> List[PerformanceMetrics]:
        """获取性能指标"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        filtered_metrics = [
            m for m in self._metrics 
            if m.timestamp >= cutoff_time
        ]
        
        if function_name:
            filtered_metrics = [
                m for m in filtered_metrics 
                if m.function_name == function_name
            ]
        
        return filtered_metrics
    
    def get_summary(self, function_name: Optional[str] = None, 
                   hours: int = 24) -> Dict[str, Any]:
        """获取性能摘要"""
        metrics = self.get_metrics(function_name, hours)
        
        if not metrics:
            return {"total_calls": 0}
        
        execution_times = [m.execution_time_ms for m in metrics]
        cache_hits = sum(1 for m in metrics if m.cache_hit)
        errors = sum(1 for m in metrics if m.error_occurred)
        
        return {
            "total_calls": len(metrics),
            "avg_execution_time_ms": sum(execution_times) / len(execution_times),
            "min_execution_time_ms": min(execution_times),
            "max_execution_time_ms": max(execution_times),
            "cache_hit_rate": cache_hits / len(metrics),
            "error_rate": errors / len(metrics),
            "total_cache_hits": cache_hits,
            "total_errors": errors
        }


# 全局性能监控器
_performance_monitor = PerformanceMonitor()


def get_performance_monitor() -> PerformanceMonitor:
    """获取性能监控器"""
    return _performance_monitor


def performance_monitor(func: Callable) -> Callable:
    """性能监控装饰器"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        error_occurred = False
        cache_hit = kwargs.pop('_cache_hit', False)
        
        try:
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            error_occurred = True
            raise
        finally:
            end_time = time.time()
            execution_time_ms = (end_time - start_time) * 1000
            
            metric = PerformanceMetrics(
                function_name=func.__name__,
                execution_time_ms=execution_time_ms,
                cache_hit=cache_hit,
                error_occurred=error_occurred
            )
            
            _performance_monitor.record_metric(metric)
            
            if execution_time_ms > 1000:  # 超过1秒记录警告
                logger.warning(f"Slow execution: {func.__name__} took {execution_time_ms:.2f}ms")
    
    return wrapper


def timing_decorator(func: Callable) -> Callable:
    """简单的计时装饰器"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            end_time = time.time()
            execution_time = (end_time - start_time) * 1000
            logger.debug(f"{func.__name__} executed in {execution_time:.2f}ms")
    
    return wrapper


class TextProcessor:
    """文本处理工具"""
    
    @staticmethod
    def clean_text(text: str) -> str:
        """清理文本"""
        if not text:
            return ""
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text.strip())
        
        # 移除特殊字符（保留基本标点）
        text = re.sub(r'[^\w\s\.\,\!\?\;\:\-\(\)\[\]\{\}\"\'\/\\]', '', text)
        
        return text
    
    @staticmethod
    def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
        """提取关键词"""
        if not text:
            return []
        
        # 简单的关键词提取（基于词频）
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        
        # 过滤常见停用词
        stop_words = {
            'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with',
            'by', 'from', 'up', 'about', 'into', 'through', 'during', 'before',
            'after', 'above', 'below', 'between', 'among', 'this', 'that', 'these',
            'those', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have',
            'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
            'may', 'might', 'must', 'can', 'shall'
        }
        
        filtered_words = [word for word in words if word not in stop_words]
        
        # 计算词频
        word_freq = {}
        for word in filtered_words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # 按频率排序并返回前N个
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:max_keywords]]
    
    @staticmethod
    def calculate_text_similarity(text1: str, text2: str) -> float:
        """计算文本相似度（简单的Jaccard相似度）"""
        if not text1 or not text2:
            return 0.0
        
        words1 = set(re.findall(r'\b\w+\b', text1.lower()))
        words2 = set(re.findall(r'\b\w+\b', text2.lower()))
        
        if not words1 and not words2:
            return 1.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    @staticmethod
    def detect_language(text: str) -> str:
        """检测文本语言（简单实现）"""
        if not text:
            return "unknown"
        
        # 简单的语言检测基于字符特征
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff]', text))
        english_chars = len(re.findall(r'[a-zA-Z]', text))
        total_chars = len(text.replace(' ', ''))
        
        if total_chars == 0:
            return "unknown"
        
        chinese_ratio = chinese_chars / total_chars
        english_ratio = english_chars / total_chars
        
        if chinese_ratio > 0.3:
            return "zh"
        elif english_ratio > 0.5:
            return "en"
        else:
            return "mixed"
    
    @staticmethod
    def truncate_text(text: str, max_length: int = 1000, suffix: str = "...") -> str:
        """截断文本"""
        if not text or len(text) <= max_length:
            return text
        
        return text[:max_length - len(suffix)] + suffix
    
    @staticmethod
    def normalize_whitespace(text: str) -> str:
        """标准化空白字符"""
        if not text:
            return ""
        
        # 将所有空白字符标准化为单个空格
        return re.sub(r'\s+', ' ', text.strip())


class DataValidator:
    """数据验证工具"""
    
    @staticmethod
    def validate_user_input(user_input: str) -> Tuple[bool, str]:
        """验证用户输入"""
        if not user_input:
            return False, "用户输入不能为空"
        
        if len(user_input.strip()) < 3:
            return False, "用户输入过短，至少需要3个字符"
        
        if len(user_input) > 10000:
            return False, "用户输入过长，最多支持10000个字符"
        
        # 检查是否包含恶意内容（简单检查）
        malicious_patterns = [
            r'<script[^>]*>.*?</script>',
            r'javascript:',
            r'on\w+\s*=',
            r'eval\s*\(',
            r'exec\s*\('
        ]
        
        for pattern in malicious_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                return False, "用户输入包含潜在的恶意内容"
        
        return True, "验证通过"
    
    @staticmethod
    def validate_context(context: Dict[str, Any]) -> Tuple[bool, str]:
        """验证上下文数据"""
        if not isinstance(context, dict):
            return False, "上下文必须是字典类型"
        
        # 检查上下文大小
        try:
            context_str = json.dumps(context, ensure_ascii=False)
            if len(context_str) > 100000:  # 100KB限制
                return False, "上下文数据过大，超过100KB限制"
        except (TypeError, ValueError) as e:
            return False, f"上下文数据序列化失败: {str(e)}"
        
        return True, "验证通过"
    
    @staticmethod
    def validate_config(config: Dict[str, Any]) -> Tuple[bool, str]:
        """验证配置数据"""
        if not isinstance(config, dict):
            return False, "配置必须是字典类型"
        
        # 检查必需的配置项
        required_fields = ["enable_prompt_optimization", "enable_context_awareness"]
        for field in required_fields:
            if field not in config:
                return False, f"缺少必需的配置项: {field}"
        
        return True, "验证通过"


class HashGenerator:
    """哈希生成工具"""
    
    @staticmethod
    def generate_content_hash(content: Union[str, Dict, List]) -> str:
        """生成内容哈希"""
        if isinstance(content, str):
            content_str = content
        else:
            content_str = json.dumps(content, sort_keys=True, ensure_ascii=False)
        
        return hashlib.md5(content_str.encode('utf-8')).hexdigest()
    
    @staticmethod
    def generate_cache_key(prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [prefix]
        
        # 添加位置参数
        for arg in args:
            if isinstance(arg, (str, int, float, bool)):
                key_parts.append(str(arg))
            else:
                key_parts.append(HashGenerator.generate_content_hash(arg))
        
        # 添加关键字参数
        if kwargs:
            sorted_kwargs = sorted(kwargs.items())
            for key, value in sorted_kwargs:
                if isinstance(value, (str, int, float, bool)):
                    key_parts.append(f"{key}:{value}")
                else:
                    key_parts.append(f"{key}:{HashGenerator.generate_content_hash(value)}")
        
        return "_".join(key_parts)


class RetryHandler:
    """重试处理工具"""
    
    @staticmethod
    def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0, 
                          backoff_factor: float = 2.0, 
                          exceptions: Tuple = (Exception,)):
        """带退避的重试装饰器"""
        def decorator(func: Callable) -> Callable:
            @functools.wraps(func)
            def wrapper(*args, **kwargs):
                last_exception = None
                
                for attempt in range(max_retries + 1):
                    try:
                        return func(*args, **kwargs)
                    except exceptions as e:
                        last_exception = e
                        
                        if attempt == max_retries:
                            logger.error(f"Function {func.__name__} failed after {max_retries} retries: {str(e)}")
                            raise
                        
                        delay = base_delay * (backoff_factor ** attempt)
                        logger.warning(f"Function {func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}), retrying in {delay:.2f}s: {str(e)}")
                        time.sleep(delay)
                
                raise last_exception
            
            return wrapper
        return decorator


# 工具函数
def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """安全的JSON解析"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError, ValueError) as e:
        logger.warning(f"JSON parsing failed: {str(e)}")
        return default


def safe_get_nested(data: Dict, keys: List[str], default: Any = None) -> Any:
    """安全获取嵌套字典值"""
    try:
        current = data
        for key in keys:
            current = current[key]
        return current
    except (KeyError, TypeError, AttributeError):
        return default


def format_duration(seconds: float) -> str:
    """格式化持续时间"""
    if seconds < 1:
        return f"{seconds * 1000:.1f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}m {remaining_seconds:.1f}s"
    else:
        hours = int(seconds // 3600)
        remaining_minutes = int((seconds % 3600) // 60)
        return f"{hours}h {remaining_minutes}m"


def get_memory_usage() -> Dict[str, float]:
    """获取内存使用情况（简化版）"""
    try:
        import psutil
        process = psutil.Process()
        memory_info = process.memory_info()
        
        return {
            "rss_mb": memory_info.rss / 1024 / 1024,
            "vms_mb": memory_info.vms / 1024 / 1024,
            "percent": process.memory_percent()
        }
    except ImportError:
        return {"error": "psutil not available"}
    except Exception as e:
        return {"error": str(e)}


if __name__ == "__main__":
    # 测试工具函数
    text_processor = TextProcessor()
    
    # 测试文本处理
    sample_text = "This is a sample text for testing the text processing utilities."
    keywords = text_processor.extract_keywords(sample_text)
    print(f"Keywords: {keywords}")
    
    language = text_processor.detect_language(sample_text)
    print(f"Language: {language}")
    
    # 测试性能监控
    @performance_monitor
    def test_function():
        time.sleep(0.1)
        return "test result"
    
    result = test_function()
    print(f"Function result: {result}")
    
    # 获取性能摘要
    summary = get_performance_monitor().get_summary("test_function")
    print(f"Performance summary: {summary}")