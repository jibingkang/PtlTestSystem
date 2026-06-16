"""
数据库模型定义
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Tag(Base):
    """标签模型"""
    __tablename__ = "tags"
    
    id = Column(Integer, primary_key=True, index=True)
    mac = Column(String(50), unique=True, index=True, nullable=False)
    
    # 新增字段
    hardwareVersion = Column(String(20))    # 硬件版本
    height = Column(Integer)                # 高度
    manufacture = Column(String(50))        # 制造商
    power = Column(Integer)                 # 电量
    productionBatch = Column(String(20))    # 生产批次
    routerId = Column(Integer)              # 基站ID
    rssi = Column(Integer)                  # 信号强度
    screenType = Column(Integer)            # 屏幕类型
    serialNumber = Column(String(50))       # 序列号
    serverAddr = Column(String(100))        # 服务器地址
    shopNumber = Column(String(20))         # 门店编号
    showStyle = Column(String(100))         # 当前样式
    softwareVersion = Column(String(20))    # 软件版本
    state = Column(Boolean, default=False)  # 在线状态
    status = Column(Integer)                # 状态码
    tagRegisterEN = Column(Integer)         # 标签注册状态
    width = Column(Integer)                 # 宽度
    
    createdAt = Column(DateTime, default=datetime.now)
    updatedAt = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Router(Base):
    """基站模型"""
    __tablename__ = "routers"
    
    id = Column(Integer, primary_key=True, index=True)
    routerId = Column(Integer, unique=True, index=True, nullable=False)
    name = Column(String(100))
    ip = Column(String(50))
    state = Column(Boolean, default=False)
    
    # 新增字段
    frequency = Column(Integer)               # 频率
    hardVersion = Column(String(20))          # 硬件版本
    longPeriod = Column(Float)                # 长周期
    masterRouterMac = Column(String(50))      # 主路由器MAC
    productBatch = Column(String(20))         # 生产批次
    serialNumber = Column(String(50))         # 序列号
    shopid = Column(Integer)                  # 门店ID
    shortPeriod = Column(Float)               # 短周期
    softVersion = Column(String(20))          # 软件版本
    tagRegisterEN = Column(Integer)           # 标签注册状态
    updateState = Column(Integer)             # 更新状态
    
    createdAt = Column(DateTime, default=datetime.now)
    updatedAt = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Style(Base):
    """模板模型"""
    __tablename__ = "styles"
    
    id = Column(Integer, primary_key=True, index=True)
    styleId = Column(Integer, unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    descriptor = Column(String(200))
    type = Column(Integer)
    width = Column(Integer)
    height = Column(Integer)
    mappingtype = Column(Integer)
    previewImgName = Column(String(200))
    styleFields = Column(Text)
    backgroundId = Column(Integer)
    createdAt = Column(DateTime, default=datetime.now)
    updatedAt = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class SystemConfig(Base):
    """系统配置模型"""
    __tablename__ = "system_config"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)
    value = Column(String(500))
    description = Column(String(200))
    createdAt = Column(DateTime, default=datetime.now)
    updatedAt = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Task(Base):
    """批次任务模型"""
    __tablename__ = "tasks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(String(32), unique=True, index=True, comment="任务唯一ID(毫秒时间戳)")
    type = Column(String(32), nullable=False, comment="任务类型: refresh / light")
    description = Column(String(200), comment="描述: 刷屏 / 点灯")
    cmdtoken = Column(String(32), comment="指令token，用于回调匹配")
    style_id = Column(Integer, comment="使用的模板ID")
    style_name = Column(String(100), comment="模板名称")
    
    total_count = Column(Integer, default=0, comment="总标签数")
    sent_count = Column(Integer, default=0, comment="已发送数")
    success_count = Column(Integer, default=0, comment="成功数(回调确认)")
    failed_count = Column(Integer, default=0, comment="失败数(含超时)")
    timeout_count = Column(Integer, default=0, comment="超时数")
    
    tags_json = Column(Text, comment="标签MAC列表 JSON")
    tag_results_json = Column(Text, comment="每个标签的详细结果 JSON")
    status = Column(String(20), default="running", comment="running / completed / partial")
    
    created_at = Column(DateTime, default=datetime.now, comment="任务开始时间")
    finished_at = Column(DateTime, comment="任务结束时间")


class PageFlipRecord(Base):
    """翻页测试数据记录"""
    __tablename__ = "page_flip_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    mac = Column(String(50), index=True, nullable=False, comment="标签MAC地址")
    style_id = Column(Integer, nullable=False, comment="模板ID")
    style_name = Column(String(100), comment="模板名称")
    mappingtype = Column(Integer, default=791, comment="映射类型")
    ledrgb = Column(String(10), default="ff0000", comment="亮灯颜色")
    ledmode = Column(Integer, default=0, comment="亮灯模式")
    outtime = Column(Integer, default=30, comment="超时时间(秒)")
    fields_json = Column(Text, comment="模板字段JSON")
    update_status = Column(Integer, default=0, comment="更新状态: 0=未更新, 1=成功, 2=失败")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
