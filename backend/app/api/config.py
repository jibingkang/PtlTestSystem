"""
配置管理API
支持查询和修改系统配置
优先从数据库读取，数据库不存在则使用默认配置
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from app.core.config import settings
from app.models.crud import get_db, get_config_by_key, create_or_update_config, get_all_configs
import os

router = APIRouter(prefix="/config", tags=["配置管理"])

# 配置项映射
CONFIG_KEYS = {
    "ptl_base_url": {
        "env_key": "PTL_BASE_URL",
        "default": settings.PTL_BASE_URL,
        "description": "PTL系统地址"
    },
    "server_port": {
        "env_key": "SERVER_PORT",
        "default": str(settings.SERVER_PORT),
        "description": "服务端口"
    },
    "callback_url": {
        "env_key": "CALLBACK_URL",
        "default": settings.CALLBACK_URL,
        "description": "回调URL"
    },
    "ctrl_shelf_indicator_path": {
        "env_key": "CTRL_SHELF_INDICATOR_PATH",
        "default": settings.CTRL_SHELF_INDICATOR_PATH,
        "description": "控制货架指示器接口路径"
    },
    "update_screen_path": {
        "env_key": "UPDATE_SCREEN_PATH",
        "default": settings.UPDATE_SCREEN_PATH,
        "description": "模板刷新屏幕接口路径"
    },
    "light_tags_led_path": {
        "env_key": "LIGHT_TAGS_LED_PATH",
        "default": settings.LIGHT_TAGS_LED_PATH,
        "description": "单独点灯接口路径"
    },
    "refresh_screen_by_img_path": {
        "env_key": "REFRESH_SCREEN_BY_IMG_PATH",
        "default": settings.REFRESH_SCREEN_BY_IMG_PATH,
        "description": "Base64图片刷新接口路径"
    }
}


@router.get("/")
@router.get("")
async def get_config():
    """
    获取当前配置
    优先从数据库读取，数据库不存在则使用默认配置
    """
    db = next(get_db())
    result = {}
    
    try:
        for key, config_info in CONFIG_KEYS.items():
            # 从数据库获取配置
            db_config = get_config_by_key(db, key)
            if db_config and db_config.value:
                # 如果是数字类型，需要转换
                if key in ["server_port", "callback_port"]:
                    result[key] = int(db_config.value)
                else:
                    result[key] = db_config.value
            else:
                # 使用默认配置
                if key in ["server_port", "callback_port"]:
                    result[key] = int(config_info["default"])
                else:
                    result[key] = config_info["default"]
        
        return JSONResponse({
            "resultCode": 10,
            "resultMsg": "success",
            "data": result
        })
    finally:
        db.close()


@router.put("/")
@router.put("")
async def update_config(request: Request):
    """
    更新配置（保存到数据库）
    
    请求体:
    {
        "ptl_base_url": "http://192.168.1.200:8080",
        "server_port": 3000,
        "callback_port": 9000,
        "callback_url": "http://192.168.1.167:9000/callback",
        "ctrl_shelf_indicator_path": "/wms/associate/ctrlShelfIndicator",
        "update_screen_path": "/wms/associate/updateScreen",
        "light_tags_led_path": "/wms/associate/lightTagsLed",
        "refresh_screen_by_img_path": "/wms/associate/refreshScreenByImgdata"
    }
    """
    db = next(get_db())
    
    try:
        data = await request.json()
        
        updated_keys = []
        
        for key, config_info in CONFIG_KEYS.items():
            # 支持两种字段名格式：小写（ptl_base_url）和大写（PTL_BASE_URL）
            if key in data:
                value = str(data[key])
                description = config_info["description"]
                create_or_update_config(db, key, value, description)
                updated_keys.append(key)
            elif config_info["env_key"] in data:
                value = str(data[config_info["env_key"]])
                description = config_info["description"]
                create_or_update_config(db, key, value, description)
                updated_keys.append(key)
        
        # 同时写入.env文件作为备份
        env_path = os.path.join(os.path.dirname(__file__), '..', '..', '.env')
        env_lines = []
        for key, config_info in CONFIG_KEYS.items():
            db_config = get_config_by_key(db, key)
            value = db_config.value if db_config else config_info["default"]
            env_lines.append(f"{config_info['env_key']}={value}")
        
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(env_lines))
        
        # 构建返回数据，支持两种字段名格式
        return_data = {}
        for key in updated_keys:
            if key in data:
                return_data[key] = data[key]
            elif CONFIG_KEYS[key]["env_key"] in data:
                return_data[CONFIG_KEYS[key]["env_key"]] = data[CONFIG_KEYS[key]["env_key"]]
        
        return JSONResponse({
            "resultCode": 10,
            "resultMsg": f"配置更新成功，已更新{len(updated_keys)}项配置",
            "data": return_data
        })
    except Exception as e:
        return JSONResponse({
            "resultCode": 0,
            "resultMsg": f"配置更新失败: {str(e)}"
        }, status_code=500)
    finally:
        db.close()


@router.get("/callback-endpoints")
async def get_callback_endpoints():
    """
    获取所有可用的回调端点
    
    返回PTL系统需要配置的回调URL列表
    """
    db = next(get_db())
    
    try:
        # 从数据库获取callback_url配置
        db_config = get_config_by_key(db, "callback_url")
        callback_url = db_config.value if db_config else settings.CALLBACK_URL
        base_url = callback_url.replace('/callback', '')
        
        endpoints = [
            {
                "type": "enterKey",
                "description": "按键回调",
                "url": f"{base_url}/callback/enterKey",
                "method": "POST"
            },
            {
                "type": "tagPower",
                "description": "电量上报/心跳",
                "url": f"{base_url}/callback/tagPower",
                "method": "POST"
            },
            {
                "type": "updateTagResult",
                "description": "刷屏结果",
                "url": f"{base_url}/callback/updateTagResult",
                "method": "POST"
            },
            {
                "type": "ctrlShelfIndicatorResult",
                "description": "点灯结果",
                "url": f"{base_url}/callback/ctrlShelfIndicatorResult",
                "method": "POST"
            },
            {
                "type": "routerLoginAck",
                "description": "基站在线离线",
                "url": f"{base_url}/callback/routerLoginAck",
                "method": "POST"
            },
            {
                "type": "tagRegisterAck",
                "description": "标签注册",
                "url": f"{base_url}/callback/tagRegisterAck",
                "method": "POST"
            }
        ]
        
        return JSONResponse({
            "resultCode": 10,
            "resultMsg": "success",
            "datalist": endpoints
        })
    finally:
        db.close()


@router.post("/apply-to-ptl")
async def apply_config_to_ptl():
    """
    自动将回调URL配置到PTL系统
    
    调用PTL系统的setCallBackSettings接口配置所有回调
    """
    import httpx
    
    db = next(get_db())
    
    try:
        # 从数据库获取配置
        db_ptl_url = get_config_by_key(db, "ptl_base_url")
        db_callback_url = get_config_by_key(db, "callback_url")
        
        ptl_base_url = db_ptl_url.value if db_ptl_url else settings.PTL_BASE_URL
        callback_url = db_callback_url.value if db_callback_url else settings.CALLBACK_URL
        
        # 构建回调配置数组
        base_url = callback_url.replace('/callback', '')
        configs = [
            {"description": "enterKey", "callBackUrl": f"{base_url}/callback/enterKey", "Authorization": "", "userid": "18"},
            {"description": "tagPower", "callBackUrl": f"{base_url}/callback/tagPower", "Authorization": "", "userid": "18"},
            {"description": "updateTagResult", "callBackUrl": f"{base_url}/callback/updateTagResult", "Authorization": "", "userid": "18"},
            {"description": "ctrlShelfIndicatorResult", "callBackUrl": f"{base_url}/callback/ctrlShelfIndicatorResult", "Authorization": "", "userid": "18"},
            {"description": "routerLoginAck", "callBackUrl": f"{base_url}/callback/routerLoginAck", "Authorization": "", "userid": "18"},
            {"description": "tagRegisterAck", "callBackUrl": f"{base_url}/callback/tagRegisterAck", "Authorization": "", "userid": "18"}
        ]
        
        results = []
        
        async with httpx.AsyncClient() as client:
            # 一次性发送所有配置（数组格式）
            try:
                response = await client.post(
                    f"{ptl_base_url}/wms/associate/setCallBackSettings",
                    json=configs
                )
                response_data = response.json()
                success = response_data.get("resultCode") == 10
                
                # 为每个配置项返回结果
                for config in configs:
                    results.append({
                        "type": config["description"],
                        "url": config["callBackUrl"],
                        "success": success,
                        "message": response_data.get("resultMsg")
                    })
            except Exception as e:
                # 如果整体失败，为每个配置项返回失败结果
                for config in configs:
                    results.append({
                        "type": config["description"],
                        "url": config["callBackUrl"],
                        "success": False,
                        "message": str(e)
                    })
        
        success_count = sum(1 for r in results if r["success"])
        return JSONResponse({
            "resultCode": 10 if success_count == len(results) else 0,
            "resultMsg": f"配置完成，成功{success_count}/{len(results)}",
            "datalist": results
        })
    finally:
        db.close()
