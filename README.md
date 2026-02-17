# 东山潮汐助手 🌊

面向东山岛游客的潮汐可玩时间查询 H5 页面，帮助游客查询南屿（灯塔）、鱼骨沙洲等景点的每日可登岛时间窗口。

## 功能特性

### V1 - 潮汐低点查询 + 可玩时间窗口
- 查询指定日期的潮汐数据
- 筛选白天的低潮点（夏令时 05:30-19:30，冬令时 06:30-18:00）
- 计算可游玩时间窗口（低潮点前后各 2.5 小时）
- 支持多个景点选择

### V2 - 天气查询 + 异常天气提醒
- 实时天气查询
- 异常天气警告（台风、暴雨、大雨时显示"不建议前往"）

## 技术栈

- **前端**: 纯 HTML + CSS + JavaScript（单页应用）
- **后端**: Python + FastAPI
- **数据源**: 和风天气 QWeather API

## 景点列表

| 景点 | 纬度 | 经度 | 默认 |
|------|------|------|------|
| 南屿（喵吉灯塔） | 23.5635 | 117.4890 | ✅ |
| 鱼骨沙洲 | 23.5780 | 117.5050 | |
| 虎崆滴玉 | 23.5690 | 117.4830 | |
| 虎屿/象屿 | 23.5720 | 117.4860 | |

## 配置说明

### 1. 和风天气 API 配置

项目使用和风天气 API 获取潮汐和天气数据。需要：

1. 注册和风天气开发者账号：https://dev.qweather.com/
2. 创建项目并获取 API KEY
3. **重要**：在控制台配置项目的 API Host
   - 免费订阅必须使用：`devapi.qweather.com`
   - 付费订阅使用自定义 Host
4. 确保项目订阅包含以下权限：
   - 海洋数据 - 潮汐（Ocean - Tide）
   - 实时天气（Weather - Now）

### 2. 获取潮汐站 LocationID

东山附近的潮汐站 ID 需要通过 GeoAPI 查询：

```bash
# 使用 GeoAPI POI Lookup 查询
curl "https://geoapi.qweather.com/v2/poi/lookup?location=东山&type=TIDES&key=YOUR_API_KEY"
```

将获取到的 LocationID 填入 `src/config.py` 的 `TIDE_LOCATION_ID` 配置项。

如果 GeoAPI 不可用（免费订阅可能不支持），可以尝试使用附近已知的潮汐站 ID：
- 厦门站：P66134
- 漳州站：（需查询）

### 3. 修改配置文件

编辑 `src/config.py`：

```python
# 和风天气配置
QWEATHER_KEY = "your_api_key_here"

# 潮汐站 LocationID
TIDE_LOCATION_ID = "P66134"  # 替换为实际的潮汐站 ID

# API 服务端口（可选）
API_PORT = 8082
```

## 安装部署

### 1. 安装依赖

```bash
cd /root/git/dongshanTide
bash start.sh
```

启动脚本会自动：
- 创建 Python 虚拟环境
- 安装依赖包
- 启动 FastAPI 服务

### 2. 手动启动

```bash
cd /root/git/dongshanTide/src
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

### 3. 访问服务

- H5 页面：http://localhost:8082/
- API 文档：http://localhost:8082/docs
- 健康检查：http://localhost:8082/api/health

## API 接口

### GET /api/tide

查询潮汐和天气数据

**参数**：
- `date` (必填): 日期，格式 yyyyMMdd，例如 20260218
- `location` (可选): 景点代码，默认 nanyu
  - `nanyu`: 南屿（喵吉灯塔）
  - `yugusha`: 鱼骨沙洲
  - `hukong`: 虎崆滴玉
  - `huyu`: 虎屿/象屿

**示例**：
```bash
curl "http://localhost:8082/api/tide?date=20260218&location=nanyu"
```

**响应**：
```json
{
  "date": "20260218",
  "location": "nanyu",
  "windows": [
    {
      "low_tide_time": "08:30",
      "start_time": "06:00",
      "end_time": "11:00"
    }
  ],
  "weather": {
    "text": "晴",
    "temp": "18"
  }
}
```

## 域名配置

项目支持以下域名（需在 DNS 和 Nginx 中配置）：
- sea.petrezhu.cn
- tide.petrezhu.cn
- chaoxi.petrezhu.cn

### Nginx 配置示例

```nginx
server {
    listen 80;
    server_name sea.petrezhu.cn tide.petrezhu.cn chaoxi.petrezhu.cn;
    
    location / {
        proxy_pass http://127.0.0.1:8082;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 故障排查

### 1. API 返回 403 Invalid Host

**原因**：API KEY 的 API Host 配置不正确

**解决**：
1. 登录和风天气控制台
2. 进入项目管理
3. 检查 API Host 设置
4. 免费订阅必须使用 `devapi.qweather.com`

### 2. 潮汐数据获取失败

**原因**：
- LocationID 不正确
- API KEY 没有海洋数据权限
- 免费订阅可能不支持潮汐 API

**解决**：
1. 检查 `TIDE_LOCATION_ID` 配置
2. 确认 API KEY 订阅包含海洋数据权限
3. 考虑升级到付费订阅

### 3. 天气数据获取失败

**原因**：网络问题或 API 限流

**解决**：
- 检查网络连接
- 查看 API 请求配额（免费订阅 50000 次/月）

## 开发说明

### 项目结构

```
/root/git/dongshanTide/
├── src/
│   ├── static/
│   │   └── index.html      # H5 前端页面
│   ├── main.py             # FastAPI 主程序
│   ├── service.py          # 潮汐服务
│   ├── config.py           # 配置文件
│   └── requirements.txt    # Python 依赖
├── start.sh                # 启动脚本
└── README.md               # 本文件
```

### 核心逻辑

1. **潮汐数据获取**：调用和风天气潮汐 API
2. **低潮点筛选**：从 `tideTable` 中筛选 type=L 的记录
3. **白天时间过滤**：根据月份判断夏令时/冬令时，过滤白天的低潮点
4. **时间窗口计算**：低潮点前后各 2.5 小时
5. **天气查询**：调用实时天气 API
6. **异常天气判断**：检测台风、暴雨、大雨等关键词

## 参考资料

- 和风天气开发文档：https://dev.qweather.com/docs/
- 潮汐 API：https://dev.qweather.com/docs/api/ocean/tide/
- 实时天气 API：https://dev.qweather.com/docs/api/weather/weather-now/

## 许可证

MIT License

## 作者

零天 (Coder Agent)

---

**注意**：本项目仅供参考，实际出行请以官方潮汐表和天气预报为准。
