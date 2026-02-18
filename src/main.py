"""
东山潮汐助手 - FastAPI 主程序
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from datetime import datetime, timedelta
import httpx

from config import API_HOST, API_PORT, QWEATHER_KEY, TIDE_LOCATION_ID, USE_MOCK_DATA

# 根据配置选择服务
if USE_MOCK_DATA:
    from service_mock import TideServiceMock as TideService
    print("⚠️  使用模拟数据模式")
else:
    from service import TideService
    print("✅ 使用真实 API 模式")

# 初始化
app = FastAPI(
    title="东山潮汐助手",
    description="V1+V2 - 潮汐查询与天气提醒",
    version="1.0.0"
)

# 初始化服务
tide_service = TideService(QWEATHER_KEY, TIDE_LOCATION_ID)

# 挂载静态文件（H5前端）
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir, html=True), name="static")


@app.get("/", response_class=HTMLResponse)
async def index():
    """首页 - H5前端"""
    index_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "service": "dongshan-tide-api",
        "version": "1.0.0",
        "mode": "mock" if USE_MOCK_DATA else "real"
    }


@app.get("/api/tide")
async def get_tide(
    date: str = Query(..., description="日期 yyyyMMdd", pattern=r"^\d{8}$"),
    location: str = Query("nanyu", description="景点代码")
):
    """
    查询潮汐和天气
    
    示例: /api/tide?date=20260218&location=nanyu
    """
    # 景点坐标
    LOCATIONS = {
        'nanyu': {'lat': 23.5635, 'lon': 117.4890},
        'yugusha': {'lat': 23.5780, 'lon': 117.5050},
        'hukong': {'lat': 23.5690, 'lon': 117.4830},
        'huyu': {'lat': 23.5720, 'lon': 117.4860}
    }
    
    if location not in LOCATIONS:
        raise HTTPException(status_code=400, detail="无效的景点代码")
    
    # 日期范围校验：仅允许今天 ~ 未来30天
    try:
        query_date = datetime.strptime(date, "%Y%m%d").date()
        today = datetime.now().date()
        max_date = today + timedelta(days=30)
        if query_date < today:
            return {"error": "🐚 海浪已经把昨天的痕迹冲走啦～只能查今天和未来的潮汐哦", "windows": [], "weather": None, "hourly_forecast": []}
        if query_date > max_date:
            return {"error": f"🔮 再远的未来连海螺都算不到～最多查到{max_date.strftime('%m月%d日')}哦", "windows": [], "weather": None, "hourly_forecast": []}
    except ValueError:
        return {"error": "日期格式错误", "windows": [], "weather": None, "hourly_forecast": []}
    
    coords = LOCATIONS[location]
    
    try:
        # 获取潮汐数据
        tide_data = await tide_service.get_tide_data(date)
        
        # 计算可游玩时间窗口
        windows = tide_service.calculate_playable_windows(tide_data, date)
        
        # 获取当前天气数据
        weather = await tide_service.get_weather(coords['lat'], coords['lon'])
        
        # 获取未来 2 小时预报
        hourly_forecast = await tide_service.get_hourly_forecast(coords['lat'], coords['lon'])
        
        return {
            "date": date,
            "location": location,
            "windows": windows,
            "weather": weather,
            "hourly_forecast": hourly_forecast,
            "tideHourly": tide_data.get("tideHourly", []),
            "tideTable": tide_data.get("tideTable", [])
        }
    except Exception as e:
        return {
            "error": str(e),
            "windows": [],
            "weather": None,
            "hourly_forecast": None
        }


@app.get("/api/tide/text")
async def get_tide_text(
    date: str = Query(None, description="日期 yyyyMMdd"),
    location: str = Query("nanyu", description="景点代码")
):
    """
    纯文本潮汐查询（供公众号调用）
    不传 date 则默认今天
    """
    if not date:
        date = datetime.now().strftime("%Y%m%d")
    
    LOCATIONS = {
        'nanyu': {'lat': 23.5635, 'lon': 117.4890, 'name': '南屿（喵吉灯塔）'},
        'yugusha': {'lat': 23.5780, 'lon': 117.5050, 'name': '鱼骨沙洲'},
        'hukong': {'lat': 23.5690, 'lon': 117.4830, 'name': '虎崆滴玉'},
        'huyu': {'lat': 23.5720, 'lon': 117.4860, 'name': '虎屿/象屿'}
    }
    
    loc = LOCATIONS.get(location, LOCATIONS['nanyu'])
    
    try:
        tide_data = await tide_service.get_tide_data(date)
        windows = tide_service.calculate_playable_windows(tide_data, date)
        weather = await tide_service.get_weather(loc['lat'], loc['lon'])
        
        # 格式化日期
        d = datetime.strptime(date, "%Y%m%d")
        date_str = f"{d.month}月{d.day}日"
        
        lines = [f"🌊 东山潮汐 · {date_str}"]
        lines.append(f"📍 {loc['name']}")
        lines.append("")
        
        if windows:
            for i, w in enumerate(windows):
                lines.append(f"⏰ 适合游玩：{w['start_time']} ~ {w['end_time']}")
                lines.append(f"🌊 低潮时间：{w['low_tide_time']}")
                if i < len(windows) - 1:
                    lines.append("")
        else:
            lines.append("😔 当天没有合适的游玩时间")
        
        if weather:
            lines.append("")
            lines.append(f"🌤️ 天气：{weather['text']} {weather['temp']}°C")
        
        lines.append("")
        lines.append("🔗 详情：https://tide.petrezhu.cn")
        
        return {"text": "\n".join(lines)}
    except Exception as e:
        return {"text": f"😔 查询失败：{str(e)}\n\n🔗 试试网页版：https://tide.petrezhu.cn"}


if __name__ == "__main__":
    print(f"🌊 东山潮汐助手 API 启动中...")
    print(f"📍 监听地址: http://{API_HOST}:{API_PORT}")
    print(f"📖 文档地址: http://localhost:{API_PORT}/docs")
    uvicorn.run(app, host=API_HOST, port=API_PORT)
