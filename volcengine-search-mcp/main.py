#!/usr/bin/env python3
"""
火山引擎融合信息搜索API MCP Server
基于火山引擎联网问答Agent的融合信息搜索API
支持web搜索、web搜索总结版和图片搜索
"""

import os
import asyncio
from typing import Any, Dict, List, Optional
from enum import Enum
from datetime import datetime

import httpx
from pydantic import BaseModel, Field
import mcp.server
import mcp.server.stdio
from mcp.server import Server
from mcp.server import NotificationOptions
import mcp.types as types

# 环境变量配置
from dotenv import load_dotenv
load_dotenv()


class SearchType(str, Enum):
    """搜索类型枚举"""
    WEB = "web"
    WEB_SUMMARY = "web_summary"
    IMAGE = "image"


class TimeRange(str, Enum):
    """时间范围枚举"""
    ONE_DAY = "OneDay"
    ONE_WEEK = "OneWeek"
    ONE_MONTH = "OneMonth"
    ONE_YEAR = "OneYear"


class FilterParams(BaseModel):
    """过滤参数"""
    need_content: Optional[bool] = Field(default=False, description="是否仅返回有正文的结果")
    need_url: Optional[bool] = Field(default=False, description="是否仅返回原文链接的结果")
    sites: Optional[str] = Field(default=None, description="指定搜索的站点范围，多个站点使用'|'分隔")
    block_hosts: Optional[str] = Field(default=None, description="指定屏蔽的搜索Site，多个域名使用'|'分隔")
    image_width_min: Optional[int] = Field(default=None, description="图片最小宽度")
    image_height_min: Optional[int] = Field(default=None, description="图片最小高度")
    image_width_max: Optional[int] = Field(default=None, description="图片最大宽度")
    image_height_max: Optional[int] = Field(default=None, description="图片最大高度")
    image_shapes: Optional[List[str]] = Field(default=None, description="允许的图片形状")


class QueryControl(BaseModel):
    """查询控制参数"""
    query_rewrite: Optional[bool] = Field(default=False, description="是否开启Query改写")


class SearchRequest(BaseModel):
    """搜索请求参数"""
    query: str = Field(..., description="用户搜索query，1~100个字符")
    search_type: SearchType = Field(..., description="搜索类型：web、web_summary、image")
    count: Optional[int] = Field(default=10, ge=1, le=50, description="返回条数，最多50条")
    filter: Optional[FilterParams] = Field(default=None, description="过滤条件")
    need_summary: Optional[bool] = Field(default=False, description="是否需要精准摘要")
    time_range: Optional[TimeRange] = Field(default=None, description="指定搜索的发文时间")
    query_control: Optional[QueryControl] = Field(default=None, description="查询控制参数")
    custom_date_range: Optional[str] = Field(
        default=None, 
        description="自定义日期范围，格式：YYYY-MM-DD..YYYY-MM-DD"
    )


class WebItem(BaseModel):
    """Web搜索结果项"""
    id: str = Field(..., description="结果Id")
    sort_id: int = Field(..., description="排序Id")
    title: str = Field(..., description="标题")
    site_name: Optional[str] = Field(default=None, description="站点名")
    url: Optional[str] = Field(default=None, description="落地页")
    snippet: str = Field(..., description="普通摘要（100字左右的相关切片）")
    summary: Optional[str] = Field(default=None, description="精准摘要（300~500字左右经过模型处理的相关片段）")
    content: Optional[str] = Field(default=None, description="正文（引用站点正文）")
    publish_time: Optional[str] = Field(default=None, description="发布时间，ISO时间格式")
    logo_url: Optional[str] = Field(default=None, description="落地页IconUrl链接")
    rank_score: Optional[float] = Field(default=None, description="得分")
    auth_info_des: str = Field(..., description="权威度描述")
    auth_info_level: int = Field(..., description="权威度评级")


class ImageInfo(BaseModel):
    """图片信息"""
    url: str = Field(..., description="图片链接")
    width: Optional[int] = Field(default=None, description="宽")
    height: Optional[int] = Field(default=None, description="高")
    shape: str = Field(..., description="形状：横长方形、竖长方形、方形")


class ImageItem(BaseModel):
    """图片搜索结果项"""
    id: str = Field(..., description="结果Id")
    sort_id: int = Field(..., description="排序Id")
    title: Optional[str] = Field(default=None, description="标题")
    site_name: Optional[str] = Field(default=None, description="站点名")
    url: Optional[str] = Field(default=None, description="落地页")
    publish_time: Optional[str] = Field(default=None, description="发布时间，ISO时间格式")
    image: ImageInfo = Field(..., description="图片详情")
    rank_score: Optional[float] = Field(default=None, description="得分")


class ChoiceItem(BaseModel):
    """模型总结结果项"""
    delta: Optional[Dict[str, Any]] = Field(default=None, description="流式响应使用，包含增量更新内容")
    message: Optional[Dict[str, Any]] = Field(default=None, description="非流式响应使用，包含完整的回复消息")
    finish_reason: str = Field(..., description="生成终止的原因")
    index: int = Field(..., description="当前选择的索引编号")


class UsageInfo(BaseModel):
    """Token和时间使用量"""
    prompt_tokens: int = Field(..., description="本次请求中模型输入token数量")
    completion_tokens: int = Field(..., description="本次请求中模型输出的token数量")
    total_tokens: int = Field(..., description="本次请求消耗的总token数量")
    search_time_cost: int = Field(..., description="本次请求搜索耗时")
    first_token_time_cost: int = Field(..., description="本次请求首帧耗时")
    total_time_cost: int = Field(..., description="本次请求全部耗时")


class SearchResponse(BaseModel):
    """搜索响应"""
    result_count: int = Field(..., description="搜索到的结果数")
    web_results: Optional[List[WebItem]] = Field(default=None, description="Web搜索结果列表")
    image_results: Optional[List[ImageItem]] = Field(default=None, description="图片搜索结果列表")
    choices: Optional[List[ChoiceItem]] = Field(default=None, description="模型总结结果")
    usage: Optional[UsageInfo] = Field(default=None, description="Token和时间消耗量")
    search_context: Dict[str, Any] = Field(..., description="搜索上下文信息")
    time_cost: int = Field(..., description="耗时，毫秒")
    log_id: str = Field(..., description="日志Id")


class VolcengineSearchClient:
    """火山引擎搜索客户端"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("VOLCENGINE_API_KEY")
        if not self.api_key:
            raise ValueError("VOLCENGINE_API_KEY is required")
        
        self.base_url = "https://open.feedcoopapi.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def search(self, request: SearchRequest) -> SearchResponse:
        """执行搜索"""
        # 构建请求体
        request_data = {
            "Query": request.query,
            "SearchType": request.search_type.value,
            "Count": request.count
        }
        
        # 添加过滤条件
        if request.filter:
            filter_data = {}
            if request.filter.need_content is not None:
                filter_data["NeedContent"] = request.filter.need_content
            if request.filter.need_url is not None:
                filter_data["NeedUrl"] = request.filter.need_url
            if request.filter.sites:
                filter_data["Sites"] = request.filter.sites
            if request.filter.block_hosts:
                filter_data["BlockHosts"] = request.filter.block_hosts
            if request.filter.image_width_min is not None:
                filter_data["ImageWidthMin"] = request.filter.image_width_min
            if request.filter.image_height_min is not None:
                filter_data["ImageHeightMin"] = request.filter.image_height_min
            if request.filter.image_width_max is not None:
                filter_data["ImageWidthMax"] = request.filter.image_width_max
            if request.filter.image_height_max is not None:
                filter_data["ImageHeightMax"] = request.filter.image_height_max
            if request.filter.image_shapes:
                filter_data["ImageShapes"] = request.filter.image_shapes
            
            if filter_data:
                request_data["Filter"] = filter_data
        
        # 添加其他参数
        if request.need_summary is not None:
            request_data["NeedSummary"] = request.need_summary
        
        if request.time_range:
            request_data["TimeRange"] = request.time_range.value
        elif request.custom_date_range:
            request_data["TimeRange"] = request.custom_date_range
        
        if request.query_control:
            query_control_data = {}
            if request.query_control.query_rewrite is not None:
                query_control_data["QueryRewrite"] = request.query_control.query_rewrite
            
            if query_control_data:
                request_data["QueryControl"] = query_control_data
        
        # 发送请求
        try:
            response = await self.client.post(
                f"{self.base_url}/search_api/web_search",
                headers=self.headers,
                json=request_data
            )
            response.raise_for_status()
            
            result_data = response.json()
            
            # 解析响应
            if "Result" in result_data:
                result = result_data["Result"]
                
                # 解析Web结果
                web_results = None
                if "WebResults" in result and result["WebResults"]:
                    web_results = [
                        WebItem(
                            id=item.get("Id", ""),
                            sort_id=item.get("SortId", 0),
                            title=item.get("Title", ""),
                            site_name=item.get("SiteName"),
                            url=item.get("Url"),
                            snippet=item.get("Snippet", ""),
                            summary=item.get("Summary"),
                            content=item.get("Content"),
                            publish_time=item.get("PublishTime"),
                            logo_url=item.get("LogoUrl"),
                            rank_score=item.get("RankScore"),
                            auth_info_des=item.get("AuthInfoDes", ""),
                            auth_info_level=item.get("AuthInfoLevel", 0)
                        )
                        for item in result["WebResults"]
                    ]
                
                # 解析图片结果
                image_results = None
                if "ImageResults" in result and result["ImageResults"]:
                    image_results = [
                        ImageItem(
                            id=item.get("Id", ""),
                            sort_id=item.get("SortId", 0),
                            title=item.get("Title"),
                            site_name=item.get("SiteName"),
                            url=item.get("Url"),
                            publish_time=item.get("PublishTime"),
                            image=ImageInfo(
                                url=item.get("Image", {}).get("Url", ""),
                                width=item.get("Image", {}).get("Width"),
                                height=item.get("Image", {}).get("Height"),
                                shape=item.get("Image", {}).get("Shape", "")
                            ),
                            rank_score=item.get("RankScore")
                        )
                        for item in result["ImageResults"]
                    ]
                
                # 解析模型总结结果
                choices = None
                if "Choices" in result and result["Choices"]:
                    choices = [
                        ChoiceItem(
                            delta=item.get("Delta"),
                            message=item.get("Message"),
                            finish_reason=item.get("FinishReason", ""),
                            index=item.get("Index", 0)
                        )
                        for item in result["Choices"]
                    ]
                
                # 解析使用量
                usage = None
                if "Usage" in result and result["Usage"]:
                    usage_data = result["Usage"]
                    usage = UsageInfo(
                        prompt_tokens=usage_data.get("PromptTokens", 0),
                        completion_tokens=usage_data.get("CompletionTokens", 0),
                        total_tokens=usage_data.get("TotalTokens", 0),
                        search_time_cost=usage_data.get("SearchTimeCost", 0),
                        first_token_time_cost=usage_data.get("FirstTokenTimeCost", 0),
                        total_time_cost=usage_data.get("TotalTimeCost", 0)
                    )
                
                return SearchResponse(
                    result_count=result.get("ResultCount", 0),
                    web_results=web_results,
                    image_results=image_results,
                    choices=choices,
                    usage=usage,
                    search_context=result.get("SearchContext", {}),
                    time_cost=result.get("TimeCost", 0),
                    log_id=result.get("LogId", "")
                )
            else:
                raise ValueError("Invalid response format")
                
        except httpx.HTTPStatusError as e:
            raise Exception(f"HTTP error: {e.response.status_code} - {e.response.text}")
        except Exception as e:
            raise Exception(f"Search failed: {str(e)}")
    
    async def close(self):
        """关闭客户端"""
        await self.client.aclose()


class VolcengineSearchMCPServer:
    """火山引擎搜索MCP Server"""
    
    def __init__(self):
        self.server = Server("volcengine-search")
        self.search_client = None
        
        # 注册工具
        self.setup_tools()
    
    def setup_tools(self):
        """设置MCP工具"""
        
        @self.server.list_tools()
        async def list_tools() -> List[types.Tool]:
            return [
                types.Tool(
                    name="web_search",
                    description="执行Web搜索，返回相关的网页信息",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "搜索关键词，1-100个字符"
                            },
                            "count": {
                                "type": "integer",
                                "description": "返回结果数量，默认10，最多50",
                                "minimum": 1,
                                "maximum": 50
                            },
                            "need_content": {
                                "type": "boolean",
                                "description": "是否仅返回有正文的结果"
                            },
                            "need_url": {
                                "type": "boolean",
                                "description": "是否仅返回原文链接的结果"
                            },
                            "sites": {
                                "type": "string",
                                "description": "指定搜索的站点范围，多个站点使用'|'分隔"
                            },
                            "block_hosts": {
                                "type": "string",
                                "description": "指定屏蔽的搜索Site，多个域名使用'|'分隔"
                            },
                            "need_summary": {
                                "type": "boolean",
                                "description": "是否需要精准摘要"
                            },
                            "time_range": {
                                "type": "string",
                                "description": "指定搜索的发文时间范围",
                                "enum": ["OneDay", "OneWeek", "OneMonth", "OneYear"]
                            },
                            "custom_date_range": {
                                "type": "string",
                                "description": "自定义日期范围，格式：YYYY-MM-DD..YYYY-MM-DD"
                            },
                            "query_rewrite": {
                                "type": "boolean",
                                "description": "是否开启Query改写"
                            }
                        },
                        "required": ["query"]
                    }
                ),
                types.Tool(
                    name="web_search_summary",
                    description="执行Web搜索并获取大模型总结版，返回提炼总结后的一段式内容",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "搜索关键词，1-100个字符"
                            },
                            "count": {
                                "type": "integer",
                                "description": "返回结果数量，默认10，最多50",
                                "minimum": 1,
                                "maximum": 50
                            },
                            "need_content": {
                                "type": "boolean",
                                "description": "是否仅返回有正文的结果"
                            },
                            "need_url": {
                                "type": "boolean",
                                "description": "是否仅返回原文链接的结果"
                            },
                            "sites": {
                                "type": "string",
                                "description": "指定搜索的站点范围，多个站点使用'|'分隔"
                            },
                            "block_hosts": {
                                "type": "string",
                                "description": "指定屏蔽的搜索Site，多个域名使用'|'分隔"
                            },
                            "time_range": {
                                "type": "string",
                                "description": "指定搜索的发文时间范围",
                                "enum": ["OneDay", "OneWeek", "OneMonth", "OneYear"]
                            },
                            "custom_date_range": {
                                "type": "string",
                                "description": "自定义日期范围，格式：YYYY-MM-DD..YYYY-MM-DD"
                            },
                            "query_rewrite": {
                                "type": "boolean",
                                "description": "是否开启Query改写"
                            }
                        },
                        "required": ["query"]
                    }
                ),
                types.Tool(
                    name="image_search",
                    description="执行图片搜索，返回相关的图片信息",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "搜索关键词，1-100个字符"
                            },
                            "count": {
                                "type": "integer",
                                "description": "返回结果数量，最多5条",
                                "minimum": 1,
                                "maximum": 5
                            },
                            "image_width_min": {
                                "type": "integer",
                                "description": "图片最小宽度"
                            },
                            "image_height_min": {
                                "type": "integer",
                                "description": "图片最小高度"
                            },
                            "image_width_max": {
                                "type": "integer",
                                "description": "图片最大宽度"
                            },
                            "image_height_max": {
                                "type": "integer",
                                "description": "图片最大高度"
                            },
                            "image_shapes": {
                                "type": "array",
                                "description": "允许的图片形状",
                                "items": {
                                    "type": "string",
                                    "enum": ["横长方形", "竖长方形", "方形"]
                                }
                            },
                            "query_rewrite": {
                                "type": "boolean",
                                "description": "是否开启Query改写"
                            }
                        },
                        "required": ["query"]
                    }
                )
            ]
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Optional[Dict[str, Any]] = None) -> List[types.TextContent]:
            if not self.search_client:
                self.search_client = VolcengineSearchClient()
            
            arguments = arguments or {}
            
            try:
                # 根据工具名称构建请求
                if name == "web_search":
                    search_type = SearchType.WEB
                    need_summary = arguments.get("need_summary", False)
                elif name == "web_search_summary":
                    search_type = SearchType.WEB_SUMMARY
                    need_summary = True  # web_summary必须为true
                elif name == "image_search":
                    search_type = SearchType.IMAGE
                    need_summary = False
                else:
                    raise ValueError(f"Unknown tool: {name}")
                
                # 构建过滤参数
                filter_params = None
                if any(key in arguments for key in ["need_content", "need_url", "sites", "block_hosts", 
                                                   "image_width_min", "image_height_min", "image_width_max", 
                                                   "image_height_max", "image_shapes"]):
                    filter_params = FilterParams(
                        need_content=arguments.get("need_content"),
                        need_url=arguments.get("need_url"),
                        sites=arguments.get("sites"),
                        block_hosts=arguments.get("block_hosts"),
                        image_width_min=arguments.get("image_width_min"),
                        image_height_min=arguments.get("image_height_min"),
                        image_width_max=arguments.get("image_width_max"),
                        image_height_max=arguments.get("image_height_max"),
                        image_shapes=arguments.get("image_shapes")
                    )
                
                # 构建查询控制参数
                query_control = None
                if "query_rewrite" in arguments:
                    query_control = QueryControl(
                        query_rewrite=arguments.get("query_rewrite")
                    )
                
                # 构建搜索请求
                request = SearchRequest(
                    query=arguments["query"],
                    search_type=search_type,
                    count=arguments.get("count", 10),
                    filter=filter_params,
                    need_summary=need_summary,
                    time_range=arguments.get("time_range"),
                    custom_date_range=arguments.get("custom_date_range"),
                    query_control=query_control
                )
                
                # 执行搜索
                response = await self.search_client.search(request)
                
                # 格式化响应
                result_text = f"搜索完成！共找到 {response.result_count} 条结果，耗时 {response.time_cost}ms\n\n"
                
                if response.web_results:
                    result_text += "## Web搜索结果：\n\n"
                    for i, item in enumerate(response.web_results, 1):
                        result_text += f"### {i}. {item.title}\n"
                        result_text += f"- 来源：{item.site_name or '未知'}\n"
                        if item.url:
                            result_text += f"- 链接：{item.url}\n"
                        result_text += f"- 摘要：{item.snippet}\n"
                        if item.summary:
                            result_text += f"- 详细摘要：{item.summary[:200]}...\n"
                        result_text += f"- 发布时间：{item.publish_time or '未知'}\n"
                        result_text += f"- 权威度：{item.auth_info_des} (等级：{item.auth_info_level})\n\n"
                
                if response.image_results:
                    result_text += "## 图片搜索结果：\n\n"
                    for i, item in enumerate(response.image_results, 1):
                        result_text += f"### {i}. {item.title or '图片'}\n"
                        if item.site_name:
                            result_text += f"- 来源：{item.site_name}\n"
                        result_text += f"- 图片链接：{item.image.url}\n"
                        result_text += f"- 尺寸：{item.image.width or '未知'}x{item.image.height or '未知'}\n"
                        result_text += f"- 形状：{item.image.shape}\n\n"
                
                if response.choices:
                    result_text += "## 模型总结：\n\n"
                    for choice in response.choices:
                        if choice.message:
                            result_text += f"{choice.message.get('content', '')}\n"
                
                if response.usage:
                    result_text += f"\n## 使用统计：\n"
                    result_text += f"- 输入Token：{response.usage.prompt_tokens}\n"
                    result_text += f"- 输出Token：{response.usage.completion_tokens}\n"
                    result_text += f"- 总Token：{response.usage.total_tokens}\n"
                    result_text += f"- 搜索耗时：{response.usage.search_time_cost}ms\n"
                    result_text += f"- 首帧耗时：{response.usage.first_token_time_cost}ms\n"
                    result_text += f"- 总耗时：{response.usage.total_time_cost}ms\n"
                
                return [types.TextContent(type="text", text=result_text)]
                
            except Exception as e:
                error_msg = f"搜索失败：{str(e)}"
                return [types.TextContent(type="text", text=error_msg)]
    
    async def run(self):
        """运行MCP服务器"""
        async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                NotificationOptions(),
                self.server.create_initialization_options()
            )
    
    async def cleanup(self):
        """清理资源"""
        if self.search_client:
            await self.search_client.close()


async def main():
    """主函数"""
    server = VolcengineSearchMCPServer()
    try:
        await server.run()
    finally:
        await server.cleanup()


if __name__ == "__main__":
    asyncio.run(main())