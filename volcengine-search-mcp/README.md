# 火山引擎融合信息搜索API MCP Server

基于火山引擎联网问答Agent的融合信息搜索API封装的MCP (Model Context Protocol) Server，支持Web搜索、Web搜索总结版和图片搜索。

## 功能特性

- **Web搜索**: 返回相关的网页信息，包括标题、摘要、链接等
- **Web搜索总结版**: 返回大模型提炼总结后的一段式内容
- **图片搜索**: 返回相关的图片信息，包括图片链接、尺寸、形状等
- **丰富的过滤选项**: 支持按站点、时间范围、内容类型等过滤
- **完整的API封装**: 完全遵循火山引擎官方API规范

## 安装要求

- Python 3.8+
- 火山引擎API Key（需要开通融合信息搜索服务）

## 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd volcengine-search-mcp
```

### 2. 创建虚拟环境并安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

pip install -r requirements.txt
```

### 3. 配置环境变量

复制环境变量示例文件并配置你的API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置你的火山引擎API Key：

```env
VOLCENGINE_API_KEY=your_actual_api_key_here
```

### 4. 运行MCP Server

```bash
python main.py
```

## 在Claude Desktop中配置

在Claude Desktop的配置文件中添加以下配置：

```json
{
  "mcpServers": {
    "volcengine-search": {
      "command": "python",
      "args": ["/path/to/volcengine-search-mcp/main.py"],
      "env": {
        "VOLCENGINE_API_KEY": "your_api_key_here"
      }
    }
  }
}
```

或者使用环境变量文件：

```json
{
  "mcpServers": {
    "volcengine-search": {
      "command": "python",
      "args": ["/path/to/volcengine-search-mcp/main.py"],
      "envFile": "/path/to/volcengine-search-mcp/.env"
    }
  }
}
```

## 可用工具

### 1. web_search
执行Web搜索，返回相关的网页信息。

**参数：**
- `query` (string, required): 搜索关键词，1-100个字符
- `count` (integer, optional): 返回结果数量，默认10，最多50
- `need_content` (boolean, optional): 是否仅返回有正文的结果
- `need_url` (boolean, optional): 是否仅返回原文链接的结果
- `sites` (string, optional): 指定搜索的站点范围，多个站点使用'|'分隔
- `block_hosts` (string, optional): 指定屏蔽的搜索Site，多个域名使用'|'分隔
- `need_summary` (boolean, optional): 是否需要精准摘要
- `time_range` (string, optional): 指定搜索的发文时间范围，可选值：OneDay, OneWeek, OneMonth, OneYear
- `custom_date_range` (string, optional): 自定义日期范围，格式：YYYY-MM-DD..YYYY-MM-DD
- `query_rewrite` (boolean, optional): 是否开启Query改写

### 2. web_search_summary
执行Web搜索并获取大模型总结版，返回提炼总结后的一段式内容。

**参数：**
- `query` (string, required): 搜索关键词，1-100个字符
- `count` (integer, optional): 返回结果数量，默认10，最多50
- `need_content` (boolean, optional): 是否仅返回有正文的结果
- `need_url` (boolean, optional): 是否仅返回原文链接的结果
- `sites` (string, optional): 指定搜索的站点范围，多个站点使用'|'分隔
- `block_hosts` (string, optional): 指定屏蔽的搜索Site，多个域名使用'|'分隔
- `time_range` (string, optional): 指定搜索的发文时间范围，可选值：OneDay, OneWeek, OneMonth, OneYear
- `custom_date_range` (string, optional): 自定义日期范围，格式：YYYY-MM-DD..YYYY-MM-DD
- `query_rewrite` (boolean, optional): 是否开启Query改写

### 3. image_search
执行图片搜索，返回相关的图片信息。

**参数：**
- `query` (string, required): 搜索关键词，1-100个字符
- `count` (integer, optional): 返回结果数量，最多5条
- `image_width_min` (integer, optional): 图片最小宽度
- `image_height_min` (integer, optional): 图片最小高度
- `image_width_max` (integer, optional): 图片最大宽度
- `image_height_max` (integer, optional): 图片最大高度
- `image_shapes` (array, optional): 允许的图片形状，可选值：横长方形, 竖长方形, 方形
- `query_rewrite` (boolean, optional): 是否开启Query改写

## 使用示例

### 示例1: 基本Web搜索
```json
{
  "query": "最新的AI技术发展",
  "count": 5
}
```

### 示例2: 带时间过滤的搜索
```json
{
  "query": "Python编程教程",
  "time_range": "OneMonth",
  "need_summary": true
}
```

### 示例3: 图片搜索
```json
{
  "query": "自然风景",
  "count": 3,
  "image_shapes": ["横长方形", "方形"]
}
```

### 示例4: 指定站点搜索
```json
{
  "query": "机器学习",
  "sites": "github.com|stackoverflow.com",
  "count": 10
}
```

## API限制

- **免费额度**: Web搜索和Web搜索总结版各享有5000次免费调用额度
- **接口限流**: 账号维度，默认5 QPS，可根据需要提工单扩容
- **查询长度**: 1~100个字符，过长会自动截断
- **结果数量**: Web搜索最多50条，图片搜索最多5条

## 开发说明

### 项目结构
```
volcengine-search-mcp/
├── main.py              # 主程序文件
├── requirements.txt     # 依赖包列表
├── .env.example        # 环境变量示例
├── README.md           # 说明文档
└── venv/               # 虚拟环境目录
```

### 数据模型
项目使用Pydantic进行数据验证和序列化，主要模型包括：
- `SearchRequest`: 搜索请求参数
- `SearchResponse`: 搜索响应
- `WebItem`: Web搜索结果项
- `ImageItem`: 图片搜索结果项
- `ChoiceItem`: 模型总结结果项

### 错误处理
- 网络错误：自动重试机制
- API错误：详细的错误信息返回
- 参数验证：严格的参数验证和类型检查

## 获取API Key

1. 访问 [火山引擎控制台](https://console.volcengine.com/)
2. 登录后进入"联网问答智能体"服务
3. 在左侧菜单选择"APIKey管理"
4. 点击"创建API Key"按钮
5. 填写名称并创建，保存好生成的API Key

## 许可证

MIT License

## 支持与反馈

如有问题或建议，请提交Issue或联系开发者。