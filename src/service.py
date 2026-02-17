"""
潮汐服务 - 调用和风天气 API
"""
import httpx
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import DAYLIGHT_HOURS, PLAYABLE_WINDOW_HOURS, QWEATHER_API_HOST
from cache import TideCache, WeatherCache


class TideService:
    def __init__(self, api_key: str, location_id: str = "", api_host: str = ""):
        self.api_key = api_key
        self.location_id = location_id
        self.api_host = api_host or QWEATHER_API_HOST
        if not self.api_host:
            raise ValueError("QWEATHER_API_HOST 未配置，请在 config.py 中设置")
        
        self.cache = TideCache()
        self.weather_cache = WeatherCache()
        
    async def get_location_id(self) -> str:
        """通过 GeoAPI 查询东山的潮汐站 LocationID"""
        if self.location_id:
            return self.location_id
            
        url = f"https://{self.api_host}/geo/v2/poi/lookup"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {"location": "117.49,23.56", "type": "TSTA"}
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") == "200" and data.get("poi"):
                    self.location_id = data["poi"][0]["id"]
                    return self.location_id
                else:
                    raise Exception(f"无法获取潮汐站 ID: {data}")
        except httpx.HTTPError as e:
            raise Exception(f"查询潮汐站网络失败: {str(e)}")
    
    async def get_tide_data(self, date: str) -> Dict:
        """获取潮汐数据（带缓存）"""
        if not self.location_id:
            await self.get_location_id()
        
        cached_data = self.cache.get(self.location_id, date)
        if cached_data:
            return cached_data
        
        url = f"https://{self.api_host}/v7/ocean/tide"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {"location": self.location_id, "date": date}
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") != "200":
                    error_detail = data.get("error", {}).get("detail", data.get("code", "未知错误"))
                    raise Exception(f"潮汐数据获取失败: {error_detail}")
                
                if not data.get("tideTable"):
                    raise Exception("潮汐数据不完整: 缺少 tideTable")
                
                self.cache.set(self.location_id, date, data)
                return data
        except httpx.HTTPError as e:
            raise Exception(f"潮汐数据网络请求失败: {str(e)}")
    
    async def get_weather(self, lat: float, lon: float) -> Optional[Dict]:
        """获取实时天气"""
        url = f"https://{self.api_host}/v7/weather/now"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {"location": f"{lon},{lat}"}
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") == "200" and data.get("now"):
                    now = data["now"]
                    if now.get("text") and now.get("temp"):
                        return {"text": now["text"], "temp": now["temp"]}
                    return {"text": now.get("text", "未知"), "temp": now.get("temp", "--")}
                return {"text": "获取失败", "temp": "--"}
        except Exception as e:
            print(f"天气请求失败: {e}")
            return {"text": "请求失败", "temp": "--"}
    
    async def get_hourly_forecast(self, lat: float, lon: float) -> List[Dict]:
        """获取未来 2 小时天气预报（带缓存）"""
        cache_key = f"{lon},{lat}"
        cached = self.weather_cache.get(cache_key)
        if cached is not None:
            return cached
        
        url = f"https://{self.api_host}/v7/weather/24h"
        headers = {"X-QW-Api-Key": self.api_key}
        params = {"location": f"{lon},{lat}"}
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, params=params, headers=headers)
                data = response.json()
                
                if data.get("code") == "200" and data.get("hourly"):
                    result = data["hourly"][:2]
                    self.weather_cache.set(cache_key, result)
                    return result
                return []
        except Exception as e:
            print(f"逐小时预报请求失败: {e}")
            return []
    
    def calculate_playable_windows(self, tide_data: Dict, date_str: str) -> List[Dict]:
        """计算可游玩时间窗口"""
        if not tide_data.get("tideTable"):
            return []
        
        date = datetime.strptime(date_str, "%Y%m%d")
        month = date.month
        
        if 4 <= month <= 9:
            daylight = DAYLIGHT_HOURS['summer']
        else:
            daylight = DAYLIGHT_HOURS['winter']
        
        day_start = daylight['start'][0] * 60 + daylight['start'][1]
        day_end = daylight['end'][0] * 60 + daylight['end'][1]
        
        windows = []
        
        for tide in tide_data["tideTable"]:
            if tide.get("type") != "L":
                continue
            
            fx_time = tide.get("fxTime")
            if not fx_time:
                continue
            
            try:
                tide_time = datetime.strptime(fx_time, "%Y-%m-%dT%H:%M%z")
            except ValueError:
                continue
            
            tide_minutes = tide_time.hour * 60 + tide_time.minute
            
            if not (day_start <= tide_minutes <= day_end):
                continue
            
            window_delta = timedelta(hours=PLAYABLE_WINDOW_HOURS)
            start_time = tide_time - window_delta
            end_time = tide_time + window_delta
            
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
