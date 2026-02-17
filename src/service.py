"""
潮汐服务 - 调用和风天气 API
"""
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import DAYLIGHT_HOURS, PLAYABLE_WINDOW_HOURS, QWEATHER_API_HOST
from cache import TideCache


class TideService:
    def __init__(self, api_key: str, location_id: str = "", api_host: str = ""):
        self.api_key = api_key
        self.location_id = location_id
        # 使用专属 API Host，如果未配置则抛出错误
        self.api_host = api_host or QWEATHER_API_HOST
        if not self.api_host:
            raise ValueError("QWEATHER_API_HOST 未配置，请在 config.py 中设置")
        
        # 初始化缓存
        self.cache = TideCache()
        
    async def get_location_id(self) -> str:
        """通过 GeoAPI 查询东山的潮汐站 LocationID"""
        if self.location_id:
            return self.location_id
            
        # GeoAPI 也使用专属 host
        url = f"https://{self.api_host}/geo/v2/poi/lookup"
        headers = {
            "X-QW-Api-Key": self.api_key
        }
        
        params = {
            "location": "117.49,23.56",
            "type": "TSTA"
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params, headers=headers)
            data = response.json()
            
            if data.get("code") == "200" and data.get("poi"):
                # 取第一个结果
                self.location_id = data["poi"][0]["id"]
                return self.location_id
            else:
                raise Exception(f"无法获取潮汐站 ID: {data.get('code')}")
    
    async def get_tide_data(self, date: str) -> Dict:
        """
        获取潮汐数据（带缓存）
        
        Args:
            date: 日期字符串 yyyyMMdd
            
        Returns:
            潮汐数据字典
        """
        # 确保有 location_id
        if not self.location_id:
            await self.get_location_id()
        
        # 先查缓存
        cached_data = self.cache.get(self.location_id, date)
        if cached_data:
            print(f"✅ 使用缓存数据: {date}")
            return cached_data
        
        # 缓存未命中，调用 API
        print(f"🌐 调用 API 获取数据: {date}")
        url = f"https://{self.api_host}/v7/ocean/tide"
        headers = {
            "X-QW-Api-Key": self.api_key
        }
        params = {
            "location": self.location_id,
            "date": date
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") != "200":
                    error_msg = data.get("error", {}).get("detail", data.get("code"))
                    raise Exception(f"潮汐数据获取失败: {error_msg}")
                
                # 写入缓存
                self.cache.set(self.location_id, date, data)
                
                return data
        except httpx.HTTPError as e:
            raise Exception(f"网络请求失败: {str(e)}")
    
    async def get_weather(self, lat: float, lon: float) -> Optional[Dict]:
        """
        获取实时天气
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            天气数据字典
        """
        url = f"https://{self.api_host}/v7/weather/now"
        headers = {
            "X-QW-Api-Key": self.api_key
        }
        params = {
            "location": f"{lon},{lat}"
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") == "200" and data.get("now"):
                    return {
                        "text": data["now"]["text"],
                        "temp": data["now"]["temp"]
                    }
        except:
            pass
        
        return None
    
    async def get_hourly_forecast(self, lat: float, lon: float) -> Optional[List[Dict]]:
        """
        获取未来 2 小时天气预报
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            未来 2 小时预报列表
        """
        url = f"https://{self.api_host}/v7/weather/24h"
        headers = {
            "X-QW-Api-Key": self.api_key
        }
        params = {
            "location": f"{lon},{lat}"
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") == "200" and data.get("hourly"):
                    # 取前 2 小时
                    return data["hourly"][:2]
        except:
            pass
        
        return None
    
    def calculate_playable_windows(self, tide_data: Dict, date_str: str) -> List[Dict]:
        """
        计算可游玩时间窗口
        
        Args:
            tide_data: 潮汐数据
            date_str: 日期字符串 yyyyMMdd
            
        Returns:
            可游玩时间窗口列表
        """
        if not tide_data.get("tideTable"):
            return []
        
        # 解析日期，判断夏令时还是冬令时
        date = datetime.strptime(date_str, "%Y%m%d")
        month = date.month
        
        if 4 <= month <= 9:
            daylight = DAYLIGHT_HOURS['summer']
        else:
            daylight = DAYLIGHT_HOURS['winter']
        
        # 白天时间范围（分钟）
        day_start = daylight['start'][0] * 60 + daylight['start'][1]
        day_end = daylight['end'][0] * 60 + daylight['end'][1]
        
        windows = []
        
        # 筛选低潮点
        for tide in tide_data["tideTable"]:
            if tide["type"] != "L":  # 只要低潮
                continue
            
            # 解析时间
            tide_time = datetime.strptime(tide["fxTime"], "%Y-%m-%dT%H:%M%z")
            tide_minutes = tide_time.hour * 60 + tide_time.minute
            
            # 检查是否在白天
            if not (day_start <= tide_minutes <= day_end):
                continue
            
            # 计算可游玩时间窗口（低潮点前后各 2.5 小时）
            window_delta = timedelta(hours=PLAYABLE_WINDOW_HOURS)
            start_time = tide_time - window_delta
            end_time = tide_time + window_delta
            
            # 限制在白天范围内
            day_start_time = tide_time.replace(
                hour=daylight['start'][0], 
                minute=daylight['start'][1], 
                second=0
            )
            day_end_time = tide_time.replace(
                hour=daylight['end'][0], 
                minute=daylight['end'][1], 
                second=0
            )
            
            start_time = max(start_time, day_start_time)
            end_time = min(end_time, day_end_time)
            
            windows.append({
                "low_tide_time": tide_time.strftime("%H:%M"),
                "start_time": start_time.strftime("%H:%M"),
                "end_time": end_time.strftime("%H:%M")
            })
        
        return windows
