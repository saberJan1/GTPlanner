#!/usr/bin/env python3
"""
AI Enhancement Performance Optimization Tests

测试AI增强功能的性能优化特性，包括缓存、并发控制和性能监控。
"""

import asyncio
import time
import sys
import os
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_performance_optimizer_import():
    """测试性能优化器模块导入"""
    print("测试性能优化器模块导入...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import (
            PerformanceOptimizer,
            AdvancedCache,
            ConcurrencyController,
            PerformanceMonitor,
            get_performance_optimizer,
            reset_performance_optimizer
        )
        print("✓ 性能优化器模块导入成功")
        return True
    except ImportError as e:
        print(f"✗ 性能优化器模块导入失败: {e}")
        return False

async def test_advanced_cache():
    """测试高级缓存功能"""
    print("\n测试高级缓存功能...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import AdvancedCache
        
        cache = AdvancedCache(max_size=5, default_ttl=1)
        
        # 测试基本缓存操作
        await cache.set("key1", "value1")
        result = await cache.get("key1")
        assert result == "value1", f"Expected 'value1', got {result}"
        
        # 测试TTL过期
        await cache.set("key2", "value2", ttl=1)
        await asyncio.sleep(1.1)  # 等待过期
        expired_result = await cache.get("key2")
        assert expired_result is None, f"Expected None for expired key, got {expired_result}"
        
        # 测试LRU清理
        for i in range(6):  # 超过max_size
            await cache.set(f"key{i}", f"value{i}")
        
        # 检查缓存大小
        stats = cache.get_stats()
        assert stats['size'] <= 5, f"Cache size should be <= 5, got {stats['size']}"
        
        # 测试清理过期条目
        await cache.set("temp1", "temp_value1", ttl=1)
        await cache.set("temp2", "temp_value2", ttl=1)
        await asyncio.sleep(1.1)
        cleaned_count = await cache.cleanup_expired()
        assert cleaned_count >= 0, f"Cleaned count should be >= 0, got {cleaned_count}"
        
        print("✓ 高级缓存功能测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 高级缓存功能测试失败: {e}")
        return False

async def test_concurrency_controller():
    """测试并发控制器"""
    print("\n测试并发控制器...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import ConcurrencyController
        
        controller = ConcurrencyController(max_concurrent=2)
        
        # 测试获取执行权限
        acquired1 = await controller.acquire("task1")
        assert acquired1 == True, "Should acquire permission for task1"
        
        acquired2 = await controller.acquire("task2")
        assert acquired2 == True, "Should acquire permission for task2"
        
        # 测试超出限制
        acquired3 = await controller.acquire("task3")
        assert acquired3 == False, "Should not acquire permission for task3 (limit exceeded)"
        
        # 测试释放权限
        controller.release("task1")
        
        # 现在应该可以获取新的权限
        acquired4 = await controller.acquire("task4")
        assert acquired4 == True, "Should acquire permission for task4 after release"
        
        # 测试统计信息
        stats = controller.get_stats()
        assert 'max_concurrent' in stats, "Stats should contain max_concurrent"
        assert 'active_tasks' in stats, "Stats should contain active_tasks"
        
        print("✓ 并发控制器测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 并发控制器测试失败: {e}")
        return False

async def test_performance_monitor():
    """测试性能监控器"""
    print("\n测试性能监控器...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import PerformanceMonitor
        
        monitor = PerformanceMonitor()
        
        # 测试请求记录
        await monitor.record_request_start("req1")
        await asyncio.sleep(0.1)  # 模拟处理时间
        await monitor.record_request_end("req1", 0.1, success=True, cache_hit=False)
        
        await monitor.record_request_start("req2")
        await asyncio.sleep(0.05)
        await monitor.record_request_end("req2", 0.05, success=True, cache_hit=True)
        
        # 测试指标获取
        metrics = monitor.get_metrics()
        assert metrics['total_requests'] == 2, f"Expected 2 requests, got {metrics['total_requests']}"
        assert metrics['cache_hits'] == 1, f"Expected 1 cache hit, got {metrics['cache_hits']}"
        assert metrics['cache_misses'] == 1, f"Expected 1 cache miss, got {metrics['cache_misses']}"
        
        # 测试最近性能数据
        recent_perf = monitor.get_recent_performance(1)
        assert recent_perf['request_count'] == 2, f"Expected 2 recent requests, got {recent_perf['request_count']}"
        
        print("✓ 性能监控器测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 性能监控器测试失败: {e}")
        return False

async def test_performance_optimizer_decorators():
    """测试性能优化器装饰器"""
    print("\n测试性能优化器装饰器...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import PerformanceOptimizer
        
        optimizer = PerformanceOptimizer(cache_max_size=10, max_concurrent=2)
        
        # 测试缓存装饰器
        call_count = 0
        
        @optimizer.cached_async(ttl=60)
        async def expensive_function(x, y):
            nonlocal call_count
            call_count += 1
            await asyncio.sleep(0.1)  # 模拟耗时操作
            return x + y
        
        # 第一次调用
        result1 = await expensive_function(1, 2)
        assert result1 == 3, f"Expected 3, got {result1}"
        assert call_count == 1, f"Expected 1 call, got {call_count}"
        
        # 第二次调用（应该使用缓存）
        result2 = await expensive_function(1, 2)
        assert result2 == 3, f"Expected 3, got {result2}"
        assert call_count == 1, f"Expected 1 call (cached), got {call_count}"
        
        # 测试并发限制装饰器
        concurrent_calls = 0
        max_concurrent_calls = 0
        
        @optimizer.rate_limited()
        async def concurrent_function(delay):
            nonlocal concurrent_calls, max_concurrent_calls
            concurrent_calls += 1
            max_concurrent_calls = max(max_concurrent_calls, concurrent_calls)
            await asyncio.sleep(delay)
            concurrent_calls -= 1
            return "done"
        
        # 启动多个并发任务
        tasks = [
            asyncio.create_task(concurrent_function(0.2))
            for _ in range(5)
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 检查结果
        successful_results = [r for r in results if r == "done"]
        error_results = [r for r in results if isinstance(r, Exception)]
        
        # 应该有一些成功的结果和一些因为并发限制而失败的结果
        assert len(successful_results) > 0, "Should have some successful results"
        assert max_concurrent_calls <= 2, f"Max concurrent should be <= 2, got {max_concurrent_calls}"
        
        print("✓ 性能优化器装饰器测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 性能优化器装饰器测试失败: {e}")
        return False

async def test_comprehensive_stats():
    """测试综合统计信息"""
    print("\n测试综合统计信息...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import get_performance_optimizer
        
        optimizer = get_performance_optimizer()
        
        # 执行一些操作来生成统计数据
        @optimizer.cached_async(ttl=60)
        async def test_function(x):
            await asyncio.sleep(0.01)
            return x * 2
        
        # 执行多次调用
        for i in range(5):
            await test_function(i)
        
        # 再次调用相同参数（应该命中缓存）
        await test_function(0)
        await test_function(1)
        
        # 获取综合统计
        stats = await optimizer.get_comprehensive_stats()
        
        # 验证统计结构
        assert 'cache' in stats, "Stats should contain cache info"
        assert 'concurrency' in stats, "Stats should contain concurrency info"
        assert 'performance' in stats, "Stats should contain performance info"
        assert 'recent_performance' in stats, "Stats should contain recent performance info"
        assert 'timestamp' in stats, "Stats should contain timestamp"
        
        # 验证性能数据
        perf_stats = stats['performance']
        assert perf_stats['total_requests'] > 0, "Should have processed some requests"
        
        print("✓ 综合统计信息测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 综合统计信息测试失败: {e}")
        return False

async def test_optimization_suggestions():
    """测试优化建议功能"""
    print("\n测试优化建议功能...")
    
    try:
        from agent.ai_enhancement.performance_optimizer import PerformanceOptimizer
        
        optimizer = PerformanceOptimizer()
        
        # 模拟一些性能数据
        for i in range(10):
            await optimizer.monitor.record_request_start(f"req_{i}")
            await optimizer.monitor.record_request_end(
                f"req_{i}", 
                0.1 + (i * 0.5),  # 递增的处理时间
                success=True, 
                cache_hit=(i % 3 == 0)  # 低缓存命中率
            )
        
        # 获取优化建议
        optimization_result = await optimizer.optimize_config()
        
        assert 'suggestions' in optimization_result, "Should contain suggestions"
        assert 'stats' in optimization_result, "Should contain stats"
        
        suggestions = optimization_result['suggestions']
        
        # 应该有关于低缓存命中率的建议
        cache_suggestions = [s for s in suggestions if s['type'] == 'cache']
        assert len(cache_suggestions) > 0, "Should have cache optimization suggestions"
        
        print("✓ 优化建议功能测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 优化建议功能测试失败: {e}")
        return False

async def test_integration_with_ai_enhancement():
    """测试与AI增强功能的集成"""
    print("\n测试与AI增强功能的集成...")
    
    try:
        from agent.ai_enhancement.integration import get_integrator
        from agent.context_types import AgentContext, Message
        from datetime import datetime
        
        integrator = get_integrator()
        
        # 创建测试上下文
        context = AgentContext(
            messages=[
                Message(
                    role="user",
                    content="测试消息",
                    timestamp=datetime.now()
                )
            ],
            metadata={}
        )
        
        # 测试增强用户输入（应该使用性能优化）
        result = await integrator.enhance_user_input(
            "优化这个Python函数的性能",
            context
        )
        
        assert hasattr(result, 'original_input'), "Result should have original_input"
        assert hasattr(result, 'enhanced_input'), "Result should have enhanced_input"
        assert hasattr(result, 'processing_time'), "Result should have processing_time"
        
        # 测试相同输入的缓存效果
        start_time = time.time()
        cached_result = await integrator.enhance_user_input(
            "优化这个Python函数的性能",
            context
        )
        cached_time = time.time() - start_time
        
        # 缓存的调用应该更快
        assert cached_time < result.processing_time, "Cached call should be faster"
        
        # 测试性能统计
        perf_stats = await integrator.get_performance_stats()
        assert 'enhancement_stats' in perf_stats, "Should contain enhancement stats"
        assert 'optimizer_stats' in perf_stats, "Should contain optimizer stats"
        
        print("✓ 与AI增强功能的集成测试通过")
        return True
        
    except Exception as e:
        print(f"✗ 与AI增强功能的集成测试失败: {e}")
        return False

async def main():
    """运行所有测试"""
    print("开始AI增强性能优化测试...")
    print("=" * 50)
    
    tests = [
        test_performance_optimizer_import,
        test_advanced_cache,
        test_concurrency_controller,
        test_performance_monitor,
        test_performance_optimizer_decorators,
        test_comprehensive_stats,
        test_optimization_suggestions,
        test_integration_with_ai_enhancement
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if asyncio.iscoroutinefunction(test):
                result = await test()
            else:
                result = test()
            
            if result:
                passed += 1
        except Exception as e:
            print(f"✗ 测试 {test.__name__} 发生异常: {e}")
    
    print("\n" + "=" * 50)
    print(f"测试完成: {passed}/{total} 通过")
    
    if passed == total:
        print("🎉 所有性能优化测试通过！")
        return 0
    else:
        print("❌ 部分测试失败")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())