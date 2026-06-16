"""
任务管理API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from sqlalchemy.orm import Session
import json

from ..models.crud import get_db, create_task, get_task, get_tasks, update_task_stats, complete_task, delete_task

router = APIRouter(prefix="/tasks", tags=["tasks"])


class CreateTaskRequest(BaseModel):
    task_id: str
    type: str
    description: Optional[str] = None
    cmdtoken: Optional[str] = None
    style_id: Optional[int] = None
    style_name: Optional[str] = None
    total_count: int = 0
    tags: List[str] = []


class UpdateTaskStatsRequest(BaseModel):
    field: str
    increment: int = 1


class CompleteTaskRequest(BaseModel):
    status: str = "completed"
    tag_results: Optional[List[dict]] = None


@router.post("")
async def create_task_api(req: CreateTaskRequest, db: Session = Depends(get_db)):
    """创建任务"""
    task = create_task(db, req.model_dump())
    task_dict = {
        "id": task.id,
        "task_id": task.task_id,
        "type": task.type,
        "description": task.description,
        "cmdtoken": task.cmdtoken,
        "style_id": task.style_id,
        "style_name": task.style_name,
        "total_count": task.total_count,
        "sent_count": task.sent_count or 0,
        "success_count": task.success_count or 0,
        "failed_count": task.failed_count or 0,
        "timeout_count": task.timeout_count or 0,
        "tags": json.loads(task.tags_json) if task.tags_json else [],
        "tag_results": json.loads(task.tag_results_json) if task.tag_results_json else [],
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "finished_at": task.finished_at.isoformat() if task.finished_at else None
    }
    return task_dict


@router.get("")
async def get_tasks_api(
    type: Optional[str] = Query(None, description="任务类型"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取任务列表"""
    tasks, total = get_tasks(db, type, page, page_size)
    task_list = []
    for task in tasks:
        task_list.append({
            "id": task.id,
            "task_id": task.task_id,
            "type": task.type,
            "description": task.description,
            "cmdtoken": task.cmdtoken,
            "style_id": task.style_id,
            "style_name": task.style_name,
            "total_count": task.total_count or 0,
            "sent_count": task.sent_count or 0,
            "success_count": task.success_count or 0,
            "failed_count": task.failed_count or 0,
            "timeout_count": task.timeout_count or 0,
            "tags": json.loads(task.tags_json) if task.tags_json else [],
            "tag_results": json.loads(task.tag_results_json) if task.tag_results_json else [],
            "status": task.status,
            "created_at": task.created_at.isoformat() if task.created_at else None,
            "finished_at": task.finished_at.isoformat() if task.finished_at else None
        })
    return {"tasks": task_list, "total": total, "page": page, "page_size": page_size}


@router.get("/{task_id}")
async def get_task_api(task_id: str, db: Session = Depends(get_db)):
    """获取任务详情"""
    task = get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {
        "id": task.id,
        "task_id": task.task_id,
        "type": task.type,
        "description": task.description,
        "cmdtoken": task.cmdtoken,
        "style_id": task.style_id,
        "style_name": task.style_name,
        "total_count": task.total_count or 0,
        "sent_count": task.sent_count or 0,
        "success_count": task.success_count or 0,
        "failed_count": task.failed_count or 0,
        "timeout_count": task.timeout_count or 0,
        "tags": json.loads(task.tags_json) if task.tags_json else [],
        "tag_results": json.loads(task.tag_results_json) if task.tag_results_json else [],
        "status": task.status,
        "created_at": task.created_at.isoformat() if task.created_at else None,
        "finished_at": task.finished_at.isoformat() if task.finished_at else None
    }


@router.put("/{task_id}")
async def update_task_stats_api(task_id: str, req: UpdateTaskStatsRequest, db: Session = Depends(get_db)):
    """更新任务统计"""
    task = update_task_stats(db, task_id, req.field, req.increment)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"task_id": task_id, "field": req.field, "updated": True}


@router.put("/{task_id}/complete")
async def complete_task_api(task_id: str, req: CompleteTaskRequest, db: Session = Depends(get_db)):
    """完成任务"""
    tag_results_json = json.dumps(req.tag_results) if req.tag_results else None
    task = complete_task(db, task_id, req.status, tag_results_json)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"task_id": task_id, "status": req.status, "completed": True}


@router.delete("/{task_id}")
async def delete_task_api(task_id: str, db: Session = Depends(get_db)):
    """删除任务"""
    if delete_task(db, task_id):
        return {"message": "任务已删除"}
    raise HTTPException(status_code=404, detail="任务不存在")
