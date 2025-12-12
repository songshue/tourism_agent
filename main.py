import re
import json
from models.model import OpenAICompatibleClient
from tool.get_api import OPENAI_API_KEY, OPENAI_API_URL
from config.prompt import AGENT_SYSTEM_PROMPT
from tool.tools import get_weather, zhipu_search
from memory import user_memory
# --- 1. 配置LLM客户端 ---
# 请根据您使用的服务，将这里替换成对应的凭证和地址
MODEL_ID = "gpt-4.1-mini"
llm = OpenAICompatibleClient(
    model=MODEL_ID,
    api_key=OPENAI_API_KEY,
    base_url=OPENAI_API_URL
)

available_tools = {
    "get_weather": get_weather,
    "zhipu_search": zhipu_search,
}

# --- 2. 核心功能：run_agent 函数，供API调用 ---
def run_agent(user_input):
    """处理用户输入并返回智能体响应"""
    result = {
        "content": None,
        "observation": None
    }
    
    # 检查是否需要调整推荐策略
    if user_memory.should_adjust_strategy():
        user_memory.adjust_recommendation_strategy()

    # 初始化对话历史
    prompt_history = [f"用户请求: {user_input}"]
    
    # 处理当前对话的多步骤交互
    final_answer = None
    for i in range(5):  # 设置最大交互步数
        print(f"--- 循环 {i+1} ---\n")
        
        # 构建Prompt
        full_prompt = "\n".join(prompt_history)
        # 调用LLM进行思考 - 动态插入用户偏好
        preferences_str = json.dumps(user_memory.get_preferences(), ensure_ascii=False, indent=2)
        system_prompt = AGENT_SYSTEM_PROMPT.format(user_preferences=preferences_str)
        llm_output = llm.generate(full_prompt, system_prompt=system_prompt)
        # 模型可能会输出多余的Thought-Action，需要截断
        match = re.search(r'(Thought:.*?Action:.*?)(?=\n\s*(?:Thought:|Action:|Observation:)\|\Z)', llm_output, re.DOTALL)
        if match:
            truncated = match.group(1).strip()
            if truncated != llm_output.strip():
                llm_output = truncated
                print("已截断多余的 Thought-Action 对")
        print(f"模型输出:\n{llm_output}\n")
        prompt_history.append(llm_output)
        
        # 解析并执行行动
        action_match = re.search(r"Action: (.*)", llm_output, re.DOTALL)
        if not action_match:
            print("解析错误:模型输出中未找到 Action。")
            break
        action_str = action_match.group(1).strip()

        if action_str.startswith("finish"):
            final_answer = re.search(r'finish\(answer="(.*)"\)', action_str).group(1)
            print(f"任务完成，最终答案: {final_answer}")
            result["content"] = final_answer
            break
        
        tool_name = re.search(r"(\w+)\(", action_str).group(1)
        args_str = re.search(r"\((.*)\)", action_str).group(1)
        kwargs = dict(re.findall(r'(\w+)="([^"]*)"', args_str))

        # 如果是zhipu_search工具，添加用户偏好参数
        if tool_name == "zhipu_search":
            preferences = user_memory.get_preferences()
            if "attraction_types" in preferences and len(preferences["attraction_types"]) > 0:
                kwargs["attraction_type"] = preferences["attraction_types"][0]
            if "budget_range" in preferences:
                kwargs["budget"] = preferences["budget_range"][1]

        if tool_name in available_tools:
            observation = available_tools[tool_name](**kwargs)
        else:
            observation = f"错误:未定义的工具 '{tool_name}'"

        # 处理观察结果：如果是列表或字典，转换为格式化的字符串
        if isinstance(observation, (list, dict)):
            try:
                # 转换为JSON字符串，但为了更好的可读性，我们可以进行一些格式化
                if isinstance(observation, list) and len(observation) > 0:
                    # 如果是景点推荐列表，提取关键信息格式化显示
                    if all(isinstance(item, dict) for item in observation):
                        formatted_items = []
                        for i, item in enumerate(observation[:3]):  # 只显示前3个结果
                            item_str = f"{i+1}. {item.get('title', '未知景点')}\n"
                            item_str += f"   描述: {item.get('snippet', '')[:100]}...\n"
                            item_str += f"   类型: {item.get('attraction_type', '综合')}\n"
                            item_str += f"   预计费用: {item.get('estimated_cost', '未知')}元\n"
                            formatted_items.append(item_str)
                        observation_str = "\n".join(formatted_items)
                    else:
                        observation_str = json.dumps(observation, ensure_ascii=False, indent=2)
                else:
                    observation_str = json.dumps(observation, ensure_ascii=False, indent=2)
            except Exception as e:
                observation_str = f"观察结果: {str(observation)}"
        else:
            observation_str = f"{observation}"

        # 记录观察结果
        full_observation_str = f"Observation: {observation_str}"
        print(f"{full_observation_str}\n" + "="*40)
        prompt_history.append(full_observation_str)
        result["observation"] = observation_str
    
    return result

# --- 3. 命令行界面 (如果直接运行main.py时使用) ---
if __name__ == "__main__":
    # 初始化
    user_prompt = "你好，请帮我查询一下今天北京的天气，然后根据天气推荐一个合适的旅游景点。"
    print(f"用户输入: {user_prompt}\n" + "="*40)
    
    # 运行主循环
    while True:
        # 获取用户输入
        user_input = input("\n你想去哪里旅游？(输入 'exit' 退出): ")
        if user_input.lower() == 'exit':
            break
        
        # 调用run_agent处理用户输入
        result = run_agent(user_input)
        
        # 如果获得最终答案，询问用户反馈
        if result["content"]:
            feedback = input("\n你对这个推荐满意吗？(输入 '接受' 或 '拒绝'): ")
            if feedback.lower() in ['接受', '拒绝']:
                if feedback.lower() == '接受':
                    user_memory.reset_rejection()
                    # 这里可以根据实际情况学习用户偏好
                else:
                    user_memory.increment_rejection()
                    print(f"连续拒绝次数: {user_memory.get_rejection_count()}")
                    # 检查是否需要调整策略
                    if user_memory.should_adjust_strategy():
                        user_memory.adjust_recommendation_strategy()
                        print("已自动调整推荐策略")