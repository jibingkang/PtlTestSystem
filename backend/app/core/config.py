"""
PTL测试系统配置文件
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """系统配置"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    # PTL系统API地址
    PTL_BASE_URL: str = "http://192.168.1.88:9090"

    # 本服务配置
    SERVER_PORT: int = 3000           # API服务端口

    # 回调URL配置（需要配置到PTL系统）
    CALLBACK_URL: str = "http://localhost:3000/api/callback"

    # PTL接口路径配置
    CTRL_SHELF_INDICATOR_PATH: str = "/wms/associate/ctrlShelfIndicator"    # 控制货架指示器（点灯）
    UPDATE_SCREEN_PATH: str = "/wms/associate/updateScreen"                  # 模板刷新屏幕
    LIGHT_TAGS_LED_PATH: str = "/wms/associate/lightTagsLed"                # 单独点灯
    REFRESH_SCREEN_BY_IMG_PATH: str = "/wms/associate/refreshScreenByImgdata"  # Base64图片刷新

    # 日志配置
    LOG_FILE: str = "logs/ptl_test.log"
    LOG_MAX_SIZE: int = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT: int = 5


# 创建全局配置实例
settings = Settings()
