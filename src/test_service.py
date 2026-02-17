"""
测试脚本 - 使用模拟数据测试潮汐计算逻辑
"""
from datetime import datetime
from service import TideService

# 模拟潮汐数据
mock_tide_data = {
    "code": "200",
    "updateTime": "2026-02-18T00:00+08:00",
    "fxLink": "https://www.qweather.com",
    "tideTable": [
        {
            "fxTime": "2026-02-18T02:30+08:00",
            "height": "0.5",
            "type": "L"
        },
        {
            "fxTime": "2026-02-18T08:45+08:00",
            "height": "3.2",
            "type": "H"
        },
        {
            "fxTime": "2026-02-18T14:20+08:00",
            "height": "0.8",
            "type": "L"
        },
        {
            "fxTime": "2026-02-18T20:15+08:00",
            "height": "3.5",
            "type": "H"
        }
    ]
}

# 创建服务实例
service = TideService("test_key", "test_location")

# 测试计算可游玩时间窗口
print("=" * 50)
print("测试潮汐时间窗口计算")
print("=" * 50)

date_str = "20260218"
windows = service.calculate_playable_windows(mock_tide_data, date_str)

print(f"\n日期: {date_str}")
print(f"找到 {len(windows)} 个可游玩时间窗口:\n")

for i, window in enumerate(windows, 1):
    print(f"窗口 {i}:")
    print(f"  低潮时间: {window['low_tide_time']}")
    print(f"  可游玩时段: {window['start_time']} ~ {window['end_time']}")
    print()

# 测试夏令时
print("=" * 50)
print("测试夏令时（7月）")
print("=" * 50)

mock_tide_data_summer = {
    "code": "200",
    "tideTable": [
        {
            "fxTime": "2026-07-15T05:00+08:00",
            "height": "0.6",
            "type": "L"
        },
        {
            "fxTime": "2026-07-15T11:30+08:00",
            "height": "0.7",
            "type": "L"
        },
        {
            "fxTime": "2026-07-15T18:00+08:00",
            "height": "0.5",
            "type": "L"
        }
    ]
}

date_str_summer = "20260715"
windows_summer = service.calculate_playable_windows(mock_tide_data_summer, date_str_summer)

print(f"\n日期: {date_str_summer}")
print(f"找到 {len(windows_summer)} 个可游玩时间窗口:\n")

for i, window in enumerate(windows_summer, 1):
    print(f"窗口 {i}:")
    print(f"  低潮时间: {window['low_tide_time']}")
    print(f"  可游玩时段: {window['start_time']} ~ {window['end_time']}")
    print()

print("=" * 50)
print("测试完成")
print("=" * 50)
