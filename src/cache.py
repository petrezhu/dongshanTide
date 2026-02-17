"""
潮汐数据缓存模块
"""
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict
from pathlib import Path


class TideCache:
    def __init__(self, cache_dir: str = "data/cache"):
        """
        初始化缓存
        
        Args:
            cache_dir: 缓存目录路径
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.expire_days = 7  # 缓存过期天数
    
    def _get_cache_path(self, location_id: str, date: str) -> Path:
        """
        获取缓存文件路径
        
        Args:
            location_id: 潮汐站 ID
            date: 日期字符串 yyyyMMdd
            
        Returns:
            缓存文件路径
        """
        return self.cache_dir / f"{location_id}_{date}.json"
    
    def get(self, location_id: str, date: str) -> Optional[Dict]:
        """
        从缓存读取潮汐数据
        
        Args:
            location_id: 潮汐站 ID
            date: 日期字符串 yyyyMMdd
            
        Returns:
            缓存的潮汐数据，如果不存在或已过期则返回 None
        """
        cache_path = self._get_cache_path(location_id, date)
        
        if not cache_path.exists():
            return None
        
        # 检查缓存是否过期
        file_mtime = datetime.fromtimestamp(cache_path.stat().st_mtime)
        if datetime.now() - file_mtime > timedelta(days=self.expire_days):
            # 缓存过期，删除文件
            cache_path.unlink()
            return None
        
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"读取缓存失败: {e}")
            return None
    
    def set(self, location_id: str, date: str, data: Dict) -> bool:
        """
        将潮汐数据写入缓存
        
        Args:
            location_id: 潮汐站 ID
            date: 日期字符串 yyyyMMdd
            data: 潮汐数据
            
        Returns:
            是否写入成功
        """
        cache_path = self._get_cache_path(location_id, date)
        
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"写入缓存失败: {e}")
            return False
    
    def clear_expired(self):
        """清理过期缓存"""
        now = datetime.now()
        for cache_file in self.cache_dir.glob("*.json"):
            file_mtime = datetime.fromtimestamp(cache_file.stat().st_mtime)
            if now - file_mtime > timedelta(days=self.expire_days):
                cache_file.unlink()
                print(f"已删除过期缓存: {cache_file.name}")


class WeatherCache:
    """逐小时天气预报内存缓存（1小时过期）"""
    
    def __init__(self, expire_minutes: int = 60):
        self._cache: Dict[str, dict] = {}
        self.expire_minutes = expire_minutes
    
    def get(self, key: str) -> Optional[list]:
        entry = self._cache.get(key)
        if entry is None:
            return None
        if datetime.now() - entry["ts"] > timedelta(minutes=self.expire_minutes):
            del self._cache[key]
            return None
        return entry["data"]
    
    def set(self, key: str, data: list):
        self._cache[key] = {"data": data, "ts": datetime.now()}
