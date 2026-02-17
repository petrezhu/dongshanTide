"""
潮汐服务 - 模拟数据版本（用于测试）
"""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config import DAYLIGHT_HOURS, PLAYABLE_WINDOW_HOURS


class TideServiceMock:
    """使用模拟数据的潮汐服务，用于测试"""
    
    def __init__(self, api_key: str, location_id: str = ""):
        self.api_key = api_key
        self.location_id = location_id or "MOCK_LOCATION"
        
    async def get_tide_data(self, date: str) -> Dict:
        """
        返回模拟的潮汐数据
        
        Args:
            date: 日期字符串 yyyyMMdd
            
        Returns:
            模拟的潮汐数据字典
        """
        # 解析日期
        year = date[:4]
        month = date[4:6]
        day = date[6:]
        
        # 生成模拟的潮汐数据（每天2个低潮点）
        return {
            "code": "200",
            "updateTime": f"{year}-{month}-{day}T00:00+08:00",
            "fxLink": "https://www.qweather.com",
            "tideTable": [
                {
                    "fxTime": f"{year}-{month}-{day}T02:30+08:00",
                    "height": "0.5",
                    "type": "L"
                },
                {
                    "fxTime": f"{year}-{month}-{day}T08:45+08:00",
                    "height": "3.2",
                    "type": "H"
                },
                {
                    "fxTime": f"{year}-{month}-{day}T14:20+08:00",
                    "height": "0.8",
                    "type": "L"
                },
                {
                    "fxTime": f"{year}-{month}-{day}T20:15+08:00",
                    "height": "3.5",
                    "type": "H"
                }
            ]
        }
    
    async def get_weather(self, lat: float, lon: float) -> Optional[Dict]:
        """
        返回模拟的天气数据
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            模拟的天气数据字典
        """
        return {
            "text": "晴",
            "temp": "18"
        }
    
    async def get_hourly_forecast(self, lat: float, lon: float) -> Optional[List[Dict]]:
        """
        返回模拟的未来 2 小时天气预报
        
        Args:
            lat: 纬度
            lon: 经度
            
        Returns:
            模拟的未来 2 小时预报列表
        """
        now = datetime.now()
        return [
            {
                "fxTime": (now + timedelta(hours=1)).strftime("%Y-%m-%dT%H:00+08:00"),
                "text": "多云",
                "temp": "19"
            },
            {
                "fxTime": (now + timedelta(hours=2)).strftime("%Y-%m-%dT%H:00+08:00"),
                "text": "晴",
                "temp": "20"
            }
        ]
    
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
