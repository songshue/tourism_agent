from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from main import run_agent
from memory import user_memory
import json

# 创建FastAPI应用实例
app = FastAPI(
    title="旅游智能助手API",
    description="提供旅游推荐、偏好设置和用户反馈功能的API接口",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有HTTP头
)

# 定义请求模型
class ChatRequest(BaseModel):
    message: str

class PreferencesRequest(BaseModel):
    attraction_type: str = None
    budget: str = None
    special_needs: list = None

class FeedbackRequest(BaseModel):
    feedback: str

@app.post('/chat')
def chat(chat_request: ChatRequest):
    """处理用户聊天消息"""
    try:
        user_message = chat_request.message
        
        if not user_message:
            raise HTTPException(status_code=400, detail="消息不能为空")
        
        # 调用智能体处理消息
        result = run_agent(user_message)
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        print(f"聊天请求处理错误: {e}")
        raise HTTPException(status_code=500, detail="处理请求时发生错误")

@app.post('/update_preferences', response_model=dict,description="更新用户偏好设置")
def update_preferences(preferences_request: PreferencesRequest):
    """更新用户偏好设置"""
    try:
        # 更新用户记忆中的偏好设置
        if preferences_request.attraction_type is not None:
            user_memory.update_preference('attraction_type', preferences_request.attraction_type)
        if preferences_request.budget is not None:
            user_memory.update_preference('budget', preferences_request.budget)
        if preferences_request.special_needs is not None:
            user_memory.update_preference('special_needs', preferences_request.special_needs)
        
        # 保存记忆
        user_memory.save_memory()
        
        return {'status': 'success', 'message': '偏好设置已更新'}
    except Exception as e:
        print(f"更新偏好设置错误: {e}")
        raise HTTPException(status_code=500, detail="更新偏好设置失败")

@app.post('/feedback')
def feedback(feedback_request: FeedbackRequest):
    """处理用户反馈"""
    try:
        feedback_type = feedback_request.feedback
        
        if feedback_type not in ['accept', 'reject']:
            raise HTTPException(status_code=400, detail="无效的反馈类型")
        
        # 更新用户记忆中的反馈
        if feedback_type == 'accept':
            # 如果用户接受推荐，可以学习这个偏好
            user_memory.add_feedback('accept', "用户接受了推荐")
            user_memory.reset_rejection()  # 重置连续拒绝计数
        else:
            # 如果用户拒绝推荐，增加连续拒绝计数
            user_memory.increment_rejection()
            user_memory.add_feedback('reject', "用户拒绝了推荐")
        
        # 检查是否需要调整推荐策略
        if user_memory.should_adjust_strategy():
            user_memory.adjust_recommendation_strategy()
        
        # 保存记忆
        user_memory.save_memory()
        
        return {'status': 'success', 'message': '反馈已提交'}
    except HTTPException:
        raise
    except Exception as e:
        print(f"提交反馈错误: {e}")
        raise HTTPException(status_code=500, detail="提交反馈失败")

@app.get('/get_preferences')
def get_preferences():
    """获取用户当前偏好设置"""
    try:
        preferences = user_memory.get_preferences()
        return {'status': 'success', 'preferences': preferences}
    except Exception as e:
        print(f"获取偏好设置错误: {e}")
        raise HTTPException(status_code=500, detail="获取偏好设置失败")

if __name__ == '__main__':
    import uvicorn
    # 启动FastAPI应用，监听8000端口
    uvicorn.run(app, host='0.0.0.0', port=8000)