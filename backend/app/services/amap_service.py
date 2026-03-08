"""高德地图服务封装 (简化版本)"""

import json
from typing import List, Dict, Any, Optional
from ..config import get_settings
from ..models.schemas import Location, POIInfo, WeatherInfo

class AmapService:
    """高德地图服务封装类"""
    
    def __init__(self):
        """初始化服务"""
        self.settings = get_settings()
    
    def search_poi(self, keywords: str, city: str, citylimit: bool = True) -> List[Dict]:
        """
        搜索POI
        
        Args:
            keywords: 搜索关键词
            city: 城市
            citylimit: 是否限制在城市范围内
            
        Returns:
            POI信息列表
        """
        try:
            print(f"🔍 搜索POI: {city} - {keywords}")
            
            # 模拟数据
            pois = [
                {
                    "name": f"{city}{keywords}POI",
                    "address": f"{city}市模拟地址",
                    "category": keywords,
                    "source": "模拟服务"
                }
            ]
            
            print(f"✅ POI搜索成功，找到 {len(pois)} 个结果")
            return pois
            
        except Exception as e:
            print(f"❌ POI搜索失败: {str(e)}")
            return []
    
    def get_weather(self, city: str) -> List[Dict]:
        """
        查询天气
        
        Args:
            city: 城市名称
            
        Returns:
            天气信息列表
        """
        try:
            print(f"🌤️ 查询天气: {city}")
            
            # 模拟数据
            weather_info = [
                {
                    "date": "2024-01-01",
                    "day_weather": "晴",
                    "night_weather": "多云", 
                    "day_temp": 25,
                    "night_temp": 15,
                    "source": "模拟服务"
                }
            ]
            
            print(f"✅ 天气查询成功")
            return weather_info
            
        except Exception as e:
            print(f"❌ 天气查询失败: {str(e)}")
            return []
    
    def plan_route(
        self,
        origin_address: str,
        destination_address: str,
        origin_city: Optional[str] = None,
        destination_city: Optional[str] = None,
        route_type: str = "walking"
    ) -> Dict[str, Any]:
        """
        规划路线
        
        Args:
            origin_address: 起点地址
            destination_address: 终点地址
            origin_city: 起点城市
            destination_city: 终点城市
            route_type: 路线类型 (walking/driving/transit)
            
        Returns:
            路线信息
        """
        try:
            print(f"🗺️ 规划路线: {origin_address} -> {destination_address}")
            
            # 模拟数据
            route_info = {
                "distance": "5公里",
                "duration": "30分钟",
                "steps": ["起点出发", "直行500米", "到达终点"],
                "source": "模拟服务"
            }
            
            print(f"✅ 路线规划成功")
            return route_info
            
        except Exception as e:
            print(f"❌ 路线规划失败: {str(e)}")
            return {}
    
    def geocode(self, address: str, city: Optional[str] = None) -> Optional[Dict]:
        """
        地理编码(地址转坐标)

        Args:
            address: 地址
            city: 城市

        Returns:
            经纬度坐标
        """
        try:
            print(f"📍 地理编码: {address}")

            # 模拟数据
            location = {
                "lng": 116.397428,
                "lat": 39.90923,
                "address": address,
                "source": "模拟服务"
            }

            print(f"✅ 地理编码成功")
            return location

        except Exception as e:
            print(f"❌ 地理编码失败: {str(e)}")
            return None

    def get_poi_detail(self, poi_id: str) -> Dict[str, Any]:
        """
        获取POI详情

        Args:
            poi_id: POI ID

        Returns:
            POI详情信息
        """
        try:
            print(f"📋 获取POI详情: {poi_id}")

            # 模拟数据
            poi_detail = {
                "id": poi_id,
                "name": f"POI详情-{poi_id}",
                "address": "模拟地址",
                "description": "这是一个模拟的POI详情",
                "source": "模拟服务"
            }

            print(f"✅ 获取POI详情成功")
            return poi_detail

        except Exception as e:
            print(f"❌ 获取POI详情失败: {str(e)}")
            return {}


# 创建全局服务实例
_amap_service = None


def get_amap_service() -> AmapService:
    """获取高德地图服务实例(单例模式)"""
    global _amap_service
    
    if _amap_service is None:
        _amap_service = AmapService()
    
    return _amap_service