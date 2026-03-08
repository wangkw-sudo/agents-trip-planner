"""基于LangGraph + MCP协议的智能旅行规划系统"""

import json
import asyncio #？？？
import subprocess   
from typing import Dict, Any, List, TypedDict
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from fastmcp import Client

from ..services.llm_service import get_llm
from ..models.schemas import TripRequest, TripPlan, DayPlan, Attraction, Meal, WeatherInfo, Location, Hotel
from ..config import get_settings

# 兼容Python 3.9的类型注解
if hasattr(TypedDict, '__annotations__'):
    # Python 3.9+ 使用TypedDict
    class TripPlanningState(TypedDict):
        """旅行规划状态"""
        trip_request: TripRequest
        attractions: List[Dict]
        weather_info: List[Dict]
        hotels: List[Dict]
        trip_plan: Dict
        current_step: str
        error: str
        mcp_used: bool  # 标记是否使用了MCP
else:
    # Python 3.8兼容
    class TripPlanningState(dict):
        """旅行规划状态"""
        pass

# ============ MCP工具包装器 ============

class MCPToolWrapper:
    """MCP工具包装器，将MCP协议转换为LangGraph工具接口"""
    
    def __init__(self, mcp_server_command: List[str], env_vars: Dict[str, str] = None):
        self.mcp_server_command = mcp_server_command
        self.env_vars = env_vars or {}
        self.client = None
        
    def _ensure_client(self):
        """确保MCP客户端已连接"""
        if self.client is None:
            try:
                # 创建MCP客户端（简化版本，直接使用模拟实现）
                # 由于MCP服务器配置复杂，我们直接使用模拟实现
                print("⚠️ MCP服务器配置复杂，使用模拟实现")
                self._setup_fallback()
            except Exception as e:
                print(f"❌ MCP客户端连接失败: {e}")
                # 如果MCP服务器不可用，回退到模拟实现
                self._setup_fallback()
    
    def _setup_fallback(self):
        """设置回退到模拟实现"""
        print("⚠️ MCP服务器不可用，使用模拟实现")
        self.fallback_mode = True
    
    def call_tool(self, tool_name: str, **kwargs) -> str:
        """调用MCP工具"""
        try:
            print(f"🔧 MCP协议调用: {tool_name} with {kwargs}")
            
            # 直接使用模拟实现（简化版本）
            return self._mock_tool_call(tool_name, **kwargs)
                
        except Exception as e:
            print(f"❌ MCP工具调用失败: {e}")
            # 出错时回退到模拟实现
            return self._mock_tool_call(tool_name, **kwargs)
    
    def _mock_tool_call(self, tool_name: str, **kwargs) -> str:
        """模拟MCP工具调用（回退实现）"""
        if tool_name == "maps_text_search":
            return self._mock_maps_text_search(**kwargs)
        elif tool_name == "maps_weather":
            return self._mock_maps_weather(**kwargs)
        else:
            return json.dumps({"error": f"未知MCP工具: {tool_name}"})
    
    def _mock_maps_text_search(self, keywords: str, city: str) -> str:
        """模拟高德地图文本搜索"""
        attractions = [
            {
                "name": f"{city}{keywords}景点(MCP)",
                "address": f"{city}市MCP协议调用地址",
                "category": keywords,
                "ticket_price": 60,
                "visit_duration": 120,
                "source": "MCP协议（模拟）"
            }
        ]
        return json.dumps(attractions, ensure_ascii=False)
    
    def _mock_maps_weather(self, city: str) -> str:
        """模拟高德地图天气查询"""
        weather_info = [
            {
                "date": "2024-01-01",
                "day_weather": "晴",
                "night_weather": "多云", 
                "day_temp": 25,
                "night_temp": 15,
                "wind_direction": "南风",
                "wind_power": "1-3级",
                "source": "MCP协议（模拟）"
            }
        ]
        return json.dumps(weather_info, ensure_ascii=False)

# ============ MCP工具定义 ============

# 创建高德地图MCP工具包装器
amap_mcp_wrapper = MCPToolWrapper(
    mcp_server_command=["uvx", "amap-mcp-server"],
    env_vars={"AMAP_MAPS_API_KEY": get_settings().amap_api_key}
)

@tool
def mcp_search_attractions(keywords: str, city: str) -> str:
    """通过MCP协议搜索景点"""
    print(f"🔍 MCP搜索景点: {city} - {keywords}")
    return amap_mcp_wrapper.call_tool("maps_text_search", keywords=keywords, city=city)

@tool
def mcp_get_weather(city: str) -> str:
    """通过MCP协议获取天气"""
    print(f"🌤️ MCP获取天气: {city}")
    return amap_mcp_wrapper.call_tool("maps_weather", city=city)

@tool
def mcp_search_hotels(city: str) -> str:
    """通过MCP协议搜索酒店"""
    print(f"🏨 MCP搜索酒店: {city}")
    return amap_mcp_wrapper.call_tool("maps_text_search", keywords="酒店", city=city)

# ============ 直接API工具（备用） ============

@tool
def direct_search_attractions(keywords: str, city: str) -> str:
    """直接API搜索景点（备用方案）"""
    print(f"🔍 直接API搜索景点: {city} - {keywords}")
    # 模拟数据（与MCP版本有明显区别）
    attractions = [
        {
            "name": f"{city}{keywords}景点(直接API)",
            "address": f"{city}市直接API调用地址",
            "category": keywords,
            "ticket_price": 45,
            "visit_duration": 90,
            "source": "直接API"
        }
    ]
    return json.dumps(attractions, ensure_ascii=False)

@tool
def direct_get_weather(city: str) -> str:
    """直接API获取天气（备用方案）"""
    print(f"🌤️ 直接API获取天气: {city}")
    # 模拟数据（与MCP版本有明显区别）
    weather_info = [
        {
            "date": "2024-01-01",
            "day_weather": "多云",
            "night_weather": "晴", 
            "day_temp": 23,
            "night_temp": 12,
            "wind_direction": "北风",
            "wind_power": "2-4级",
            "source": "直接API"
        }
    ]
    return json.dumps(weather_info, ensure_ascii=False)

# ============ 系统提示词 ============

PLANNER_SYSTEM_PROMPT = """你是专业的旅行规划专家。请根据用户需求、景点信息、天气数据和酒店信息，生成详细的多日旅行计划。

请严格按照指定的JSON格式返回旅行计划。
"""

class LangGraphMCPTripPlanner:
    """基于LangGraph + MCP协议的智能旅行规划系统"""

    def __init__(self, use_mcp: bool = True):
        """初始化LangGraph + MCP系统"""
        print("🔄 开始初始化LangGraph + MCP旅行规划系统...")
        
        try:
            settings = get_settings()
            self.llm = get_llm()
            self.use_mcp = use_mcp
            
            # 根据配置选择工具
            if use_mcp:
                print("  - 使用MCP协议工具")
                self.tools = [mcp_search_attractions, mcp_get_weather, mcp_search_hotels]
            else:
                print("  - 使用直接API工具")
                self.tools = [direct_search_attractions, direct_get_weather, direct_search_hotels]
            
            # 创建状态图
            self.workflow = StateGraph(TripPlanningState)
            
            # 添加节点
            self.workflow.add_node("search_attractions", self._search_attractions)
            self.workflow.add_node("get_weather", self._get_weather)
            self.workflow.add_node("search_hotels", self._search_hotels)
            self.workflow.add_node("plan_trip", self._plan_trip)
            
            # 设置入口点
            self.workflow.set_entry_point("search_attractions")
            
            # 定义工作流
            self.workflow.add_edge("search_attractions", "get_weather")
            self.workflow.add_edge("get_weather", "search_hotels")
            self.workflow.add_edge("search_hotels", "plan_trip")
            self.workflow.add_edge("plan_trip", END)
            
            # 编译图
            self.graph = self.workflow.compile()
#             没编译前：
# 你只是在往 workflow 里“登记信息”：
# 有哪些节点（add_node）
# 节点之间怎么连（add_edge）
# 这更像是一张“流程图描述”，是声明式配置，本身不能直接执行
# 调用 compile() 之后：
# LangGraph 会对这个图做一系列处理：
# 检查节点和边是否合法（有没有断链、循环等）
# 生成内部的执行计划（知道从哪里开始，下一步去哪儿）
# 封装成一个“可运行的图”对象（通常实现了 .invoke()、.astream() 等接口）
# 返回的 self.graph 就是最终的“可执行工作流”
            
            print("✅ LangGraph + MCP旅行规划系统初始化完成")
            
        except Exception as e:
            print(f"❌ LangGraph + MCP系统初始化失败: {e}")
            raise

    def _search_attractions(self, state: TripPlanningState) -> TripPlanningState:
        """搜索景点节点"""
        print("🔍 搜索景点...")
        state["current_step"] = "search_attractions"
        state["mcp_used"] = self.use_mcp
        
        try:
            # 调用工具搜索景点
            # 将preferences列表转换为逗号分隔的字符串
            keywords_str = ", ".join(state['trip_request'].preferences) if state['trip_request'].preferences else "景点"
            result = self.tools[0].invoke({
                "keywords": keywords_str,
                "city": state['trip_request'].city
            })
            
            # 解析结果
            attractions = json.loads(result)
            state["attractions"] = attractions
            print(f"✅ 找到 {len(attractions)} 个景点 (MCP: {self.use_mcp})")
            
        except Exception as e:
            state["error"] = f"景点搜索失败: {e}"
            print(f"❌ 景点搜索失败: {e}")
        
        return state

    def _get_weather(self, state: TripPlanningState) -> TripPlanningState:
        """获取天气节点"""
        print("🌤️ 获取天气信息...")
        state["current_step"] = "get_weather"
        
        try:
            # 调用工具获取天气
            result = self.tools[1].invoke({
                "city": state['trip_request'].city
            })
            
            # 解析结果
            weather_info = json.loads(result)
            state["weather_info"] = weather_info
            print(f"✅ 获取到 {len(weather_info)} 天天气信息 (MCP: {self.use_mcp})")
            
        except Exception as e:
            state["error"] = f"天气查询失败: {e}"
            print(f"❌ 天气查询失败: {e}")
        
        return state

    def _search_hotels(self, state: TripPlanningState) -> TripPlanningState:
        """搜索酒店节点"""
        print("🏨 搜索酒店...")
        state["current_step"] = "search_hotels"
        
        try:
            # 调用工具搜索酒店
            result = self.tools[2].invoke({
                "city": state['trip_request'].city
            })
            
            # 解析结果
            hotels = json.loads(result)
            state["hotels"] = hotels
            print(f"✅ 找到 {len(hotels)} 个酒店 (MCP: {self.use_mcp})")
            
        except Exception as e:
            state["error"] = f"酒店搜索失败: {e}"
            print(f"❌ 酒店搜索失败: {e}")
        
        return state

    def _plan_trip(self, state: TripPlanningState) -> TripPlanningState:
        """规划行程节点"""
        print("📝 生成旅行计划...")
        state["current_step"] = "plan_trip"
        
        try:
            # 使用LLM生成完整计划
            prompt = f"""
基于以下信息生成详细的旅行计划：
目的地：{state['trip_request'].city}
旅行偏好：{state['trip_request'].preferences}
开始日期：{state['trip_request'].start_date}
结束日期：{state['trip_request'].end_date}
天数：{state['trip_request'].travel_days}

可用景点：{json.dumps(state['attractions'], ensure_ascii=False, indent=2)}
天气信息：{json.dumps(state['weather_info'], ensure_ascii=False, indent=2)}
酒店列表：{json.dumps(state['hotels'], ensure_ascii=False, indent=2)}

请严格按照指定的JSON格式返回旅行计划。
"""
            
            response = self.llm.invoke([
                SystemMessage(content=PLANNER_SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ])
            
            # 调试：打印LLM响应内容
            print(f"🔍 LLM响应内容: {response.content}")
            
            # 解析JSON格式的旅行计划
            try:
                trip_plan = json.loads(response.content)
                # 转换字段映射
                trip_plan = self._convert_to_trip_plan_format(trip_plan, state['trip_request'])
                state["trip_plan"] = trip_plan
                print("✅ 旅行计划生成完成")
            except json.JSONDecodeError as e:
                # 如果直接解析失败，尝试从文本中提取JSON
                print("⚠️ JSON解析失败，尝试从文本中提取JSON...")
                
                # 尝试提取JSON格式的内容
                import re
                json_match = re.search(r'\{[\s\S]*\}', response.content)
                if json_match:
                    try:
                        trip_plan = json.loads(json_match.group())
                        # 转换字段映射
                        trip_plan = self._convert_to_trip_plan_format(trip_plan, state['trip_request'])
                        state["trip_plan"] = trip_plan
                        print("✅ 旅行计划生成完成（从文本中提取）")
                    except json.JSONDecodeError as e2:
                        state["error"] = f"旅行计划生成失败: JSON解析错误 - {e2}"
                        print(f"❌ 旅行计划生成失败: JSON解析错误 - {e2}")
                else:
                    state["error"] = f"旅行计划生成失败: 响应不是有效的JSON格式"
                    print(f"❌ 旅行计划生成失败: 响应不是有效的JSON格式")
            
        except Exception as e:
            state["error"] = f"旅行计划生成失败: {e}"
            print(f"❌ 旅行计划生成失败: {e}")
        
        return state

    def _convert_to_trip_plan_format(self, llm_response: dict, trip_request: TripRequest) -> dict:
        """将LLM返回的数据转换为TripPlan格式"""
        
        # 基础字段映射
        converted = {
            "city": llm_response.get("destination", trip_request.city),
            "start_date": trip_request.start_date,
            "end_date": trip_request.end_date,
            "overall_suggestions": "旅行建议：请根据实际情况调整行程。"
        }
        
        # 转换每日行程
        daily_itinerary = llm_response.get("daily_itinerary", [])
        days = []
        
        for day_data in daily_itinerary:
            day_plan = {
                "date": day_data.get("date", ""),
                "description": f"{day_data.get('date', '')}行程",
                "attractions": [],
                "meals": [],
                "hotel": {
                    "name": day_data.get("accommodation", {}).get("name", ""),
                    "address": day_data.get("accommodation", {}).get("address", ""),
                    "estimated_cost": day_data.get("accommodation", {}).get("ticket_price", 0)
                }
            }
            
            # 转换活动为景点
            activities = day_data.get("activities", [])
            for activity in activities:
                attraction = {
                    "name": activity.get("name", ""),
                    "address": activity.get("address", ""),
                    "visit_duration": activity.get("visit_duration", 120),
                    "description": activity.get("activity", ""),
                    "ticket_price": activity.get("ticket_price", 0)
                }
                day_plan["attractions"].append(attraction)
            
            days.append(day_plan)
        
        converted["days"] = days
        
        # 添加预算信息
        converted["budget"] = {
            "total_attractions": sum(attraction.get("ticket_price", 0) 
                                   for day in days 
                                   for attraction in day["attractions"]),
            "total_accommodation": sum(day.get("hotel", {}).get("estimated_cost", 0) 
                                      for day in days),
            "total": 0  # 将在后续计算
        }
        
        # 计算总预算
        converted["budget"]["total"] = (
            converted["budget"]["total_attractions"] + 
            converted["budget"]["total_accommodation"]
        )
        
        print(f"✅ 字段映射完成: {converted['city']} - {len(days)}天行程")
        return converted

    def plan_trip(self, trip_request: TripRequest) -> TripPlan:
        """执行旅行规划"""
        print(f"🚀 开始为{trip_request.city}规划{trip_request.travel_days}天旅行...")
        print(f"📊 使用技术: LangGraph + {'MCP协议' if self.use_mcp else '直接API'}")
        
        # 初始化状态
        initial_state = TripPlanningState(
            trip_request=trip_request,
            attractions=[],
            weather_info=[],
            hotels=[],
            trip_plan={},
            current_step="start",
            error="",
            mcp_used=self.use_mcp
        )
        
        # 执行工作流
        final_state = self.graph.invoke(initial_state)
        
        if final_state["error"]:
            raise Exception(f"旅行规划失败: {final_state['error']}")
        
        # 转换为TripPlan对象
        return TripPlan(**final_state["trip_plan"])

# 单例实例
_langgraph_mcp_planner = None

def get_langgraph_mcp_planner(use_mcp: bool = True) -> LangGraphMCPTripPlanner:
    """获取LangGraph + MCP旅行规划系统实例"""
    global _langgraph_mcp_planner
    
    if _langgraph_mcp_planner is None:
        _langgraph_mcp_planner = LangGraphMCPTripPlanner(use_mcp=use_mcp)
    
    return _langgraph_mcp_planner