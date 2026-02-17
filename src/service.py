"""
潮汐服务 - 调用和风天气 API
"""
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import DAYLIGHT_HOURS, PLAYABLE_WINDOW_HOURS


class TideService:
    def __init__(self, api_key: str, location_id: str = ""):
        self.api_key = api_key
        self.location_id = location_id
        self.base_url = "https://devapi.qweather.com"
        
    async def get_location_id(self) -> str:
        """通过 GeoAPI 查询东山的潮汐站 LocationID"""
        if self.location_id:
            return self.location_id
            
        url = f"https://geoapi.qweather.com/v2/poi/lookup"
        params = {
            "location": "东山",
            "type": "TIDES",
            "key": self.api_key
        }
        
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, params=params)
            data = response.json()
            
            if data.get("code") == "200" and data.get("poi"):
                # 取第一个结果
                self.location_id = data["poi"][0]["id"]
                return self.location_id
            else:
                raise Exception(f"无法获取潮汐站 ID: {data.get('code')}")
    
    async def get_tide_data(self, date: str) -> Dict:
        """
        获取潮汐数据
        
        Args:
            date: 日期字符串 yyyyMMdd
            
        Returns:
            潮汐数据字典
        """
        # 确保有 location_id
        if not self.location_id:
            await self.get_location_id()
        
        url = f"{self.base_url}/v7/ocean/tide"
        params = {
            "location": self.location_id,
            "date": date,
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                data = response.json()
                
                if data.get("code") != "200":
                    error_msg = data.get("error", {}).get("detail", data.get("code"))
                    raise Exception(f"潮汐数据获取失败: {error_msg}")
                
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
        url = f"{self.base_url}/v7/weather/now"
        params = {
            "location": f"{lon},{lat}",
            "key": self.api_key
        }
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params)
                data = response.json()
                
                if data.get("code") == "200" and data.get("now"):
                    return {
                        "text": data["now"]["text"],
                        "temp": data["now"]["temp"]
                    }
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
