"""
数据模型模块初始化
"""
from .schemas import *

__all__ = [
    "TagInfo",
    "QueryTagsRequest",
    "QueryTagsByRouterRequest",
    "RefreshScreenByImgRequest",
    "UpdateScreenRequest",
    "LightTagLedRequest",
    "CtrlShelfIndicatorRequest",
    "ButtonCallback",
    "ReportCallback",
    "PrintRequestCallback",
    "CallbackData",
    "CallbackSetting",
    "SetCallbackRequest",
    "StyleInfo",
    "GetStyleMsgRequest",
    "PTLResponse",
    "ErrorResponse"
]
