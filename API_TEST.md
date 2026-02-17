# API 测试文档

## 测试环境

- 本地开发：http://localhost:8082
- 生产环境：http://sea.petrezhu.cn

## 1. 健康检查

```bash
curl http://localhost:8082/api/health
```

**预期响应**：
```json
{
  "status": "ok",
  "service": "dongshan-tide-api",
  "version": "1.0.0"
}
```

## 2. 查询潮汐（今天）

```bash
# 获取今天的日期
TODAY=$(date +%Y%m%d)

# 查询南屿的潮汐
curl "http://localhost:8082/api/tide?date=${TODAY}&location=nanyu"
```

**预期响应**：
```json
{
  "date": "20260218",
  "location": "nanyu",
  "windows": [
    {
      "low_tide_time": "14:20",
      "start_time": "11:50",
      "end_time": "16:50"
    }
  ],
  "weather": {
    "text": "晴",
    "temp": "18"
  }
}
```

## 3. 查询不同景点

```bash
# 鱼骨沙洲
curl "http://localhost:8082/api/tide?date=20260218&location=yugusha"

# 虎崆滴玉
curl "http://localhost:8082/api/tide?date=20260218&location=hukong"

# 虎屿/象屿
curl "http://localhost:8082/api/tide?date=20260218&location=huyu"
```

## 4. 查询未来日期

```bash
# 明天
TOMORROW=$(date -d "+1 day" +%Y%m%d)
curl "http://localhost:8082/api/tide?date=${TOMORROW}&location=nanyu"

# 后天
DAY_AFTER=$(date -d "+2 days" +%Y%m%d)
curl "http://localhost:8082/api/tide?date=${DAY_AFTER}&location=nanyu"
```

## 5. 错误测试

### 无效的日期格式
```bash
curl "http://localhost:8082/api/tide?date=2026-02-18&location=nanyu"
```

**预期响应**：
```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": ["query", "date"],
      "msg": "String should match pattern '^\\d{8}$'"
    }
  ]
}
```

### 无效的景点代码
```bash
curl "http://localhost:8082/api/tide?date=20260218&location=invalid"
```

**预期响应**：
```json
{
  "detail": "无效的景点代码"
}
```

## 6. 浏览器测试

直接在浏览器访问：

- 首页：http://localhost:8082/
- API 文档：http://localhost:8082/docs
- 健康检查：http://localhost:8082/api/health

## 7. 性能测试

```bash
# 使用 ab (Apache Bench) 进行压力测试
ab -n 100 -c 10 "http://localhost:8082/api/health"

# 使用 wrk 进行压力测试
wrk -t4 -c100 -d30s "http://localhost:8082/api/health"
```

## 8. 日志查看

```bash
# 查看服务日志
sudo journalctl -u dongshantide -f

# 查看最近 50 条日志
sudo journalctl -u dongshantide -n 50

# 查看错误日志
sudo journalctl -u dongshantide -p err
```

## 常见问题

### 1. API 返回 403 Invalid Host

**原因**：和风天气 API KEY 的 Host 配置不正确

**解决**：
1. 登录和风天气控制台
2. 检查项目的 API Host 设置
3. 免费订阅必须使用 `devapi.qweather.com`

### 2. 潮汐数据为空

**原因**：
- LocationID 不正确
- 该日期没有潮汐数据
- API 权限不足

**解决**：
1. 检查 `config.py` 中的 `TIDE_LOCATION_ID`
2. 确认 API KEY 有海洋数据权限
3. 尝试查询其他日期

### 3. 天气数据为 null

**原因**：天气 API 请求失败（非致命错误）

**影响**：不影响潮汐数据查询，只是缺少天气信息

**解决**：检查网络连接和 API 配额

## 模拟数据测试

如果和风天气 API 暂时不可用，可以修改 `service.py` 使用模拟数据：

```python
# 在 TideService 类中添加
async def get_tide_data(self, date: str) -> Dict:
    # 返回模拟数据用于测试
    return {
        "code": "200",
        "updateTime": f"{date[:4]}-{date[4:6]}-{date[6:]}T00:00+08:00",
        "tideTable": [
            {
                "fxTime": f"{date[:4]}-{date[4:6]}-{date[6:]}T08:30+08:00",
                "height": "0.6",
                "type": "L"
            },
            {
                "fxTime": f"{date[:4]}-{date[4:6]}-{date[6:]}T14:45+08:00",
                "height": "0.8",
                "type": "L"
            }
        ]
    }
```

这样可以先测试前端和计算逻辑，等 API 配置好后再切换回真实数据。
