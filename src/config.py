"""
配置文件
"""

# API 服务配置
API_HOST = "0.0.0.0"
API_PORT = 8081

# 和风天气配置
QWEATHER_KEY = "dbd6b3e4b93b41388e0cd02e8298ec3f"
QWEATHER_API_HOST = "nv2pg7rute.re.qweatherapi.com"

# 东山潮汐站 LocationID（通过 POI lookup 确认）
TIDE_LOCATION_ID = "P2982"

# 使用模拟数据（用于测试，设为 True 时不调用真实 API）
USE_MOCK_DATA = False

# 白天时间范围（小时:分钟）
DAYLIGHT_HOURS = {
    'summer': {'start': (5, 30), 'end': (19, 30)},  # 4-9月
    'winter': {'start': (6, 30), 'end': (18, 0)}     # 10-3月
}

# 可游玩时间窗口（低潮点前后各多少小时）
PLAYABLE_WINDOW_HOURS = 2.5
