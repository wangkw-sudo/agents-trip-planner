"""LangGraph + MCP版本测试脚本"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.agents.langgraph_mcp_trip_planner import LangGraphMCPTripPlanner
from app.models.schemas import TripRequest

def test_langgraph_mcp_planner(use_mcp: bool = True):
    """测试LangGraph + MCP旅行规划器"""
    print(f"🧪 开始测试LangGraph + MCP旅行规划器 (MCP: {'启用' if use_mcp else '禁用'})...")
    
    try:
        # 创建测试请求
        trip_request = TripRequest(
            city="北京",
            preferences=["历史文化"],  # 改为列表
            start_date="2024-01-01",
            end_date="2024-01-03",
            travel_days=3,
            transportation="公共交通",  # 添加必需字段
            accommodation="经济型酒店",  # 添加必需字段
            free_text_input="希望多安排一些博物馆"
        )   
        
        print(f"📋 测试请求:")
        print(f"   目的地: {trip_request.city}")
        print(f"   偏好: {trip_request.preferences}")
        print(f"   日期: {trip_request.start_date} - {trip_request.end_date}")
        print(f"   天数: {trip_request.travel_days}")
        print(f"   MCP协议: {'启用' if use_mcp else '禁用'}")
        
        # 初始化LangGraph + MCP规划器
        print("\n🔄 初始化LangGraph + MCP规划器...")
        planner = LangGraphMCPTripPlanner(use_mcp=use_mcp)
        
        # 执行规划
        print("\n🚀 执行旅行规划...")
        trip_plan = planner.plan_trip(trip_request)
        
        print(f"\n✅ 旅行规划成功完成!")
        print(f"   城市: {trip_plan.city}")
        print(f"   天数: {len(trip_plan.days)}")
        print(f"   总预算: {trip_plan.budget.total if trip_plan.budget else 'N/A'}元")
        
        # 打印详细计划
        print(f"\n📅 详细行程:")
        for i, day in enumerate(trip_plan.days):
            print(f"   第{i+1}天: {day.description}")
            print(f"     景点: {len(day.attractions)}个")
            print(f"     酒店: {day.hotel.name if day.hotel else 'N/A'}")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("LangGraph + MCP旅行规划器测试")
    print("=" * 60)
    
    # 测试MCP模式
    print("\n📊 测试MCP协议模式...")
    success_mcp = test_langgraph_mcp_planner(use_mcp=True)
    
    # 测试直接API模式
    print("\n📊 测试直接API模式...")
    success_direct = test_langgraph_mcp_planner(use_mcp=False)
    
    print("\n" + "=" * 60)
    if success_mcp and success_direct:
        print("✅ 所有测试通过! LangGraph + MCP版本可以正常工作")
        print("   - MCP协议模式: ✅ 正常")
        print("   - 直接API模式: ✅ 正常")
    else:
        print("❌ 部分测试失败!")
        if not success_mcp:
            print("   - MCP协议模式: ❌ 失败")
        if not success_direct:
            print("   - 直接API模式: ❌ 失败")
    print("=" * 60)