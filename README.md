# 旅游智能助手

一个基于大语言模型的旅游智能助手，提供个性化旅游推荐、偏好设置和用户反馈功能。

## 主要功能

- **旅游景点推荐**：根据用户输入和偏好提供个性化旅游推荐
- **偏好设置**：用户可以设置景点类型、预算范围等偏好
- **用户反馈**：收集用户对推荐结果的反馈，自动调整推荐策略
- **天气查询**：提供旅游目的地的天气信息

## 技术栈

- **后端**：FastAPI、Python
- **大语言模型**：OpenAI API
- **前端**：HTML、CSS、JavaScript

## 项目结构

```
tourism_agent/
├── api.py              # FastAPI接口定义
├── main.py             # 核心业务逻辑
├── models/
│   └── model.py        # LLM客户端
├── tool/
│   ├── tools.py        # 工具函数（天气查询等）
│   └── get_api.py      # API密钥配置
├── config/
│   └── prompt.py       # 系统提示词
├── memory/             # 用户记忆管理
├── frontend/           # 前端页面
│   ├── index.html
│   └── styles.css
├── requirements.txt    # 依赖列表
└── README.md           # 项目说明
```

## 安装步骤

### 1. 克隆项目

```bash
git clone <项目地址>
cd tourism_agent
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API密钥

在`tool/get_api.py`文件中配置OpenAI API密钥和URL：

```python
OPENAI_API_KEY = "your_api_key"
OPENAI_API_URL = "your_api_url"
```

## 使用说明

### 1. 启动API服务器

```bash
python api.py
```

服务器将在 `http://localhost:8000` 启动。

### 2. 访问前端页面

打开 `frontend/index.html` 文件，即可使用旅游智能助手的前端界面。

### 3. 设置偏好

在左侧偏好设置区域，您可以：
- 选择景点类型
- 设置预算范围
- 提供特殊需求
- 查看和修改反馈

### 4. 获取推荐

在右侧输入区域，输入您的旅游需求（例如："我想去北京旅游"），系统将根据您的偏好提供个性化推荐。

## API接口说明

### POST /chat

处理用户聊天消息，返回旅游推荐结果。

**请求体：**
```json
{
  "message": "我想去北京旅游"
}
```

**响应：**
```json
{
  "content": "推荐结果...",
  "observation": "观察结果..."
}
```

### POST /update_preferences

更新用户偏好设置。

**请求体：**
```json
{
  "attraction_type": "自然景观",
  "budget": "3000",
  "special_needs": ["无障碍设施"]
}
```

**响应：**
```json
{
  "status": "success",
  "message": "偏好设置已更新"
}
```

### POST /feedback

提交用户对推荐结果的反馈。

**请求体：**
```json
{
  "feedback": "accept"
}
```

**响应：**
```json
{
  "status": "success",
  "message": "反馈已提交"
}
```

### GET /get_preferences

获取当前用户偏好设置。

**响应：**
```json
{
  "status": "success",
  "preferences": {
    "attraction_type": "自然景观",
    "budget": "3000",
    "special_needs": ["无障碍设施"]
  }
}
```

## 反馈机制

- 接受推荐：重置拒绝计数
- 拒绝推荐：增加拒绝计数
- 连续拒绝多次：自动调整推荐策略

## 响应式设计

前端页面支持响应式设计，可在不同尺寸的设备上正常显示。


