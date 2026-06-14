from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.maintenance_task import MaintenanceTask
from ..models.device import Device
from ..models.maintenance_item import MaintenanceItem

router = APIRouter(prefix="/maintenance-tasks", tags=["维护任务管理"])


class TaskResponse(BaseModel):
    id: int
    task_no: str
    device: dict
    maintenance_item: dict
    assignee: dict
    due_date: str
    status: int
    started_at: Optional[str]
    completed_at: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True


class TaskUpdate(BaseModel):
    status: Optional[int] = None


@router.get("/", response_model=List[TaskResponse])
async def get_tasks(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    device_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    status: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("task:list")),
):
    """获取维护任务列表"""
    query = db.query(MaintenanceTask)
    
    # 根据用户角色过滤
    if current_user.role.level == 4:
        # 维护人员只能查看自己的任务
        query = query.filter(MaintenanceTask.assignee_id == current_user.id)
    elif current_user.role.level == 3:
        # 队长只能查看本队组任务
        query = query.filter(MaintenanceTask.device.has(
            Device.organization_id == current_user.organization_id
        ))
    
    if keyword:
        query = query.filter(MaintenanceTask.task_no.contains(keyword))
    
    if device_id:
        query = query.filter(MaintenanceTask.device_id == device_id)
    
    if assignee_id:
        query = query.filter(MaintenanceTask.assignee_id == assignee_id)
    
    if status is not None:
        query = query.filter(MaintenanceTask.status == status)
    
    if start_date:
        query = query.filter(MaintenanceTask.due_date >= start_date)
    
    if end_date:
        query = query.filter(MaintenanceTask.due_date <= end_date)
    
    tasks = query.order_by(MaintenanceTask.due_date.desc()).offset(skip).limit(limit).all()
    
    result = []
    for task in tasks:
        result.append(TaskResponse(
            id=task.id,
            task_no=task.task_no,
            device={
                "id": task.device.id,
                "device_no": task.device.device_no,
                "device_name": task.device.device_name,
            },
            maintenance_item={
                "id": task.maintenance_item.id,
                "name": task.maintenance_item.name,
                "code": task.maintenance_item.code,
            },
            assignee={
                "id": task.assignee.id,
                "username": task.assignee.username,
                "real_name": task.assignee.real_name,
            },
            due_date=str(task.due_date),
            status=task.status,
            started_at=str(task.started_at) if task.started_at else None,
            completed_at=str(task.completed_at) if task.completed_at else None,
            created_at=str(task.created_at),
        ))
    
    return result


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("task:read")),
):
    """获取维护任务详情"""
    task = db.query(MaintenanceTask).filter(MaintenanceTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    return TaskResponse(
        id=task.id,
        task_no=task.task_no,
        device={
            "id": task.device.id,
            "device_no": task.device.device_no,
            "device_name": task.device.device_name,
        },
        maintenance_item={
            "id": task.maintenance_item.id,
            "name": task.maintenance_item.name,
            "code": task.maintenance_item.code,
        },
        assignee={
            "id": task.assignee.id,
            "username": task.assignee.username,
            "real_name": task.assignee.real_name,
        },
        due_date=str(task.due_date),
        status=task.status,
        started_at=str(task.started_at) if task.started_at else None,
        completed_at=str(task.completed_at) if task.completed_at else None,
        created_at=str(task.created_at),
    )


@router.put("/{task_id}/start")
async def start_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("task:update")),
):
    """开始处理任务"""
    task = db.query(MaintenanceTask).filter(MaintenanceTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    if task.status != 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="任务状态不正确",
        )
    
    task.status = 1
    task.started_at = datetime.now()
    db.commit()
    
    return {"message": "任务已开始"}


@router.put("/{task_id}/complete")
async def complete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("task:update")),
):
    """完成任务"""
    task = db.query(MaintenanceTask).filter(MaintenanceTask.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    if task.status not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="任务状态不正确",
        )
    
    task.status = 2
    task.completed_at = datetime.now()
    db.commit()
    
    return {"message": "任务已完成"}
