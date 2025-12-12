import json
import os
from typing import Dict, Any

class UserMemory:
    """
    用户记忆管理类，用于存储和管理用户偏好
    """
    def __init__(self, user_id: str = "default_user"):
        """
        初始化用户记忆
        :param user_id: 用户唯一标识，默认为"default_user"
        """
        self.user_id = user_id
        self.memory_file = f"data/user_memory_{user_id}.json"
        self.preferences = self._load_memory()
        
        # 初始化默认偏好
        self._init_default_preferences()
    
    def _init_default_preferences(self):
        """
        初始化默认用户偏好
        """
        default_preferences = {
            "attraction_types": [],  # 景点类型偏好（历史文化、自然风光、主题乐园等）
            "budget_range": [0, 1000],  # 预算范围 [min, max]
            "travel_time": None,  # 出行时间
            "special_needs": [],  # 特殊需求（无障碍设施、适合家庭等）
            "rejection_count": 0,  # 连续拒绝推荐计数
            "last_recommendations": [],  # 最近推荐记录
            "feedback_history": []  # 反馈历史
        }
        
        # 合并默认偏好和已加载的偏好
        for key, value in default_preferences.items():
            if key not in self.preferences:
                self.preferences[key] = value
    
    def _load_memory(self) -> Dict[str, Any]:
        """
        从文件加载用户记忆
        :return: 用户偏好字典
        """
        # 确保数据目录存在
        os.makedirs("data", exist_ok=True)
        
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {}
        return {}
    
    def save_memory(self):
        """
        保存用户记忆到文件
        """
        try:
            with open(self.memory_file, "w", encoding="utf-8") as f:
                json.dump(self.preferences, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"保存用户记忆失败: {e}")
    
    def update_preference(self, key: str, value: Any):
        """
        更新用户偏好
        :param key: 偏好键名
        :param value: 偏好值
        """
        self.preferences[key] = value
        self.save_memory()
    
    def append_preference(self, key: str, value: Any):
        """
        向列表类型的偏好中添加元素
        :param key: 偏好键名（对应的值必须是列表）
        :param value: 要添加的元素
        """
        if key in self.preferences and isinstance(self.preferences[key], list):
            if value not in self.preferences[key]:
                self.preferences[key].append(value)
                self.save_memory()
    
    def increment_rejection(self):
        """
        增加连续拒绝计数
        """
        self.preferences["rejection_count"] = self.preferences.get("rejection_count", 0) + 1
        self.save_memory()
    
    def reset_rejection(self):
        """
        重置连续拒绝计数
        """
        self.preferences["rejection_count"] = 0
        self.save_memory()
    
    def add_feedback(self, recommendation: Dict[str, Any], feedback: str):
        """
        添加用户反馈
        :param recommendation: 推荐内容
        :param feedback: 用户反馈（接受/拒绝）
        """
        feedback_entry = {
            "recommendation": recommendation,
            "feedback": feedback,
            "timestamp": self._get_current_timestamp()
        }
        self.preferences["feedback_history"].append(feedback_entry)
        
        # 更新最近推荐记录
        if len(self.preferences["last_recommendations"]) >= 5:
            self.preferences["last_recommendations"].pop(0)
        self.preferences["last_recommendations"].append(recommendation)
        
        self.save_memory()
    
    def get_preferences(self) -> Dict[str, Any]:
        """
        获取所有用户偏好
        :return: 用户偏好字典
        """
        return self.preferences
    
    def get_rejection_count(self) -> int:
        """
        获取连续拒绝计数
        :return: 连续拒绝次数
        """
        return self.preferences.get("rejection_count", 0)
    
    def should_adjust_strategy(self) -> bool:
        """
        检查是否需要调整推荐策略
        :return: 是否需要调整策略
        """
        MAX_CONTINUOUS_REJECTIONS = 3
        return self.get_rejection_count() >= MAX_CONTINUOUS_REJECTIONS
    
    def adjust_recommendation_strategy(self):
        """
        调整推荐策略
        当用户连续拒绝3次推荐时，自动调整推荐策略
        """
        if not self.should_adjust_strategy():
            return
        
        # 1. 扩展景点类型偏好
        if "attraction_types" in self.preferences and len(self.preferences["attraction_types"]) > 0:
            # 如果用户有特定偏好，添加"综合"选项
            if "综合" not in self.preferences["attraction_types"]:
                self.append_preference("attraction_types", "综合")
                print(f"由于连续拒绝{self.get_rejection_count()}次，已扩展景点类型范围")
        
        # 2. 调整预算范围
        if "budget_range" in self.preferences:
            min_budget, max_budget = self.preferences["budget_range"]
            # 增加预算上限50%
            new_max_budget = int(max_budget * 1.5)
            self.update_preference("budget_range", [min_budget, new_max_budget])
            print(f"由于连续拒绝{self.get_rejection_count()}次，已将预算范围从[{min_budget}, {max_budget}]调整为[{min_budget}, {new_max_budget}]")
        
        # 3. 重置拒绝计数
        self.reset_rejection()
        print("推荐策略已调整，将为您提供更广泛的选择")
    
    def _get_current_timestamp(self) -> str:
        """
        获取当前时间戳
        :return: 格式化的时间戳字符串
        """
        from datetime import datetime
        return datetime.now().isoformat()

# 创建全局用户记忆实例
user_memory = UserMemory()