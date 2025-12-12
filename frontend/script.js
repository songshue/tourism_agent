// 全局变量
let chatHistory = [];
let currentPreferences = {};

// DOM加载完成后执行
document.addEventListener('DOMContentLoaded', () => {
    // 事件监听器
    document.getElementById('sendBtn').addEventListener('click', sendMessage);
    document.getElementById('userInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });
    
    document.getElementById('savePreferencesBtn').addEventListener('click', savePreferences);
    document.getElementById('acceptBtn').addEventListener('click', () => submitFeedback('accept'));
    document.getElementById('rejectBtn').addEventListener('click', () => submitFeedback('reject'));
    document.getElementById('budget').addEventListener('input', updateBudgetDisplay);
    
    // 初始化预算显示
    updateBudgetDisplay();
    
    // 加载本地存储的偏好设置
    loadPreferences();
    
    // 显示欢迎消息
    displaySystemMessage('欢迎使用旅游智能助手！请输入您的旅游目的地或查询需求，或设置您的偏好。');
});

// 更新预算显示
function updateBudgetDisplay() {
    const budgetRange = document.getElementById('budget');
    const budgetValue = document.getElementById('budgetValue');
    budgetValue.textContent = budgetRange.value;
}

// 保存偏好设置
function savePreferences() {
    const attractionType = document.getElementById('attractionType').value;
    const budget = document.getElementById('budget').value;
    const specialNeeds = Array.from(document.querySelectorAll('.checkbox-group input:checked'))
        .map(input => input.value);
    
    currentPreferences = {
        attraction_type: attractionType,
        budget: parseInt(budget),
        special_needs: specialNeeds
    };
    
    // 保存到本地存储
    localStorage.setItem('userPreferences', JSON.stringify(currentPreferences));
    
    // 发送到后端
    fetch('http://localhost:8000/update_preferences', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(currentPreferences)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            displaySystemMessage('偏好设置已保存！');
        } else {
            displaySystemMessage('保存偏好设置失败，请重试。');
        }
    })
    .catch(error => {
        console.error('保存偏好设置错误:', error);
        displaySystemMessage('保存偏好设置失败，请重试。');
    });
}

// 加载偏好设置
function loadPreferences() {
    const savedPreferences = localStorage.getItem('userPreferences');
    if (savedPreferences) {
        currentPreferences = JSON.parse(savedPreferences);
        
        // 更新UI
        if (currentPreferences.attraction_type) {
            document.getElementById('attractionType').value = currentPreferences.attraction_type;
        }
        if (currentPreferences.budget) {
            document.getElementById('budget').value = currentPreferences.budget;
            updateBudgetDisplay();
        }
        if (currentPreferences.special_needs) {
            currentPreferences.special_needs.forEach(need => {
                const checkbox = document.querySelector(`.checkbox-group input[value="${need}"]`);
                if (checkbox) {
                    checkbox.checked = true;
                }
            });
        }
    }
}

// 发送用户消息
function sendMessage() {
    const userInput = document.getElementById('userInput');
    const message = userInput.value.trim();
    
    if (!message) return;
    
    // 显示用户消息
    displayUserMessage(message);
    userInput.value = '';
    
    // 发送到后端
    fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: message })
    })
    .then(response => response.json())
    .then(data => {
        if (data.content) {
            displayAIMessage(data.content);
        }
        if (data.observation) {
            displayObservation(data.observation);
        }
    })
    .catch(error => {
        console.error('发送消息错误:', error);
        displaySystemMessage('发送消息失败，请重试。');
    });
}

// 提交反馈
function submitFeedback(type) {
    fetch('http://localhost:8000/feedback', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ feedback: type })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            displaySystemMessage(type === 'accept' ? '感谢您的反馈！我们会记住您的喜好。' : '我们会尝试调整推荐策略。');
        } else {
            displaySystemMessage('提交反馈失败，请重试。');
        }
    })
    .catch(error => {
        console.error('提交反馈错误:', error);
        displaySystemMessage('提交反馈失败，请重试。');
    });
}

// 显示系统消息
function displaySystemMessage(text) {
    displayMessage('system', text);
}

// 显示用户消息
function displayUserMessage(text) {
    displayMessage('user', text);
}

// 显示AI消息
function displayAIMessage(text) {
    displayMessage('ai', text);
}

// 显示观察结果
function displayObservation(text) {
    // 创建消息容器
    const chatHistoryDiv = document.getElementById('chatHistory');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message observation`;
    
    // 创建可折叠内容容器
    const contentContainer = document.createElement('div');
    contentContainer.className = 'collapsible-content';
    contentContainer.style.display = 'none';
    contentContainer.innerHTML = text.replace(/\n/g, '<br>');
    
    // 创建查看按钮
    const toggleBtn = document.createElement('button');
    toggleBtn.className = 'btn-secondary';
    toggleBtn.textContent = '查看详情';
    toggleBtn.style.marginBottom = '10px';
    
    // 添加点击事件
    toggleBtn.addEventListener('click', () => {
        if (contentContainer.style.display === 'none') {
            contentContainer.style.display = 'block';
            toggleBtn.textContent = '收起详情';
        } else {
            contentContainer.style.display = 'none';
            toggleBtn.textContent = '查看详情';
        }
    });
    
    // 组装消息
    messageDiv.appendChild(toggleBtn);
    messageDiv.appendChild(contentContainer);
    
    // 添加到聊天记录
    chatHistoryDiv.appendChild(messageDiv);
    chatHistoryDiv.scrollTop = chatHistoryDiv.scrollHeight;
    
    // 添加到聊天历史数组
    chatHistory.push({ type: 'observation', text, timestamp: new Date() });
}

// 显示消息
function displayMessage(type, text) {
    const chatHistoryDiv = document.getElementById('chatHistory');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    
    // 使用innerHTML而不是textContent，以便显示格式化的内容（如换行符）
    messageDiv.innerHTML = text.replace(/\n/g, '<br>');
    
    chatHistoryDiv.appendChild(messageDiv);
    
    // 滚动到底部
    chatHistoryDiv.scrollTop = chatHistoryDiv.scrollHeight;
    
    // 添加到聊天历史数组
    chatHistory.push({ type, text, timestamp: new Date() });
}

// 格式化日期
function formatDate(date) {
    return date.toLocaleString('zh-CN', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
    });
}