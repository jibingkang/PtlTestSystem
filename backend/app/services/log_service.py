"""
日志服务
记录所有操作和回调数据
"""
import logging
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import deque
import json


class LogService:
    """日志服务类"""

    def __init__(self, max_logs: int = 10000):
        """
        初始化日志服务

        Args:
            max_logs: 最大保存日志数量
        """
        self.max_logs = max_logs
        self.logs: deque = deque(maxlen=max_logs)
        self.logger = logging.getLogger(__name__)

        # 确保日志目录存在
        os.makedirs("logs", exist_ok=True)

        # 配置文件日志
        self._setup_file_logger()

    def _setup_file_logger(self):
        """配置文件日志记录器"""
        file_handler = logging.FileHandler(
            "logs/ptl_test.log",
            encoding="utf-8",
            mode="a"
        )
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        self.logger.setLevel(logging.INFO)

    def add(self, log_data: Dict[str, Any]) -> None:
        """
        添加日志

        Args:
            log_data: 日志数据
        """
        # 确保有timestamp字段
        if "timestamp" not in log_data:
            log_data["timestamp"] = datetime.now().isoformat()

        # 添加到内存日志
        self.logs.append(log_data)

        # 写入文件日志
        log_str = json.dumps(log_data, ensure_ascii=False)
        self.logger.info(log_str)

    def get_logs(
        self,
        limit: int = 100,
        log_type: Optional[str] = None,
        mac: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        获取日志列表

        Args:
            limit: 返回数量限制
            log_type: 日志类型筛选
            mac: MAC地址筛选

        Returns:
            日志列表
        """
        logs = list(self.logs)

        # 类型筛选
        if log_type:
            logs = [log for log in logs if log.get("type") == log_type]

        # MAC地址筛选
        if mac:
            logs = [log for log in logs if log.get("mac") == mac]

        # 限制数量并倒序返回（最新的在前）
        return logs[-limit:][::-1]

    def clear(self) -> None:
        """清空日志"""
        self.logs.clear()
        self.logger.info("日志已清空")

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取日志统计信息

        Returns:
            统计信息
        """
        logs = list(self.logs)

        # 统计各类型数量
        type_counts = {}
        for log in logs:
            log_type = log.get("type", "unknown")
            type_counts[log_type] = type_counts.get(log_type, 0) + 1

        return {
            "total": len(logs),
            "type_counts": type_counts,
            "max_logs": self.max_logs
        }


# 创建全局日志服务实例
log_service = LogService()
