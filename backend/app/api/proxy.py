"""
PTL系统API代理服务
转发所有请求到PTL系统
优先从数据库读取配置，数据库不存在则使用默认配置
"""
from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import JSONResponse
import httpx
from datetime import datetime
import logging
import time
from app.core.config import settings
from app.services.log_service import log_service
from app.models.crud import get_db, get_config_by_key

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/wms/associate", tags=["PTL API代理"])

# 获取PTL系统地址（从数据库或默认配置）
def get_ptl_base_url():
    db = next(get_db())
    try:
        config = get_config_by_key(db, "ptl_base_url")
        if config and config.value:
            return config.value
        return settings.PTL_BASE_URL
    finally:
        db.close()

# 获取接口路径配置
def get_api_path(key, default):
    db = next(get_db())
    try:
        config = get_config_by_key(db, key)
        if config and config.value:
            return config.value
        return default
    finally:
        db.close()


@router.api_route("/{path:path}", methods=["GET", "POST"])
async def proxy_ptl_request(path: str, request: Request):
    """
    代理转发PTL接口请求

    Args:
        path: 请求路径
        request: FastAPI请求对象

    Returns:
        PTL系统响应
    """
    start_time = time.time()
    try:
        # 从数据库获取PTL系统地址
        ptl_base_url = get_ptl_base_url()
        
        # 构建目标URL
        target_url = f"{ptl_base_url}/wms/associate/{path}"

        # 获取请求体
        body = None
        if request.method == "POST":
            try:
                body = await request.json()
            except:
                pass

        # 刷屏/点灯接口：将单个对象包装成数组
        array_apis = ["refreshMovingTags", "lightMovingTagsLed/v2", "lightTagsLed", "ctrlShelfIndicator"]
        if body and isinstance(body, dict) and not isinstance(body, list):
            for api_path in array_apis:
                if path == api_path or path.startswith(api_path):
                    body = [body]
                    break

        # 操作描述
        api_descs = {
            "refreshMovingTags": "刷屏",
            "lightMovingTagsLed": "点灯",
            "lightTagsLed": "点灯",
            "ctrlShelfIndicator": "点灯",
            "queryTagsInRouterId": "查询标签",
            "queryRouters": "查询基站",
            "queryStyles": "查询模板"
        }
        api_desc = api_descs.get(path, "")

        # 打印请求信息
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] >>> PTL请求 [{api_desc}] {request.method} {target_url}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] >>> 请求体: {body}")

        # 记录请求日志
        log_data = {
            "type": "API请求",
            "description": api_desc,
            "method": request.method,
            "path": f"/wms/associate/{path}",
            "body": body,
            "timestamp": datetime.now().isoformat()
        }
        log_service.add(log_data)

        # 发送异步请求到PTL系统（超时时间改为300秒）
        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                json=body,
                headers={
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                }
            )

        # 计算响应时间
        response_time = (time.time() - start_time) * 1000

        # 获取响应数据
        response_content = None
        try:
            response_content = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
        except:
            response_content = response.text

        # 打印响应信息
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< PTL响应 [{api_desc}] {target_url}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 状态码: {response.status_code}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 耗时: {response_time:.2f}ms")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 响应体: {response_content}")
        print(f"{'='*60}\n")

        # 记录响应日志
        response_data = {
            "type": "API响应",
            "description": api_desc,
            "path": f"/wms/associate/{path}",
            "status_code": response.status_code,
            "response": response_content,
            "response_time": response_time,
            "timestamp": datetime.now().isoformat()
        }
        log_service.add(response_data)

        # 返回响应，对写操作接口归一化响应格式
        normalized_response = response_content
        if path in array_apis or any(path.startswith(api) for api in array_apis):
            if isinstance(normalized_response, list) and len(normalized_response) > 0:
                first = normalized_response[0]
                normalized_response = {
                    "resultCode": first.get("resultCode", 0),
                    "resultMsg": first.get("resultMsg", "")
                }
            elif isinstance(normalized_response, dict):
                if "resultCode" not in normalized_response and "datalist" in normalized_response:
                    normalized_response["resultCode"] = 10
                    normalized_response["resultMsg"] = "success"

        return JSONResponse(
            content=normalized_response if normalized_response is not None else {},
            status_code=response.status_code
        )

    except httpx.TimeoutException:
        response_time = (time.time() - start_time) * 1000
        logger.error(f"请求超时: {target_url} (耗时: {response_time:.2f}ms)")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] XXX PTL超时 {request.method} {target_url} (耗时: {response_time:.2f}ms)")
        print(f"{'='*60}\n")
        return JSONResponse(
            content={"error": "请求超时", "detail": "PTL系统响应超时"},
            status_code=504
        )
    except httpx.RequestError as e:
        response_time = (time.time() - start_time) * 1000
        logger.error(f"请求错误: {e} (耗时: {response_time:.2f}ms)")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] XXX PTL连接错误 {request.method} {target_url} - {str(e)} (耗时: {response_time:.2f}ms)")
        print(f"{'='*60}\n")
        return JSONResponse(
            content={"error": "连接失败", "detail": str(e)},
            status_code=503
        )
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        logger.error(f"代理请求异常: {e}", exc_info=True)
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] XXX PTL异常 {request.method} {target_url} - {str(e)} (耗时: {response_time:.2f}ms)")
        print(f"{'='*60}\n")
        return JSONResponse(
            content={"error": "服务器错误", "detail": str(e)},
            status_code=500
        )


# ==================== 便捷的API端点（使用配置路径）====================

@router.get("/queryTags")
async def query_tags():
    """查询所有标签"""
    return await proxy_ptl_request("queryTags", Request(scope={"type": "http", "method": "GET"}))


@router.post("/queryTagsInTagIds")
async def query_tags_by_ids(request: Request):
    """查询指定标签"""
    return await proxy_ptl_request("queryTagsInTagIds", request)


@router.post("/queryTagsInRouterId")
async def query_tags_by_router(request: Request):
    """根据基站查询标签"""
    return await proxy_ptl_request("queryTagsInRouterId", request)


@router.post("/refreshScreenByImgdata")
async def refresh_screen_by_img(request: Request):
    """Base64图片刷新屏幕（使用数据库配置路径）"""
    path = get_api_path("refresh_screen_by_img_path", settings.REFRESH_SCREEN_BY_IMG_PATH).replace("/wms/associate/", "")
    return await proxy_ptl_request(path, request)


@router.post("/updateScreen")
async def update_screen(request: Request):
    """模板刷新屏幕（使用数据库配置路径）"""
    path = get_api_path("update_screen_path", settings.UPDATE_SCREEN_PATH).replace("/wms/associate/", "")
    return await proxy_ptl_request(path, request)


@router.post("/refreshMovingTags")
async def refresh_moving_tags(request: Request):
    """移动方案刷新"""
    return await proxy_ptl_request("refreshMovingTags", request)


@router.post("/lightTagsLed")
async def light_tags_led(request: Request):
    """单独点灯（使用数据库配置路径）"""
    path = get_api_path("light_tags_led_path", settings.LIGHT_TAGS_LED_PATH).replace("/wms/associate/", "")
    return await proxy_ptl_request(path, request)


@router.post("/ctrlShelfIndicator")
async def ctrl_shelf_indicator(request: Request):
    """控制货架指示器（使用数据库配置路径）"""
    path = get_api_path("ctrl_shelf_indicator_path", settings.CTRL_SHELF_INDICATOR_PATH).replace("/wms/associate/", "")
    return await proxy_ptl_request(path, request)


@router.post("/getStyles")
async def get_styles():
    """获取所有样式"""
    return await proxy_ptl_request("getStyles", Request(scope={"type": "http", "method": "POST"}))


@router.post("/getStylesWithFields")
async def get_styles_with_fields():
    """获取样式带字段"""
    return await proxy_ptl_request("getStylesWithFields", Request(scope={"type": "http", "method": "POST"}))


@router.post("/getStylesMsg")
async def get_styles_msg(request: Request):
    """获取样式详情"""
    return await proxy_ptl_request("getStylesMsg", request)


@router.post("/queryCallBackSettings")
async def query_callback_settings():
    """查询回调设置"""
    return await proxy_ptl_request("queryCallBackSettings", Request(scope={"type": "http", "method": "POST"}))


@router.post("/setCallBackSettings")
async def set_callback_settings(request: Request):
    """设置回调"""
    return await proxy_ptl_request("setCallBackSettings", request)
