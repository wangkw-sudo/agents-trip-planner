# RESTful API 详解

## 🎯 什么是RESTful？

**RESTful** 是一种**API设计风格**，全称是 **Representational State Transfer**（表述性状态转移）。

### 简单理解
RESTful就是一套**约定俗成的规则**，用来设计Web API，让前后端通信更规范、更易理解。

---

## 📚 核心概念

### 1. 资源（Resource）
**资源**就是API要操作的对象，通常用**名词**表示。

**例子**：
- `/trip` - 旅行计划（资源）
- `/poi` - 景点（资源）
- `/map` - 地图（资源）

### 2. HTTP方法（Method）
用不同的HTTP方法表示不同的操作：

| HTTP方法 | 作用 | 例子 |
|---------|------|------|
| **GET** | 获取资源（查询） | 获取旅行计划 |
| **POST** | 创建资源 | 生成新的旅行计划 |
| **PUT** | 更新资源（完整替换） | 更新整个旅行计划 |
| **PATCH** | 更新资源（部分修改） | 只修改旅行计划的某个字段 |
| **DELETE** | 删除资源 | 删除旅行计划 |

### 3. URL设计规则
- 使用**名词**，不用动词
- 使用**复数形式**（可选）
- 使用**层级结构**表示资源关系

**好的设计**：
```
GET    /api/trip/plan        # 获取旅行计划
POST   /api/trip/plan        # 创建旅行计划
GET    /api/trip/health      # 健康检查
```

**不好的设计**：
```
GET    /api/getTripPlan      # ❌ 用了动词
POST   /api/createTrip       # ❌ 用了动词
```

---

## 🔍 项目中的RESTful实现

### 1. 旅行规划API（trip.py）

```python
# 创建旅行计划 - POST方法
@router.post("/plan")  # POST /api/trip/plan
async def plan_trip(request: TripRequest):
    # 创建新的旅行计划
    trip_plan = planner.plan_trip(request)
    return TripPlanResponse(success=True, data=trip_plan)

# 健康检查 - GET方法
@router.get("/health")  # GET /api/trip/health
async def health_check():
    # 获取服务状态
    return {"status": "healthy"}
```

**分析**：
- `POST /api/trip/plan` - 创建资源（生成新计划）
- `GET /api/trip/health` - 获取资源（服务状态）

### 2. 根路径和健康检查（main.py）

```python
# 根路径 - GET方法
@app.get("/")  # GET /
async def root():
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running"
    }

# 健康检查 - GET方法
@app.get("/health")  # GET /health
async def health():
    return {
        "status": "healthy",
        "service": settings.app_name
    }
```

---

## 🎨 RESTful的设计原则

### 1. 无状态（Stateless）
每次请求都包含**所有需要的信息**，服务器不保存客户端状态。

**例子**：
```python
# ✅ 好的设计：请求中包含所有信息
POST /api/trip/plan
{
    "city": "北京",
    "start_date": "2025-06-01",
    "end_date": "2025-06-03",
    "travel_days": 3
}

# ❌ 不好的设计：依赖服务器保存的状态
POST /api/trip/plan  # 服务器需要记住之前的请求
```

### 2. 统一接口（Uniform Interface）
使用标准的HTTP方法和状态码。

**HTTP状态码**：
- `200 OK` - 成功
- `201 Created` - 创建成功
- `400 Bad Request` - 请求错误
- `404 Not Found` - 资源不存在
- `500 Internal Server Error` - 服务器错误

**项目中的使用**：
```python
# 成功返回
return TripPlanResponse(success=True, data=trip_plan)  # 200

# 错误返回
raise HTTPException(status_code=500, detail="生成失败")  # 500
```

### 3. 资源表示（Resource Representation）
资源可以用不同格式表示（JSON、XML等），本项目使用**JSON**。

**例子**：
```json
{
    "success": true,
    "message": "旅行计划生成成功",
    "data": {
        "city": "北京",
        "days": [...]
    }
}
```

---

## 💡 项目中的RESTful实践

### 完整的API端点

```python
# 1. 创建旅行计划
POST /api/trip/plan
请求体: {
    "city": "北京",
    "start_date": "2025-06-01",
    ...
}
响应: {
    "success": true,
    "data": {...}
}

# 2. 健康检查
GET /api/trip/health
响应: {
    "status": "healthy",
    "service": "trip-planner"
}

# 3. 根路径
GET /
响应: {
    "name": "HelloAgents智能旅行助手",
    "version": "1.0.0",
    "status": "running"
}
```

### FastAPI的RESTful特性

1. **自动生成API文档**
   - 访问 `http://localhost:8000/docs` 查看Swagger文档
   - 访问 `http://localhost:8000/redoc` 查看ReDoc文档

2. **类型验证**
   ```python
   @router.post("/plan")
   async def plan_trip(request: TripRequest):  # Pydantic自动验证
       ...
   ```

3. **路由组织**
   ```python
   # 使用APIRouter组织路由
   router = APIRouter(prefix="/trip", tags=["旅行规划"])
   ```

---

## 🆚 RESTful vs 其他API风格

### RESTful（本项目使用）
```
POST /api/trip/plan
GET  /api/trip/health
```

### RPC风格（不推荐）
```
POST /api/createTripPlan
GET  /api/getTripHealth
```

### GraphQL风格（另一种选择）
```
POST /graphql
{
    query: "{ tripPlan { city days } }"
}
```

**为什么选择RESTful？**
- ✅ 简单易懂
- ✅ 标准规范
- ✅ 工具支持好（FastAPI自动生成文档）
- ✅ 适合大多数场景

---

## 🎯 面试常见问题

### Q1: 什么是RESTful API？
**答案**：RESTful是一种API设计风格，使用HTTP方法（GET、POST等）和资源URL来设计API。核心原则包括：资源用名词表示、使用标准HTTP方法、无状态、统一接口。

### Q2: 为什么用POST而不是GET来生成旅行计划？
**答案**：因为生成旅行计划是**创建操作**，需要传递大量数据（城市、日期、偏好等），POST方法适合传递请求体数据。GET方法主要用于查询，参数在URL中，不适合传递复杂数据。

### Q3: RESTful和RPC的区别？
**答案**：
- **RESTful**：基于资源，使用HTTP方法，URL用名词
  - 例子：`POST /api/trip/plan`
- **RPC**：基于动作，URL用动词
  - 例子：`POST /api/createTripPlan`

### Q4: 如何设计一个好的RESTful API？
**答案**：
1. 使用名词表示资源
2. 使用标准HTTP方法
3. 使用标准HTTP状态码
4. 返回JSON格式数据
5. 版本控制（如 `/api/v1/trip`）
6. 错误处理统一格式

---

## 📝 快速记忆

### RESTful三要素
1. **资源**（Resource）- 用名词，如 `/trip`
2. **方法**（Method）- HTTP方法，如 `GET`、`POST`
3. **表示**（Representation）- 数据格式，如 `JSON`

### 项目中的例子
```python
# 资源：trip（旅行计划）
# 方法：POST（创建）
# 表示：JSON
POST /api/trip/plan
{
    "city": "北京",
    ...
}
```

---

## 🔗 相关资源

- [RESTful API设计指南](https://restfulapi.net/)
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [HTTP方法详解](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Methods)

---

**总结**：RESTful就是一套**约定**，让API设计更规范、更易理解。本项目使用FastAPI实现了标准的RESTful API，自动生成文档，类型安全，开发效率高。

