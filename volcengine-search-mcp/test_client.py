#!/usr/bin/env python3
"""
火山引擎搜索MCP Server测试客户端
用于测试MCP服务器功能
"""

import asyncio
import sys
import os
from typing import Dict, Any

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import VolcengineSearchClient, SearchRequest, SearchType, FilterParams, QueryControl, TimeRange


async def test_web_search():
    """测试Web搜索"""
    print("测试Web搜索...")
    
    try:
        client = VolcengineSearchClient()
        
        request = SearchRequest(
            query="Python编程教程",
            search_type=SearchType.WEB,
            count=3,
            filter=FilterParams(
                need_content=False,
                need_url=True
            ),
            need_summary=True,
            time_range=TimeRange.ONE_YEAR,
            query_control=QueryControl(
                query_rewrite=False
            )
        )
        
        response = await client.search(request)
        
        print(f"搜索完成！共找到 {response.result_count} 条结果")
        print(f"耗时: {response.time_cost}ms")
        print(f"日志ID: {response.log_id}")
        
        if response.web_results:
            print(f"\n返回了 {len(response.web_results)} 条Web结果：")
            for i, item in enumerate(response.web_results, 1):
                print(f"\n{i}. {item.title}")
                print(f"   来源: {item.site_name}")
                print(f"   链接: {item.url}")
                print(f"   摘要: {item.snippet[:100]}...")
                if item.summary:
                    print(f"   详细摘要: {item.summary[:100]}...")
        
        await client.close()
        print("\nWeb搜索测试完成！")
        
    except Exception as e:
        print(f"Web搜索测试失败: {str(e)}")


async def test_image_search():
    """测试图片搜索"""
    print("\n测试图片搜索...")
    
    try:
        client = VolcengineSearchClient()
        
        request = SearchRequest(
            query="自然风景",
            search_type=SearchType.IMAGE,
            count=2,
            filter=FilterParams(
                image_shapes=["横长方形", "方形"]
            )
        )
        
        response = await client.search(request)
        
        print(f"搜索完成！共找到 {response.result_count} 条结果")
        print(f"耗时: {response.time_cost}ms")
        
        if response.image_results:
            print(f"\n返回了 {len(response.image_results)} 条图片结果：")
            for i, item in enumerate(response.image_results, 1):
                print(f"\n{i}. {item.title or '图片'}")
                print(f"   来源: {item.site_name}")
                print(f"   图片链接: {item.image.url}")
                print(f"   尺寸: {item.image.width}x{item.image.height}")
                print(f"   形状: {item.image.shape}")
        
        await client.close()
        print("\n图片搜索测试完成！")
        
    except Exception as e:
        print(f"图片搜索测试失败: {str(e)}")


async def test_summary_search():
    """测试总结版搜索"""
    print("\n测试Web搜索总结版...")
    
    try:
        client = VolcengineSearchClient()
        
        request = SearchRequest(
            query="人工智能最新发展",
            search_type=SearchType.WEB_SUMMARY,
            count=2,
            filter=FilterParams(
                need_url=True
            ),
            time_range=TimeRange.ONE_MONTH
        )
        
        response = await client.search(request)
        
        print(f"搜索完成！共找到 {response.result_count} 条结果")
        print(f"耗时: {response.time_cost}ms")
        
        if response.web_results:
            print(f"\n返回了 {len(response.web_results)} 条Web结果")
        
        if response.choices:
            print(f"\n模型总结结果：")
            for choice in response.choices:
                if choice.message:
                    print(f"内容: {choice.message.get('content', '')[:200]}...")
        
        if response.usage:
            print(f"\n使用统计：")
            print(f"输入Token: {response.usage.prompt_tokens}")
            print(f"输出Token: {response.usage.completion_tokens}")
            print(f"总Token: {response.usage.total_tokens}")
        
        await client.close()
        print("\n总结版搜索测试完成！")
        
    except Exception as e:
        print(f"总结版搜索测试失败: {str(e)}")


async def main():
    """主测试函数"""
    print("火山引擎搜索MCP Server测试客户端")
    print("=" * 50)
    
    # 检查环境变量
    api_key = os.getenv("VOLCENGINE_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("错误：请先设置VOLCENGINE_API_KEY环境变量")
        print("复制.env.example为.env并填写你的API Key")
        return
    
    # 运行测试
    await test_web_search()
    await test_image_search()
    await test_summary_search()
    
    print("\n所有测试完成！")


if __name__ == "__main__":
    # 加载环境变量
    from dotenv import load_dotenv
    load_dotenv()
    
    asyncio.run(main())