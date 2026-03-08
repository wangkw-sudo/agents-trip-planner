"""基于LangGraph的智能旅行规划系统"""

import json
import asyncio
from typing import Dict, Any, List, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from ..services.llm_service import get_llm
from ..models.schemas import TripRequest, TripPlan, DayPlan, Attraction, Meal, WeatherInfo, Location, Hotel
from ..config import get_settings

# ============ LangGraph状态定义 ============

class TripPlanningState(TypedDict):
    """旅行规划状态"""
    trip_request: TripRequest
    attractions: Annotated[List[Dict], "景点列表"]
    weather_info: Annotated[List[Dict], "天气信息"]
    hotels: Annotated[List[Dict], "酒店列表"]
    trip_plan: Annotated[Dict, "最终旅行计划"]
    current_step: Annotated[str, "当前步骤"]
    error: Annotated[str, "错误信息"]

# ============ LangGraph工具定义 ============

@tool
def search_attractions(keywords: str, city: str) -> str:
    """搜索指定城市的景点"""
    try:
        # 模拟景点搜索结果
        attractions = [
            {
                "name": f"{city}{keywords}景点1",
                "address": f"{city}市某区某路1号",
                "category": keywords,
                "ticket_price": 50,
                "visit_duration": 120
            },
            {
                "name": f"{city}{keywords}景点2", 
                "address": f"{city}市某区某路2号",
                "category": keywords,
                "ticket_price": 80,
                "visit_duration": 180
            }
        ]
        return json.dumps(attractions, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"景点搜索失败: {str(e)}"})

@tool
def get_weather(city: str) -> str:
    """获取指定城市的天气信息"""
    try:
        # 模拟天气数据
        weather_info = [
            {
                "date": "2024-01-01",
                "day_weather": "晴",
                "night_weather": "多云", 
                "day_temp": 25,
                "night_temp": 15,
                "wind_direction": "南风",
                "wind_power": "1-3级"
            },
            {
                "date": "2024-01-02",
                "day_weather": "多云",
                "night_weather": "阴",
                "day_temp": 22,
                "night_temp": 13,
                "wind_direction": "北风",
                "wind_power": "2-4级"
            }
        ]
        return json.dumps(weather_info, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"天气查询失败: {str(e)}"})

@tool
def search_hotels(city: str) -> str:
    """搜索指定城市的酒店"""
    try:
        # 模拟酒店搜索结果
        hotels = [
            {
                "name": f"{city}国际大酒店",
                "address": f"{city}市中心区",
                "price_range": "300-500元",
                "rating": "4.5",
                "type": "豪华型",
                "estimated_cost": 400
            },
            {
                "name": f"{city}经济型酒店",
                "address": f"{city}商业区",
                "price_range": "150-250元", 
                "rating": "4.0",
                "type": "经济型",
                "estimated_cost": 200
            }
        ]
        return json.dumps(hotels, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"酒店搜索失败: {str(e)}"})

# ============ 系统提示词 ============

PLANNER_SYSTEM_PROMPT = """你是专业的旅行规划专家。请根据用户需求、景点信息、天气数据和酒店信息，生成详细的多日旅行计划。

请严格按照以下JSON格式返回旅行计划：
{
  "city": "城市名称",
  "start_date": "YYYY-MM-DD", 
  "end_date": "YYYY-MM-DD",
  "days": [
    {
      "date": "YYYY-MM-DD",
      "day_index": 0,
      "description": "行程概述",
      "transportation": "交通方式",
      "accommodation": "住宿类型",
      "hotel": {
        "name": "酒店名称",
        "address": "酒店地址",
        "location": {"longitude": 116.397128, "latitude": 39.916527},
        "price_range": "300-500元",
        "rating": "4.5",
        "distance": "距离景点2公里",
        "type": "经济型酒店",
        "estimated_cost": 400
      },
      "attractions": [
        {
          "name": "景点名称",
          "address": "详细地址",
          "location": {"longitude": 116.397128, "latitude": 39.916527},
          "visit_duration": 120,
          "description": "景点详细描述",
          "category": "景点类别",
          "ticket_price": 60
        }
      ],
      "meals": [
        {"type": "breakfast", "name": "早餐推荐", "description": "早餐描述", "estimated_cost": 30},
        {"type": "lunch", "name": "午餐推荐", "description": "午餐描述", "estimated_cost": 50},
        {"type": "dinner", "name": "晚餐推荐", "description": "晚餐描述", "estimated_cost": 80}
      ]
    }
  ],
  "weather_info": [
    {
      "date": "YYYY-MM-DD",
      "day_weather": "晴",
      "night_weather": "多云",
      "day_temp": 25,
      "night_temp": 15,
      "wind_direction": "南风",
      "wind_power": "1-3级"
    }
  ],
  "overall_suggestions": "总体建议",
  "budget": {
    "total_attractions": 180,
    "total_hotels": 1200,
    "total_meals": 480,
    "total_transportation": 200,
    "total": 2060
  }
}
"""

class LangGraphTripPlanner:
    """基于LangGraph的智能旅行规划系统"""

    def __init__(self):
        """初始化LangGraph系统"""
        print("🔄 开始初始化LangGraph旅行规划系统...")

        try:
            settings = get_settings()
            self.llm = get_llm()
            
            # 创建工具
            self.tools = [search_attractions, get_weather, search_hotels]
            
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
            
            print("✅ LangGraph旅行规划系统初始化完成")
            
        except Exception as e:
            print(f"❌ LangGraph系统初始化失败: {e}")
            raise

    def _search_attractions(self, state: TripPlanningState) -> TripPlanningState:
        """搜索景点节点"""
        print("🔍 搜索景点...")
        state["current_step"] = "search_attractions"
        
        try:
            # 直接调用工具搜索景点
            result = search_attractions.invoke({
                "keywords": state['trip_request'].preferences,
                "city": state['trip_request'].city
            })
            
            # 解析结果
            attractions = json.loads(result)
            state["attractions"] = attractions
            print(f"✅ 找到 {len(attractions)} 个景点")
            
        except Exception as e:
            state["error"] = f"景点搜索失败: {e}"
            print(f"❌ 景点搜索失败: {e}")
        
        return state

    def _get_weather(self, state: TripPlanningState) -> TripPlanningState:
        """获取天气节点"""
        print("🌤️ 获取天气信息...")
        state["current_step"] = "get_weather"
        
        try:
            # 直接调用工具获取天气
            result = get_weather.invoke({
                "city": state['trip_request'].city
            })
            
            # 解析结果
            weather_info = json.loads(result)
            state["weather_info"] = weather_info
            print(f"✅ 获取到 {len(weather_info)} 天天气信息")
            
        except Exception as e:
            state["error"] = f"天气查询失败: {e}"
            print(f"❌ 天气查询失败: {e}")
        
        return state

    def _search_hotels(self, state: TripPlanningState) -> TripPlanningState:
        """搜索酒店节点"""
        print("🏨 搜索酒店...")
        state["current_step"] = "search_hotels"
        
        try:
            # 直接调用工具搜索酒店
            result = search_hotels.invoke({
                "city": state['trip_request'].city
            })
            
            # 解析结果
            hotels = json.loads(result)
            state["hotels"] = hotels
            print(f"✅ 找到 {len(hotels)} 个酒店")
            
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
            
            # 解析JSON格式的旅行计划
            trip_plan = json.loads(response.content)
            state["trip_plan"] = trip_plan
            print("✅ 旅行计划生成完成")
            
        except Exception as e:
            state["error"] = f"旅行计划生成失败: {e}"
            print(f"❌ 旅行计划生成失败: {e}")
        
        return state

    def plan_trip(self, trip_request: TripRequest) -> TripPlan:
        """执行旅行规划"""
        print(f"🚀 开始为{trip_request.city}规划{trip_request.travel_days}天旅行...")
        
        # 初始化状态
        initial_state = TripPlanningState(
            trip_request=trip_request,
            attractions=[],
            weather_info=[],
            hotels=[],
            trip_plan={},
            current_step="start",
            error=""
        )
        
        # 执行工作流
        final_state = self.graph.invoke(initial_state)
        
        if final_state["error"]:
            raise Exception(f"旅行规划失败: {final_state['error']}")
        
        # 转换为TripPlan对象
        return TripPlan(**final_state["trip_plan"])

# 单例实例
_langgraph_planner = None

def get_langgraph_planner() -> LangGraphTripPlanner:
    """获取LangGraph旅行规划系统实例"""
    global _langgraph_planner
    
    if _langgraph_planner is None:
        _langgraph_planner = LangGraphTripPlanner()
    
    return _langgraph_planner