"""
PTL测试系统主应用
FastAPI应用入口
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
import uvicorn

from app.core.config import settings
from app.core.websocket import manager
from app.api import proxy, callback, config, sync, task, page_flip
from app.services.log_service import log_service
from app.models.crud import init_db

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ==================== 生命周期管理 ====================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时
    logger.info("=" * 50)
    logger.info("PTL设备测试系统启动")
    logger.info(f"PTL系统地址: {settings.PTL_BASE_URL}")
    logger.info(f"服务端口: {settings.SERVER_PORT}")
    logger.info(f"回调URL: {settings.CALLBACK_URL}")
    
    # 初始化数据库
    init_db()
    logger.info("数据库初始化完成")
    
    logger.info("=" * 50)

    yield  # 等待应用运行

    # 关闭时
    logger.info("PTL设备测试系统关闭")


# 创建FastAPI应用
app = FastAPI(
    title="PTL设备测试系统",
    description="PTL (Pick-to-Light) 设备测试系统后端API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(proxy.router, prefix="/api")
app.include_router(callback.router, prefix="/api")
app.include_router(config.router, prefix="/api")
app.include_router(sync.router, prefix="/api")
app.include_router(task.router, prefix="/api")
app.include_router(page_flip.router, prefix="/api")


# ==================== WebSocket端点 ====================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket连接端点
    用于实时推送回调消息到前端
    """
    await manager.connect(websocket)
    try:
        while True:
            # 接收客户端消息（心跳包等）
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("WebSocket客户端断开连接")
    except Exception as e:
        logger.error(f"WebSocket异常: {e}")
        manager.disconnect(websocket)


# ==================== 辅助API端点 ====================

@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "PTL设备测试系统API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/api/logs")
async def get_logs(limit: int = 100, log_type: str = None, mac: str = None):
    """
    获取日志列表

    Args:
        limit: 返回数量限制
        log_type: 日志类型筛选
        mac: MAC地址筛选
    """
    logs = log_service.get_logs(limit=limit, log_type=log_type, mac=mac)
    return JSONResponse(content={"logs": logs})


@app.delete("/api/logs")
async def clear_logs():
    """清空日志"""
    log_service.clear()
    return JSONResponse(content={"message": "日志已清空"})


@app.get("/api/logs/statistics")
async def get_log_statistics():
    """获取日志统计信息"""
    stats = log_service.get_statistics()
    return JSONResponse(content=stats)


# ==================== 主函数 ====================

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=settings.SERVER_PORT,
        reload=True,
        log_level="info"
    )
