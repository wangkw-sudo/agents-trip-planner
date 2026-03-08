# LangGraph迁移指南

## 概述
本文档指导如何将HelloAgents旅行规划项目迁移到LangGraph框架。

## 迁移步骤

### 1. 更新依赖
首先更新`backend/requirements.txt`文件，替换HelloAgents依赖为LangGraph相关包。

### 2. 创建LangGraph版本Agent
创建新的Agent文件：`backend/app/agents/langgraph_trip_planner.py`

### 3. 更新API路由
修改`backend/app/api/routes/trip.py`，适配LangGraph版本的Agent调用。

### 4. 更新导入引用
在`backend/app/agents/__init__.py`中添加LangGraph版本的导出。

### 5. 测试迁移
运行测试确保功能正常。

## 文件变更清单

### 新增文件
- `backend/app/agents/langgraph_trip_planner.py` - LangGraph版本的旅行规划器

### 修改文件
- `backend/requirements.txt` - 更新依赖
- `backend/app/api/routes/trip.py` - 更新API路由

### 可选删除
- `backend/app/agents/trip_planner_agent.py` - 原HelloAgents版本（备份后删除）

## 架构对比

### HelloAgents版本
```python
# 多个独立的Agent实例
attraction_agent = SimpleAgent(...)
weather_agent = SimpleAgent(...)
hotel_agent = SimpleAgent(...)

# 手动协调
attraction_result = attraction_agent.run(...)
weather_result = weather_agent.run(...)
```

### LangGraph版本
```python
# 统一的状态机工作流
workflow = StateGraph(TripPlanningState)
workflow.add_node("search_attractions", self._search_attractions)
workflow.add_node("get_weather", self._get_weather)

# 自动流转
final_state = self.graph.invoke(initial_state)
```

## 优势

1. **更好的状态管理** - 统一的状态机管理所有数据
2. **可视化工作流** - 可以生成工作流图便于调试
3. **内置错误处理** - 自动重试和错误恢复机制
4. **更成熟的生态** - LangGraph有更丰富的工具和社区支持

## 测试步骤

1. 安装新依赖：`pip install -r requirements.txt`
2. 启动后端服务：`python run.py`
3. 访问API文档：http://localhost:8000/docs
4. 测试旅行规划接口
5. 检查健康检查接口

## 故障排除

### 常见问题

1. **依赖冲突**：确保卸载HelloAgents相关包
2. **工具调用失败**：检查高德地图API密钥配置
3. **JSON解析错误**：确保LLM返回正确的JSON格式

### 调试技巧

1. 启用详细日志：设置`LOG_LEVEL=DEBUG`
2. 检查工作流状态：健康检查接口返回状态信息
3. 使用LangGraph可视化工具查看工作流图

## 下一步

迁移完成后，您可以：

1. 添加更多工作流节点（如交通规划、预算优化等）
2. 实现条件分支和循环控制
3. 添加工作流可视化界面
4. 集成更多外部服务

## 支持

如有问题，请参考：
- LangGraph官方文档：https://langchain-ai.github.io/langgraph/
- 项目GitHub仓库：https://github.com/langchain-ai/langgraph