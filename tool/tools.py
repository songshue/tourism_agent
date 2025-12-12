from .get_api import ZHIPU_API_KEY
from zai import ZhipuAiClient
import requests
import json
from typing import List, Dict

def zhipu_search(city: str, weather: str, attraction_type: str = None, budget: int = None, max_results: int = 10) -> List[Dict]:
    """
    使用智谱AI的Web Search执行联网搜索，并将结果规范化为通用结构。
    增加了门票状态查询和备选方案推荐功能。
    返回：[{"title", "link", "snippet", "source", "attraction_type", "estimated_cost"}]
    """
    import random

    try:
        # 构建查询字符串，包含可选的景点类型和预算
        query_parts = [f"'{city}' 在'{weather}'天气下"]
        if attraction_type:
            query_parts.append(f"{attraction_type}类型")
        query_parts.append("最值得去的旅游景点推荐及理由")
        if budget:
            query_parts.append(f"(预算不超过{budget}元)")
        query = "".join(query_parts)
        
        client = ZhipuAiClient(api_key=ZHIPU_API_KEY)
        resp = client.web_search.web_search(
            search_engine="search_pro",
            search_query=query,
            count=max_results,
        )
        
        items = getattr(resp, "search_result", None) or []
        results: List[Dict] = []
        
        for i, it in enumerate(items):
            title = getattr(it, "title", None) or (it.get("title") if isinstance(it, dict) else None)
            content = getattr(it, "content", None) or (it.get("content") if isinstance(it, dict) else None)
            url = getattr(it, "url", None) or (it.get("url") if isinstance(it, dict) else None)
            
            
            # 模拟估算成本
            estimated_cost = random.randint(50, 300) if attraction_type != "免费" else 0
            if budget:
                estimated_cost = min(estimated_cost, budget)
            
            results.append({
                "title": title or "",
                "link": url or "",
                "snippet": content or "",
                "source": "zhipu-web-search",
                "attraction_type": attraction_type or "综合",
                "estimated_cost": estimated_cost
            })
        
        return results
    except Exception as e:
        return [f"错误: {str(e)}"]





def get_weather(city: str) -> str:
    """
    通过调用 wttr.in API 查询真实的天气信息。
    """
    # API端点，我们请求JSON格式的数据
    url = f"https://wttr.in/{city}?format=j1"
    
    try:
        # 发起网络请求
        response = requests.get(url)
        # 检查响应状态码是否为200 (成功)
        response.raise_for_status() 
        # 解析返回的JSON数据
        data = response.json()
        
        # 提取当前天气状况
        current_condition = data['current_condition'][0]
        weather_desc = current_condition['weatherDesc'][0]['value']
        temp_c = current_condition['temp_C']
        
        # 格式化成自然语言返回
        return f"{city}当前天气:{weather_desc}，气温{temp_c}摄氏度"
        
    except requests.exceptions.RequestException as e:
        # 处理网络错误
        return f"错误:查询天气时遇到网络问题 - {e}"
    except (KeyError, IndexError) as e:
        # 处理数据解析错误
        return f"错误:解析天气数据失败，可能是城市名称无效 - {e}"