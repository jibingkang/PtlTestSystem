"""
数据同步API - 用于从PTL系统同步标签、基站、模板数据到本地数据库
"""
import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import requests
import time
from datetime import datetime

logger = logging.getLogger(__name__)
from app.models.crud import (
    get_db, batch_create_or_update_tags, batch_create_or_update_routers,
    batch_create_or_update_styles, get_all_tags, get_all_routers, get_all_styles,
    delete_tag, delete_router, delete_style, get_config_by_key
)
from app.core.config import settings
from app.models.schemas import TagResponse, RouterResponse, StyleResponse
from typing import List

router = APIRouter(prefix="/sync", tags=["数据同步"])

# 获取PTL系统地址（优先从数据库读取，否则使用默认配置）
def get_ptl_base_url(db: Session = None):
    if db:
        config = get_config_by_key(db, "ptl_base_url")
        if config and config.value:
            return config.value
    return settings.PTL_BASE_URL


@router.post("/tags", summary="同步标签数据")
async def sync_tags(db: Session = Depends(get_db)):
    """从PTL系统同步标签数据到本地数据库"""
    start_time = time.time()
    try:
        # 从PTL系统获取标签数据
        # 使用queryTagsInRouterId接口，传空数组查询所有基站
        ptl_base_url = get_ptl_base_url(db)
        url = f"{ptl_base_url}/wms/associate/queryTagsInRouterId"
        params = {"routers": []}
        
        # 打印请求信息
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 同步标签请求: POST {url}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 请求参数: {params}")
        
        # 超时时间改为300秒
        response = requests.post(url, json=params, timeout=300)
        response.raise_for_status()
        data = response.json()
        
        # 计算响应时间
        response_time = (time.time() - start_time) * 1000
        
        # 打印响应信息
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 同步标签响应: {url}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 状态码: {response.status_code}")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 响应时间: {response_time:.2f}ms")
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 响应数据: {data}")
        print("-" * 60)
        
        if data.get("resultCode") == 10 and data.get("datalist"):
            tags = data["datalist"]
            batch_create_or_update_tags(db, tags)
            return {
                "resultCode": 10,
                "resultMsg": f"成功同步 {len(tags)} 个标签",
                "count": len(tags)
            }
        else:
            return {"resultCode": 0, "resultMsg": "同步失败：" + data.get("resultMsg", "未知错误")}
    except requests.Timeout:
        response_time = (time.time() - start_time) * 1000
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 同步标签超时: {url} (耗时: {response_time:.2f}ms)")
        print("-" * 60)
        return {"resultCode": 0, "resultMsg": f"同步失败：请求超时 (耗时: {response_time:.2f}ms)"}
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 同步标签异常: {url} - {str(e)} (耗时: {response_time:.2f}ms)")
        print("-" * 60)
        return {"resultCode": 0, "resultMsg": f"同步失败：{str(e)}"}


@router.get("/tags", response_model=List[TagResponse], summary="获取本地标签列表")
async def get_tags(db: Session = Depends(get_db)):
    """获取本地数据库中的标签列表"""
    tags = get_all_tags(db)
    return tags


@router.delete("/tags/{mac}", summary="删除标签")
async def remove_tag(mac: str, db: Session = Depends(get_db)):
    """删除指定标签"""
    success = delete_tag(db, mac)
    if success:
        return {"resultCode": 10, "resultMsg": "删除成功"}
    return {"resultCode": 0, "resultMsg": "标签不存在"}


@router.post("/routers", summary="同步基站数据")
async def sync_routers(db: Session = Depends(get_db)):
    """从PTL系统同步基站数据到本地数据库"""
    try:
        # 从PTL系统获取基站数据
        ptl_base_url = get_ptl_base_url(db)
        url = f"{ptl_base_url}/wms/associate/queryRouters"
        logger.info(f"正在请求PTL系统基站接口: {url}")
        response = requests.post(url, json={"routers": []}, timeout=30)
        logger.info(f"请求状态码: {response.status_code}")
        logger.info(f"响应内容(前500字符): {response.text[:500]}")
        response.raise_for_status()
        data = response.json()
        
        if data.get("resultCode") == 10 and data.get("datalist"):
            routers = data["datalist"]
            batch_create_or_update_routers(db, routers)
            return {
                "resultCode": 10,
                "resultMsg": f"成功同步 {len(routers)} 个基站",
                "count": len(routers)
            }
        else:
            return {"resultCode": 0, "resultMsg": "同步失败：" + data.get("resultMsg", "未知错误")}
    except Exception as e:
        logger.error(f"同步基站异常: {type(e).__name__}: {str(e)}")
        return {"resultCode": 0, "resultMsg": f"同步失败：{type(e).__name__}: {str(e)}"}


@router.get("/routers", response_model=List[RouterResponse], summary="获取本地基站列表")
async def get_routers(db: Session = Depends(get_db)):
    """获取本地数据库中的基站列表"""
    routers = get_all_routers(db)
    return routers


@router.delete("/routers/{router_id}", summary="删除基站")
async def remove_router(router_id: int, db: Session = Depends(get_db)):
    """删除指定基站"""
    success = delete_router(db, router_id)
    if success:
        return {"resultCode": 10, "resultMsg": "删除成功"}
    return {"resultCode": 0, "resultMsg": "基站不存在"}


@router.post("/styles", summary="同步模板数据")
async def sync_styles(db: Session = Depends(get_db)):
    """从PTL系统同步模板数据到本地数据库"""
    try:
        # 从PTL系统获取模板数据
        ptl_base_url = get_ptl_base_url(db)
        url = f"{ptl_base_url}/wms/associate/getStyles"
        response = requests.post(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data.get("resultCode") == 10 and data.get("datalist"):
            styles = data["datalist"]
            # 获取每个模板的详细信息（包含预览图）
            detailed_styles = []
            for style in styles:
                style_detail = await get_style_detail(style["id"], ptl_base_url)
                if style_detail:
                    detailed_styles.append(style_detail)
                else:
                    detailed_styles.append(style)
            
            batch_create_or_update_styles(db, detailed_styles)
            return {
                "resultCode": 10,
                "resultMsg": f"成功同步 {len(detailed_styles)} 个模板",
                "count": len(detailed_styles)
            }
        else:
            return {"resultCode": 0, "resultMsg": "同步失败：" + data.get("resultMsg", "未知错误")}
    except Exception as e:
        return {"resultCode": 0, "resultMsg": f"同步失败：{str(e)}"}


async def get_style_detail(style_id: int, ptl_base_url: str):
    """获取模板详细信息（包含预览图）"""
    try:
        url = f"{ptl_base_url}/wms/associate/getStylesMsg"
        response = requests.post(url, json={"id": style_id}, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        if data.get("resultCode") == 10 and data.get("datalist"):
            return data["datalist"][0]
        return None
    except Exception as e:
        print(f"获取模板 {style_id} 详情失败: {e}")
        return None


@router.get("/styles", response_model=List[StyleResponse], summary="获取本地模板列表")
async def get_styles(db: Session = Depends(get_db)):
    """获取本地数据库中的模板列表"""
    styles = get_all_styles(db)
    return styles


@router.get("/styles/{style_id}", response_model=StyleResponse, summary="获取模板详情")
async def get_style(style_id: int, db: Session = Depends(get_db)):
    """获取指定模板的详细信息"""
    from app.models.database import Style
    style = db.query(Style).filter(Style.styleId == style_id).first()
    if style:
        return style
    return None


@router.delete("/styles/{style_id}", summary="删除模板")
async def remove_style(style_id: int, db: Session = Depends(get_db)):
    """删除指定模板"""
    success = delete_style(db, style_id)
    if success:
        return {"resultCode": 10, "resultMsg": "删除成功"}
    return {"resultCode": 0, "resultMsg": "模板不存在"}


@router.post("/all", summary="同步所有数据")
async def sync_all(db: Session = Depends(get_db)):
    """同步标签、基站、模板所有数据"""
    results = []
    
    # 同步标签
    tag_result = await sync_tags(db)
    results.append({"type": "tags", "result": tag_result})
    
    # 同步基站
    router_result = await sync_routers(db)
    results.append({"type": "routers", "result": router_result})
    
    # 同步模板
    style_result = await sync_styles(db)
    results.append({"type": "styles", "result": style_result})
    
    return {
        "resultCode": 10,
        "resultMsg": "批量同步完成",
        "results": results
    }
