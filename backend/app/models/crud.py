"""
数据库操作工具
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .database import Base, Tag, Router, Style, SystemConfig, Task, PageFlipRecord
from datetime import datetime
import json

# SQLite数据库连接
SQLALCHEMY_DATABASE_URL = "sqlite:///./ptl_test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建数据库表
def init_db():
    Base.metadata.create_all(bind=engine)

# 获取数据库会话
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ========== 标签操作 ==========

def get_all_tags(db):
    """获取所有标签"""
    return db.query(Tag).all()

def get_tag_by_mac(db, mac):
    """根据MAC获取标签"""
    return db.query(Tag).filter(Tag.mac == mac).first()

def create_or_update_tag(db, data):
    """创建或更新标签"""
    tag = get_tag_by_mac(db, data.get("mac"))
    if tag:
        # 更新所有字段
        tag.hardwareVersion = data.get("hardwareVersion", tag.hardwareVersion)
        tag.height = data.get("height", tag.height)
        tag.manufacture = data.get("manufacture", tag.manufacture)
        tag.power = data.get("power", tag.power)
        tag.productionBatch = data.get("productionBatch", tag.productionBatch)
        tag.routerId = data.get("routerId", tag.routerId)
        tag.rssi = data.get("rssi", tag.rssi)
        tag.screenType = data.get("screenType", tag.screenType)
        tag.serialNumber = data.get("serialNumber", tag.serialNumber)
        tag.serverAddr = data.get("serverAddr", tag.serverAddr)
        tag.shopNumber = data.get("shopNumber", tag.shopNumber)
        tag.showStyle = data.get("showStyle", tag.showStyle)
        tag.softwareVersion = data.get("softwareVersion", tag.softwareVersion)
        tag.state = data.get("state", tag.state)
        tag.status = data.get("status", tag.status)
        tag.tagRegisterEN = data.get("tagRegisterEN", tag.tagRegisterEN)
        tag.width = data.get("width", tag.width)
        tag.updatedAt = datetime.now()
    else:
        tag = Tag(
            mac=data["mac"],
            hardwareVersion=data.get("hardwareVersion"),
            height=data.get("height"),
            manufacture=data.get("manufacture"),
            power=data.get("power"),
            productionBatch=data.get("productionBatch"),
            routerId=data.get("routerId"),
            rssi=data.get("rssi"),
            screenType=data.get("screenType"),
            serialNumber=data.get("serialNumber"),
            serverAddr=data.get("serverAddr"),
            shopNumber=data.get("shopNumber"),
            showStyle=data.get("showStyle"),
            softwareVersion=data.get("softwareVersion"),
            state=data.get("state", False),
            status=data.get("status"),
            tagRegisterEN=data.get("tagRegisterEN"),
            width=data.get("width")
        )
        db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag

def batch_create_or_update_tags(db, tags):
    """批量创建或更新标签"""
    for tag_data in tags:
        create_or_update_tag(db, tag_data)
    db.commit()

def delete_tag(db, mac):
    """删除标签"""
    tag = get_tag_by_mac(db, mac)
    if tag:
        db.delete(tag)
        db.commit()
        return True
    return False


# ========== 基站操作 ==========

def get_all_routers(db):
    """获取所有基站"""
    return db.query(Router).all()

def get_router_by_id(db, router_id):
    """根据ID获取基站"""
    return db.query(Router).filter(Router.routerId == router_id).first()

def create_or_update_router(db, data):
    """创建或更新基站"""
    router = get_router_by_id(db, data.get("routerId") or data.get("id"))
    if router:
        router.name = data.get("name", router.name)
        router.ip = data.get("ip", router.ip)
        router.state = data.get("state", router.state)
        router.frequency = data.get("frequency", router.frequency)
        router.hardVersion = data.get("hardVersion", router.hardVersion)
        router.longPeriod = data.get("longPeriod", router.longPeriod)
        router.masterRouterMac = data.get("masterRouterMac", router.masterRouterMac)
        router.productBatch = data.get("productBatch", router.productBatch)
        router.serialNumber = data.get("serialNumber", router.serialNumber)
        router.shopid = data.get("shopid", router.shopid)
        router.shortPeriod = data.get("shortPeriod", router.shortPeriod)
        router.softVersion = data.get("softVersion", router.softVersion)
        router.tagRegisterEN = data.get("tagRegisterEN", router.tagRegisterEN)
        router.updateState = data.get("updateState", router.updateState)
        router.updatedAt = datetime.now()
    else:
        router = Router(
            routerId=data["routerId"] if "routerId" in data else data["id"],
            name=data.get("name"),
            ip=data.get("ip"),
            state=data.get("state", False),
            frequency=data.get("frequency"),
            hardVersion=data.get("hardVersion"),
            longPeriod=data.get("longPeriod"),
            masterRouterMac=data.get("masterRouterMac"),
            productBatch=data.get("productBatch"),
            serialNumber=data.get("serialNumber"),
            shopid=data.get("shopid"),
            shortPeriod=data.get("shortPeriod"),
            softVersion=data.get("softVersion"),
            tagRegisterEN=data.get("tagRegisterEN"),
            updateState=data.get("updateState")
        )
        db.add(router)
    db.commit()
    db.refresh(router)
    return router

def batch_create_or_update_routers(db, routers):
    """批量创建或更新基站"""
    for router_data in routers:
        create_or_update_router(db, router_data)
    db.commit()

def delete_router(db, router_id):
    """删除基站"""
    router = get_router_by_id(db, router_id)
    if router:
        db.delete(router)
        db.commit()
        return True
    return False


# ========== 模板操作 ==========

def get_all_styles(db):
    """获取所有模板"""
    return db.query(Style).all()

def get_style_by_id(db, style_id):
    """根据ID获取模板"""
    return db.query(Style).filter(Style.styleId == style_id).first()

def create_or_update_style(db, data):
    """创建或更新模板"""
    style = get_style_by_id(db, data.get("id"))
    if style:
        style.name = data.get("name", style.name)
        style.descriptor = data.get("descriptor", style.descriptor)
        style.type = data.get("type", style.type)
        style.width = data.get("width", style.width)
        style.height = data.get("height", style.height)
        style.mappingtype = data.get("mappingtype", style.mappingtype)
        style.previewImgName = data.get("previewImgName", style.previewImgName)
        style.styleFields = json.dumps(data.get("styleFields", []))
        style.backgroundId = data.get("backgroundId", style.backgroundId)
        style.updatedAt = datetime.now()
    else:
        style = Style(
            styleId=data["id"],
            name=data["name"],
            descriptor=data.get("descriptor"),
            type=data.get("type"),
            width=data.get("width"),
            height=data.get("height"),
            mappingtype=data.get("mappingtype"),
            previewImgName=data.get("previewImgName"),
            styleFields=json.dumps(data.get("styleFields", [])),
            backgroundId=data.get("backgroundId")
        )
        db.add(style)
    db.commit()
    db.refresh(style)
    return style

def batch_create_or_update_styles(db, styles):
    """批量创建或更新模板"""
    for style_data in styles:
        create_or_update_style(db, style_data)
    db.commit()

def delete_style(db, style_id):
    """删除模板"""
    style = get_style_by_id(db, style_id)
    if style:
        db.delete(style)
        db.commit()
        return True
    return False


# ==================== 系统配置CRUD ====================

def get_config_by_key(db, key):
    """根据key获取配置"""
    return db.query(SystemConfig).filter(SystemConfig.key == key).first()


def create_or_update_config(db, key, value, description=""):
    """创建或更新配置"""
    config = get_config_by_key(db, key)
    if config:
        config.value = value
        config.description = description
        config.updatedAt = datetime.now()
    else:
        config = SystemConfig(
            key=key,
            value=value,
            description=description
        )
        db.add(config)
    db.commit()
    db.refresh(config)
    return config


def get_all_configs(db):
    """获取所有配置"""
    return db.query(SystemConfig).all()


def delete_config(db, key):
    """删除配置"""
    config = get_config_by_key(db, key)
    if config:
        db.delete(config)
        db.commit()
        return True
    return False


# ==================== 任务操作 ====================

def create_task(db, task_data):
    """创建任务"""
    task = Task(
        task_id=task_data["task_id"],
        type=task_data["type"],
        description=task_data.get("description", "刷屏" if task_data["type"] == "refresh" else "点灯"),
        cmdtoken=task_data.get("cmdtoken"),
        style_id=task_data.get("style_id"),
        style_name=task_data.get("style_name"),
        total_count=task_data.get("total_count", 0),
        tags_json=json.dumps(task_data.get("tags", [])),
        status="running"
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

def get_task(db, task_id):
    """获取单个任务"""
    return db.query(Task).filter(Task.task_id == task_id).first()

def get_tasks(db, task_type=None, page=1, page_size=20):
    """分页获取任务列表"""
    query = db.query(Task)
    if task_type:
        query = query.filter(Task.type == task_type)
    total = query.count()
    tasks = query.order_by(Task.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return tasks, total

def update_task_stats(db, task_id, field, increment=1):
    """增量更新任务统计"""
    task = get_task(db, task_id)
    if not task:
        return None
    if field == "sent_count":
        task.sent_count = (task.sent_count or 0) + increment
    elif field == "success_count":
        task.success_count = (task.success_count or 0) + increment
    elif field == "failed_count":
        task.failed_count = (task.failed_count or 0) + increment
    elif field == "timeout_count":
        task.timeout_count = (task.timeout_count or 0) + increment
    db.commit()
    db.refresh(task)
    return task

def complete_task(db, task_id, status="completed", tag_results_json=None):
    """完成任务，更新状态和结束时间"""
    task = get_task(db, task_id)
    if not task:
        return None
    task.status = status
    task.finished_at = datetime.now()
    if tag_results_json:
        task.tag_results_json = tag_results_json
    db.commit()
    db.refresh(task)
    return task

def delete_task(db, task_id):
    """删除任务"""
    task = get_task(db, task_id)
    if task:
        db.delete(task)
        db.commit()
        return True
    return False


# ========== 翻页测试数据操作 ==========

def create_flip_record(db, data):
    """创建翻页测试数据记录"""
    record = PageFlipRecord(
        mac=data.get("mac"),
        style_id=data.get("style_id"),
        style_name=data.get("style_name", ""),
        mappingtype=data.get("mappingtype", 791),
        ledrgb=data.get("ledrgb", "ff0000"),
        ledmode=data.get("ledmode", 0),
        outtime=data.get("outtime", 30),
        fields_json=data.get("fields_json", "{}"),
        update_status=data.get("update_status", 0)
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

def batch_create_flip_records(db, records_data):
    """批量创建翻页测试数据记录"""
    created = []
    for data in records_data:
        record = PageFlipRecord(
            mac=data.get("mac"),
            style_id=data.get("style_id"),
            style_name=data.get("style_name", ""),
            mappingtype=data.get("mappingtype", 791),
            ledrgb=data.get("ledrgb", "ff0000"),
            ledmode=data.get("ledmode", 0),
            outtime=data.get("outtime", 30),
            fields_json=data.get("fields_json", "{}"),
            update_status=0
        )
        db.add(record)
        created.append(record)
    db.commit()
    return created

def update_flip_record(db, record_id, data):
    """更新翻页测试数据"""
    record = db.query(PageFlipRecord).filter(PageFlipRecord.id == record_id).first()
    if not record:
        return None
    record.mac = data.get("mac", record.mac)
    record.ledrgb = data.get("ledrgb", record.ledrgb)
    record.ledmode = data.get("ledmode", record.ledmode)
    record.outtime = data.get("outtime", record.outtime)
    record.fields_json = data.get("fields_json", record.fields_json)
    if "update_status" in data:
        record.update_status = data["update_status"]
    db.commit()
    db.refresh(record)
    return record

def get_flip_records(db, style_id=None):
    """获取翻页测试数据，可选按模板ID过滤"""
    query = db.query(PageFlipRecord)
    if style_id is not None:
        query = query.filter(PageFlipRecord.style_id == style_id)
    return query.order_by(PageFlipRecord.mac, PageFlipRecord.id).all()

def delete_flip_record(db, record_id):
    """删除单条翻页测试数据"""
    record = db.query(PageFlipRecord).filter(PageFlipRecord.id == record_id).first()
    if record:
        db.delete(record)
        db.commit()
        return True
    return False

def delete_flip_by_mac(db, mac):
    """按MAC删除翻页测试数据"""
    count = db.query(PageFlipRecord).filter(PageFlipRecord.mac == mac).delete()
    db.commit()
    return count

def clear_flip_records(db):
    """清空所有翻页测试数据"""
    count = db.query(PageFlipRecord).delete()
    db.commit()
    return count
