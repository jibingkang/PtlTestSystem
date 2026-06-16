"""
翻页测试数据API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
import json

from ..models.crud import get_db, create_flip_record, batch_create_flip_records, get_flip_records, delete_flip_record, delete_flip_by_mac, clear_flip_records, update_flip_record

router = APIRouter(prefix="/flip", tags=["flip"])


class CreateFlipRecordRequest(BaseModel):
    mac: str
    style_id: int
    style_name: Optional[str] = ""
    mappingtype: Optional[int] = 791
    ledrgb: Optional[str] = "ff0000"
    ledmode: Optional[int] = 0
    outtime: Optional[int] = 30
    fields: Optional[dict] = {}


@router.post("/records")
def create_record(request: CreateFlipRecordRequest, db: Session = Depends(get_db)):
    """新增翻页测试数据"""
    try:
        data = {
            "mac": request.mac,
            "style_id": request.style_id,
            "style_name": request.style_name or "",
            "mappingtype": request.mappingtype,
            "ledrgb": request.ledrgb,
            "ledmode": request.ledmode,
            "outtime": request.outtime,
            "fields_json": json.dumps(request.fields or {}, ensure_ascii=False)
        }
        record = create_flip_record(db, data)
        return {
            "resultCode": 10,
            "resultMsg": "success",
            "data": {
                "id": record.id,
                "mac": record.mac,
                "style_id": record.style_id,
                "created_at": record.created_at.isoformat() if record.created_at else None
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class BatchCreateFlipRecordRequest(BaseModel):
    """批量创建翻页数据请求"""
    style_id: int
    style_name: Optional[str] = ""
    mappingtype: Optional[int] = 791
    records: List[dict]


@router.post("/records/batch")
def batch_create_records(request: BatchCreateFlipRecordRequest, db: Session = Depends(get_db)):
    """批量导入翻页测试数据"""
    try:
        records_data = []
        for item in request.records:
            records_data.append({
                "mac": item.get("mac", ""),
                "style_id": request.style_id,
                "style_name": request.style_name or "",
                "mappingtype": request.mappingtype,
                "ledrgb": item.get("ledrgb", "ff0000"),
                "ledmode": item.get("ledmode", 0),
                "outtime": item.get("outtime", 30),
                "fields_json": json.dumps(item.get("fields", {}), ensure_ascii=False)
            })
        batch_create_flip_records(db, records_data)
        return {"resultCode": 10, "resultMsg": f"成功导入 {len(records_data)} 条记录"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/records")
def list_records(style_id: Optional[int] = Query(None), db: Session = Depends(get_db)):
    """获取翻页测试数据列表，可选按模板ID过滤"""
    try:
        records = get_flip_records(db, style_id)
        result = []
        for r in records:
            result.append({
                "id": r.id,
                "mac": r.mac,
                "style_id": r.style_id,
                "style_name": r.style_name,
                "mappingtype": r.mappingtype,
                "ledrgb": r.ledrgb,
                "ledmode": r.ledmode,
                "outtime": r.outtime,
                "fields": json.loads(r.fields_json or "{}"),
                "update_status": r.update_status or 0,
                "created_at": r.created_at.isoformat() if r.created_at else None
            })
        return {"resultCode": 10, "resultMsg": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class UpdateFlipRecordRequest(BaseModel):
    mac: Optional[str] = None
    ledrgb: Optional[str] = None
    ledmode: Optional[int] = None
    outtime: Optional[int] = None
    fields: Optional[dict] = None
    update_status: Optional[int] = None


@router.put("/records/{record_id}")
def update_record(record_id: int, request: UpdateFlipRecordRequest, db: Session = Depends(get_db)):
    """更新翻页测试数据"""
    try:
        data = {}
        if request.mac is not None:
            data["mac"] = request.mac
        if request.ledrgb is not None:
            data["ledrgb"] = request.ledrgb
        if request.ledmode is not None:
            data["ledmode"] = request.ledmode
        if request.outtime is not None:
            data["outtime"] = request.outtime
        if request.fields is not None:
            data["fields_json"] = json.dumps(request.fields, ensure_ascii=False)
        if request.update_status is not None:
            data["update_status"] = request.update_status
        record = update_flip_record(db, record_id, data)
        if record:
            return {"resultCode": 10, "resultMsg": "success"}
        raise HTTPException(status_code=404, detail="记录不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/records/{record_id}")
def delete_record(record_id: int, db: Session = Depends(get_db)):
    """删除单条翻页测试数据"""
    try:
        success = delete_flip_record(db, record_id)
        if success:
            return {"resultCode": 10, "resultMsg": "success"}
        raise HTTPException(status_code=404, detail="记录不存在")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/records/mac/{mac}")
def delete_by_mac(mac: str, db: Session = Depends(get_db)):
    """按MAC批量删除翻页测试数据"""
    try:
        count = delete_flip_by_mac(db, mac)
        return {"resultCode": 10, "resultMsg": f"已删除 {count} 条记录"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/records")
def clear_records(db: Session = Depends(get_db)):
    """清空所有翻页测试数据"""
    try:
        count = clear_flip_records(db)
        return {"resultCode": 10, "resultMsg": f"已清空 {count} 条记录"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
