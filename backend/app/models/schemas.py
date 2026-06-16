"""
PTL系统数据模型定义
使用Pydantic进行数据验证和序列化
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== 标签相关模型 ====================

class TagInfo(BaseModel):
    """标签信息模型"""
    mac: str = Field(..., description="标签MAC地址")
    routerId: int = Field(..., description="所属基站ID")
    power: int = Field(..., description="电量百分比")
    rssi: int = Field(..., description="信号强度")
    hardwareVersion: str = Field(default="", description="硬件版本")
    softwareVersion: str = Field(default="", description="软件版本")
    width: int = Field(default=0, description="屏幕宽度")
    height: int = Field(default=0, description="屏幕高度")
    screenType: int = Field(default=0, description="屏幕类型")
    showStyle: str = Field(default="", description="当前样式")
    state: bool = Field(default=True, description="在线状态")
    status: int = Field(default=0, description="状态码")
    tagRegisterEN: int = Field(default=0, description="注册开关")
    manufacture: Optional[str] = Field(default="", description="制造商")
    serialNumber: Optional[str] = Field(default="", description="序列号")
    productionBatch: Optional[str] = Field(default="", description="生产批次")
    shopNumber: Optional[str] = Field(default="", description="店铺编号")
    lastOpreateTime: Optional[str] = Field(default="", description="最后操作时间")


class QueryTagsRequest(BaseModel):
    """查询指定标签请求"""
    tags: List[str] = Field(..., description="标签MAC地址列表")


class QueryTagsByRouterRequest(BaseModel):
    """根据基站查询标签请求"""
    routers: List[int] = Field(..., description="基站ID列表")


# ==================== 屏幕刷新相关模型 ====================

class RefreshScreenByImgRequest(BaseModel):
    """Base64图片刷新屏幕请求"""
    mac: str = Field(..., description="标签MAC地址")
    content: str = Field(..., description="Base64图片数据")
    ledrgb: str = Field(default="ff0000", description="LED颜色")
    ledstate: int = Field(default=0, description="LED状态")
    outtime: int = Field(default=30, description="超时时间")
    cmdtoken: Optional[str] = Field(default="", description="命令标识")


class UpdateScreenRequest(BaseModel):
    """模板刷新屏幕请求"""
    mac: str = Field(..., description="标签MAC地址")
    mappingtype: int = Field(..., description="映射类型")
    styleid: int = Field(..., description="样式ID")
    ledrgb: str = Field(default="ff0000", description="LED颜色")
    ledstate: str = Field(default="0", description="LED状态")
    outtime: str = Field(default="6", description="超时时间")
    cmdtoken: Optional[str] = Field(default="", description="命令标识")

    # 动态字段（根据模板不同而不同）
    class Config:
        extra = "allow"  # 允许额外字段


# ==================== 点灯相关模型 ====================

class LightTagLedRequest(BaseModel):
    """点灯请求"""
    mac: str = Field(..., description="标签MAC地址")
    lednum: str = Field(default="255", description="LED编号")
    timeout: int = Field(default=10, description="超时时间")
    ledrgb: str = Field(default="ff0000", description="LED颜色")
    ledmode: int = Field(default=0, description="LED模式")
    buzzer: int = Field(default=0, description="蜂鸣器")
    reserve: Optional[str] = Field(default="reserve", description="保留字段")


class CtrlShelfIndicatorRequest(BaseModel):
    """控制货架指示器请求"""
    mac: str = Field(..., description="指示器MAC地址")
    timeout: int = Field(default=0, description="超时时间")
    ledrgb: str = Field(default="ffff00", description="LED颜色")
    ledmode: int = Field(default=0, description="LED模式")
    buzzer: int = Field(default=0, description="蜂鸣器")
    cmdtoken: Optional[str] = Field(default="reserve", description="命令标识")
    reserve: Optional[str] = Field(default="reserve", description="保留字段")


# ==================== 回调相关模型 ====================

class ButtonCallback(BaseModel):
    """按键回调数据"""
    mac: str = Field(..., description="标签MAC地址")
    result: int = Field(..., description="按键结果：0=右下, 1=左上, 2=左中, 3=左下")


class ReportCallback(BaseModel):
    """电量上报回调数据"""
    mac: str = Field(..., description="标签MAC地址")
    routerID: int = Field(..., description="基站ID")
    rssi: int = Field(..., description="信号强度")
    power: int = Field(..., description="电量百分比")


class PrintRequestCallback(BaseModel):
    """打印请求回调数据"""
    mac: str = Field(..., description="标签MAC地址")
    result: int = Field(..., description="结果")


class CallbackData(BaseModel):
    """回调数据模型"""
    type: str = Field(..., description="回调类型")
    mac: str = Field(..., description="标签MAC地址")
    data: Dict[str, Any] = Field(..., description="原始数据")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat(), description="时间戳")


# ==================== 回调设置相关模型 ====================

class CallbackSetting(BaseModel):
    """回调设置"""
    id: Optional[int] = Field(default=None, description="ID")
    description: str = Field(..., description="回调类型描述")
    callBackUrl: str = Field(..., description="回调URL")
    authorization: str = Field(default="", description="授权信息")
    userid: str = Field(default="18", description="用户ID")


class SetCallbackRequest(BaseModel):
    """设置回调请求"""
    description: str = Field(..., description="回调类型描述")
    callBackUrl: str = Field(..., description="回调URL")
    Authorization: str = Field(default="", description="授权信息")
    userid: str = Field(default="18", description="用户ID")


# ==================== 模板相关模型 ====================

class StyleInfo(BaseModel):
    """样式信息"""
    id: int = Field(..., description="样式ID")
    name: str = Field(..., description="样式名称")
    mappingtype: Optional[int] = Field(default=None, description="映射类型")
    fields: Optional[List[Dict[str, Any]]] = Field(default=None, description="字段列表")


class GetStyleMsgRequest(BaseModel):
    """获取样式详情请求"""
    id: int = Field(..., description="样式ID")
    name: Optional[str] = Field(default="", description="样式名称")


# ==================== 响应模型 ====================

class PTLResponse(BaseModel):
    """PTL系统通用响应"""
    resultCode: int = Field(..., description="结果码")
    resultMsg: str = Field(..., description="结果消息")
    datalist: Optional[List[Any]] = Field(default=None, description="数据列表")


class ErrorResponse(BaseModel):
    """错误响应"""
    error: str = Field(..., description="错误信息")
    detail: Optional[str] = Field(default=None, description="详细信息")


# ==================== 数据库响应模型 ====================

class TagResponse(BaseModel):
    """标签响应模型"""
    id: int = Field(..., description="ID")
    mac: str = Field(..., description="标签MAC地址")
    hardwareVersion: Optional[str] = Field(default="", description="硬件版本")
    height: Optional[int] = Field(default=None, description="高度")
    manufacture: Optional[str] = Field(default="", description="制造商")
    power: Optional[int] = Field(default=None, description="电量")
    productionBatch: Optional[str] = Field(default="", description="生产批次")
    routerId: Optional[int] = Field(default=None, description="所属基站ID")
    rssi: Optional[int] = Field(default=None, description="信号强度")
    screenType: Optional[int] = Field(default=None, description="屏幕类型")
    serialNumber: Optional[str] = Field(default="", description="序列号")
    serverAddr: Optional[str] = Field(default="", description="服务器地址")
    shopNumber: Optional[str] = Field(default="", description="门店编号")
    showStyle: Optional[str] = Field(default="", description="当前样式")
    softwareVersion: Optional[str] = Field(default="", description="软件版本")
    state: bool = Field(default=False, description="在线状态")
    status: Optional[int] = Field(default=None, description="状态码")
    tagRegisterEN: Optional[int] = Field(default=None, description="标签注册状态")
    width: Optional[int] = Field(default=None, description="宽度")
    createdAt: datetime = Field(..., description="创建时间")
    updatedAt: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}


class RouterResponse(BaseModel):
    """基站响应模型"""
    id: int = Field(..., description="ID")
    routerId: int = Field(..., description="基站ID")
    name: Optional[str] = Field(default="", description="基站名称")
    ip: Optional[str] = Field(default="", description="IP地址")
    state: bool = Field(default=False, description="在线状态")
    frequency: Optional[int] = Field(default=None, description="频率")
    hardVersion: Optional[str] = Field(default="", description="硬件版本")
    softVersion: Optional[str] = Field(default="", description="软件版本")
    serialNumber: Optional[str] = Field(default="", description="序列号")
    productBatch: Optional[str] = Field(default="", description="生产批次")
    shopid: Optional[int] = Field(default=None, description="门店ID")
    longPeriod: Optional[float] = Field(default=None, description="长周期")
    shortPeriod: Optional[float] = Field(default=None, description="短周期")
    tagRegisterEN: Optional[int] = Field(default=None, description="标签注册状态")
    updateState: Optional[int] = Field(default=None, description="更新状态")
    createdAt: datetime = Field(..., description="创建时间")
    updatedAt: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}


class StyleResponse(BaseModel):
    """模板响应模型"""
    id: int = Field(..., description="ID")
    styleId: int = Field(..., description="模板ID")
    name: str = Field(..., description="模板名称")
    descriptor: Optional[str] = Field(default="", description="描述")
    type: Optional[int] = Field(default=None, description="类型")
    width: Optional[int] = Field(default=None, description="宽度")
    height: Optional[int] = Field(default=None, description="高度")
    mappingtype: Optional[int] = Field(default=None, description="映射类型")
    previewImgName: Optional[str] = Field(default="", description="预览图名称")
    styleFields: Optional[str] = Field(default="[]", description="字段列表JSON")
    backgroundId: Optional[int] = Field(default=None, description="背景ID")
    createdAt: datetime = Field(..., description="创建时间")
    updatedAt: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}
