"""
回调接收服务
接收PTL设备的回调并推送到前端

标准化回调接口列表:
- POST /callback/enterKey          - 按键回调
- POST /callback/tagPower          - 电量上报/心跳
- POST /callback/updateResult      - 刷屏结果
- POST /callback/ctrlShelfIndicatorResult - 点灯结果
- POST /callback/routerLoginAck    - 基站在线离线
- POST /callback/tagRegisterAck    - 标签注册
"""
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from datetime import datetime
import logging
from app.services.log_service import log_service
from app.core.websocket import manager
from app.models.crud import SessionLocal, get_task, update_task_stats

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/callback", tags=["回调接收"])


# ==================== 标准化回调接口 ====================

@router.post("/enterKey")
async def receive_enter_key(request: Request):
    """
    按键回调 - 用户按键事件
    
    请求体示例:
    {
        "mac": "标签MAC地址",
        "result": 1  // 0=右下, 1=左上, 2=左中, 3=左下
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收按键回调(enterKey): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [按键] enterKey")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< MAC={data.get('mac')} result={data.get('result')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        callback_data = {
            "type": "按键事件",
            "sub_type": "enterKey",
            "description": "按键",
            "mac": data.get("mac"),
            "data": data,
            "result": data.get("result"),
            "result_text": _get_button_text(data.get("result")),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理按键回调失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/tagPower")
async def receive_tag_power(request: Request):
    """
    电量上报/心跳回调 - 标签电量和信号上报
    
    请求体示例:
    {
        "mac": "标签MAC地址",
        "routerID": 1,
        "rssi": -51,
        "power": 100
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收电量上报(tagPower): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [电量] tagPower")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< MAC={data.get('mac')} power={data.get('power')} rssi={data.get('rssi')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        callback_data = {
            "type": "电量上报",
            "sub_type": "tagPower",
            "description": "电量上报",
            "mac": data.get("mac"),
            "data": data,
            "routerID": data.get("routerID"),
            "rssi": data.get("rssi"),
            "power": data.get("power"),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理电量上报失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/updateTagResult")
async def receive_update_result(request: Request):
    """
    刷屏结果回调 - 屏幕刷新操作结果
    
    请求体示例:
    {
        "mac": "标签MAC地址",
        "success": true,
        "message": "刷新成功",
        "cmdtoken": "命令标识"
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收刷屏结果(updateTagResult): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [刷屏] updateTagResult")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< MAC={data.get('mac')} result={data.get('result')} message={data.get('message')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< cmdtoken={data.get('cmdtoken')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        callback_data = {
            "type": "刷屏结果",
            "sub_type": "updateTagResult",
            "description": "刷屏结果",
            "mac": data.get("mac"),
            "data": data,
            "success": data.get("success", data.get("result", False)),
            "message": data.get("message", ""),
            "cmdtoken": data.get("cmdtoken"),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        # 更新任务统计（通过cmdtoken匹配任务）
        cmdtoken = data.get("cmdtoken")
        if cmdtoken:
            db = SessionLocal()
            try:
                success = data.get("success", data.get("result", False))
                field = "success_count" if success else "failed_count"
                update_task_stats(db, cmdtoken, field)
            except Exception as e:
                logger.warning(f"更新任务统计失败 (cmdtoken={cmdtoken}, field={field}): {e}")
            finally:
                db.close()

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理刷屏结果失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/ctrlShelfIndicatorResult")
async def receive_ctrl_shelf_indicator_result(request: Request):
    """
    点灯结果回调 - 点灯操作结果
    
    请求体示例:
    {
        "mac": "标签MAC地址",
        "success": true,
        "message": "点灯成功",
        "ledrgb": "ff0000"
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收点灯结果(ctrlShelfIndicatorResult): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [点灯] ctrlShelfIndicatorResult")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< MAC={data.get('mac')} result={data.get('result')} ledrgb={data.get('ledrgb')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< power={data.get('power')} message={data.get('message')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< cmdtoken={data.get('cmdtoken')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        callback_data = {
            "type": "点灯结果",
            "sub_type": "ctrlShelfIndicatorResult",
            "description": "点灯结果",
            "mac": data.get("mac"),
            "data": data,
            "success": data.get("success", data.get("result", False)),
            "message": data.get("message", ""),
            "ledrgb": data.get("ledrgb"),
            "cmdtoken": data.get("cmdtoken"),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        # 更新任务统计（通过cmdtoken匹配任务）
        cmdtoken = data.get("cmdtoken")
        if cmdtoken:
            db = SessionLocal()
            try:
                success = data.get("success", data.get("result", False))
                field = "success_count" if success else "failed_count"
                update_task_stats(db, cmdtoken, field)
            except Exception as e:
                logger.warning(f"更新任务统计失败 (cmdtoken={cmdtoken}, field={field}): {e}")
            finally:
                db.close()

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理点灯结果失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/routerLoginAck")
async def receive_router_login_ack(request: Request):
    """
    基站登录确认回调 - 基站在线/离线状态
    
    请求体示例:
    {
        "routerId": 1,
        "ip": "192.168.1.100",
        "state": 1  // 1=在线, 0=离线
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收基站登录确认(routerLoginAck): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [基站] routerLoginAck")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< routerId={data.get('routerId')} state={data.get('state')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        router_id = data.get("routerId") or data.get("id") or data.get("ID")
        
        callback_data = {
            "type": "基站状态",
            "sub_type": "routerLoginAck",
            "description": "基站状态",
            "data": data,
            "routerId": router_id,
            "ip": data.get("ip"),
            "state": data.get("state"),
            "state_text": "在线" if data.get("state") == 1 else "离线",
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理基站登录确认失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/tagRegisterAck")
async def receive_tag_register_ack(request: Request):
    """
    标签注册回调 - 标签注册确认
    
    请求体示例:
    {
        "mac": "标签MAC地址",
        "routerId": 1,
        "success": true
    }
    """
    try:
        data = await request.json()
        logger.info(f"接收标签注册确认(tagRegisterAck): {data}")
        print(f"\n{'='*60}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 回调 [注册] tagRegisterAck")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< MAC={data.get('mac')} routerId={data.get('routerId')} success={data.get('success')}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] <<< 数据: {data}")
        print(f"{'='*60}\n")

        callback_data = {
            "type": "标签注册",
            "sub_type": "tagRegisterAck",
            "description": "标签注册",
            "mac": data.get("mac"),
            "data": data,
            "routerId": data.get("routerId"),
            "success": data.get("success", False),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理标签注册确认失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


# ==================== 兼容旧版接口 ====================

@router.post("/button")
async def receive_button(request: Request):
    """兼容旧版按键回调"""
    return await receive_enter_key(request)


@router.post("/report")
async def receive_report(request: Request):
    """兼容旧版电量上报回调"""
    return await receive_tag_power(request)


@router.post("/print-request")
async def receive_print_request(request: Request):
    """
    打印请求回调
    """
    try:
        data = await request.json()
        logger.info(f"接收打印请求: {data}")

        callback_data = {
            "type": "打印请求",
            "sub_type": "print-request",
            "description": "打印请求",
            "mac": data.get("mac"),
            "data": data,
            "result": data.get("result"),
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理打印请求失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


@router.post("/generic")
async def receive_generic_callback(request: Request):
    """
    通用回调接收端点
    用于接收其他类型的回调
    """
    try:
        data = await request.json()
        callback_type = data.get("type", "未知回调")
        logger.info(f"接收{callback_type}: {data}")

        callback_data = {
            "type": callback_type,
            "sub_type": "generic",
            "description": callback_type,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }

        log_service.add(callback_data)
        await manager.broadcast(callback_data)

        return JSONResponse({"resultCode": 10, "resultMsg": "success"})

    except Exception as e:
        logger.error(f"处理通用回调失败: {e}", exc_info=True)
        return JSONResponse({"resultCode": 0, "resultMsg": str(e)}, status_code=500)


def _get_button_text(result: int) -> str:
    """
    获取按键文本描述
    
    Args:
        result: 按键结果码
    
    Returns:
        按键描述
    """
    button_map = {
        0: "右下",
        1: "左上",
        2: "左中",
        3: "左下"
    }
    return button_map.get(result, f"未知({result})")
