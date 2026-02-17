# 快速启动指南 🚀

## 1. 启动服务（模拟数据模式）

```bash
cd /root/git/dongshanTide
bash start.sh
```

服务将在 http://localhost:8081 启动

## 2. 访问页面

在浏览器打开: http://localhost:8081/

## 3. 测试 API

```bash
# 健康检查
curl http://localhost:8081/api/health

# 查询今天的潮汐
curl "http://localhost:8081/api/tide?date=$(date +%Y%m%d)&location=nanyu"
```

## 4. 切换到真实 API（可选）

1. 编辑配置文件:
```bash
nano /root/git/dongshanTide/src/config.py
```

2. 修改以下配置:
```python
USE_MOCK_DATA = False  # 改为 False
TIDE_LOCATION_ID = "P66134"  # 填入正确的潮汐站 ID
```

3. 重启服务:
```bash
cd /root/git/dongshanTide
pkill -f "python3 main.py"
bash start.sh
```

## 5. 部署为系统服务（可选）

```bash
cd /root/git/dongshanTide
bash deploy.sh
```

部署后可以使用 systemctl 管理:
```bash
# 查看状态
sudo systemctl status dongshantide

# 重启服务
sudo systemctl restart dongshantide

# 查看日志
sudo journalctl -u dongshantide -f
```

## 6. 配置 Nginx 反向代理（可选）

创建 Nginx 配置文件:
```bash
sudo nano /etc/nginx/sites-available/dongshantide
```

添加以下内容:
```nginx
server {
    listen 80;
    server_name sea.petrezhu.cn tide.petrezhu.cn chaoxi.petrezhu.cn;
    
    location / {
        proxy_pass http://127.0.0.1:8081;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

启用配置:
```bash
sudo ln -s /etc/nginx/sites-available/dongshantide /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

## 常见问题

### Q: 服务启动失败？
A: 检查端口 8081 是否被占用:
```bash
lsof -i :8081
```

### Q: API 返回错误？
A: 查看服务日志:
```bash
tail -f /tmp/tide_server.log
# 或
sudo journalctl -u dongshantide -n 50
```

### Q: 前端页面无法访问？
A: 确认服务正在运行:
```bash
curl http://localhost:8081/api/health
```

## 更多信息

- 完整文档: [README.md](README.md)
- API 测试: [API_TEST.md](API_TEST.md)
- 项目总结: [SUMMARY.md](SUMMARY.md)
