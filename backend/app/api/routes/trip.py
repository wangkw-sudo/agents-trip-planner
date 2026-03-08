"""旅行规划API路由 (LangGraph + MCP版本)"""

from fastapi import APIRouter, HTTPException, Query
from ...models.schemas import (
    TripRequest,
    TripPlanResponse,
    ErrorResponse
)
from ...agents.langgraph_mcp_trip_planner import LangGraphMCPTripPlanner

# LangGraph + MCP Agent实例 (单例模式)
_langgraph_mcp_planner = None

def get_langgraph_mcp_planner_instance(use_mcp: bool = True):
    """获取LangGraph + MCP旅行规划系统实例"""
    global _langgraph_mcp_planner
    
    if _langgraph_mcp_planner is None:
        _langgraph_mcp_planner = LangGraphMCPTripPlanner(use_mcp=use_mcp)
    
    return _langgraph_mcp_planner

router = APIRouter(prefix="/trip", tags=["旅行规划"])


@router.post(
    "/plan",
    response_model=TripPlanResponse,
    summary="生成旅行计划",
    description="根据用户输入的旅行需求,生成详细的旅行计划。支持MCP协议集成。"
)
async def plan_trip(
    request: TripRequest,
    use_mcp: bool = Query(
        default=True,
        description="是否使用MCP协议进行工具调用"
    )
):
    """
    生成旅行计划

    Args:
        request: 旅行请求参数
        use_mcp: 是否使用MCP协议

    Returns:
        旅行计划响应
    """
    try:
        print(f"\n{'='*60}")
        print(f"📥 收到旅行规划请求:")
        print(f"   城市: {request.city}")
        print(f"   日期: {request.start_date} - {request.end_date}")
        print(f"   天数: {request.travel_days}")
        print(f"   MCP协议: {'启用' if use_mcp else '禁用'}")
        print(f"{'='*60}\n")

        # 获取LangGraph + MCP Agent实例
        print("🔄 获取LangGraph + MCP旅行规划系统实例...")
        planner = get_langgraph_mcp_planner_instance(use_mcp=use_mcp)

        # 生成旅行计划
        print("🚀 开始执行LangGraph + MCP工作流...")
        trip_plan = planner.plan_trip(request)

        print("✅ 旅行计划生成成功,准备返回响应\n")

        return TripPlanResponse(
            success=True,
            message=f"旅行计划生成成功 (MCP协议: {'启用' if use_mcp else '禁用'})",
            data=trip_plan
        )

    except Exception as e:
        print(f"❌ 生成旅行计划失败: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"生成旅行计划失败: {str(e)}"
        )


@router.get(
    "/health",
    summary="健康检查",
    description="检查旅行规划服务是否正常"
)
async def health_check():
    """健康检查"""
    try:
        # 检查LangGraph + MCP Agent是否可用
        planner = get_langgraph_mcp_planner_instance()
        
        return {
            "status": "healthy",
            "service": "trip-planner",
            "framework": "LangGraph + MCP",
            "mcp_enabled": planner.use_mcp,
            "graph_compiled": planner.graph is not None,
            "tools_count": len(planner.tools)
        }
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"服务不可用: {str(e)}"
        )

