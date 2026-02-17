"""
配置文件
"""

# API 服务配置
API_HOST = "0.0.0.0"
API_PORT = 8081

# 和风天气配置
QWEATHER_KEY = "dbd6b3e4b93b41388e0cd02e8298ec3f"
QWEATHER_API_HOST = ""  # 和风天气专属 API Host，留空等待配置

# 潮汐站 LocationID（需要先通过 GeoAPI 查询获取）
# 东山附近的潮汐站 ID，如果不知道可以先设为空，程序会尝试查询
TIDE_LOCATION_ID = ""

# 使用模拟数据（用于测试，设为 True 时不调用真实 API）
USE_MOCK_DATA = True

# 白天时间范围（小时:分钟）
DAYLIGHT_HOURS = {
    'summer': {'start': (5, 30), 'end': (19, 30)},  # 4-9月
    'winter': {'start': (6, 30), 'end': (18, 0)}     # 10-3月
}

# 可游玩时间窗口（低潮点前后各多少小时）
PLAYABLE_WINDOW_HOURS = 2.5
