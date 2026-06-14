from typing import Optional, List
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.device import Device
from ..models.maintenance_task import MaintenanceTask
from ..models.maintenance_record import MaintenanceRecord
from ..models.maintenance_item import MaintenanceItem

router = APIRouter(prefix="/statistics", tags=["数据统计"])


class DashboardResponse(BaseModel):
    device_count: int
    today_pending_count: int
    today_completed_count: int
    overdue_count: int
    completion_rate: float
    fault_ranking: List[dict]
    team_ranking: List[dict]
    completion_trend: List[dict]


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("statistics:read")),
):
    """获取首页看板数据"""
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    # 设备总数
    device_count = db.query(func.count(Device.id)).scalar()
    
    # 今日待检修项
    today_pending_count = db.query(func.count(MaintenanceTask.id)).filter(
        MaintenanceTask.status == 0,
        MaintenanceTask.due_date >= today,
        MaintenanceTask.due_date < tomorrow,
    ).scalar()
    
    # 今日已完成检修项
    today_completed_count = db.query(func.count(MaintenanceTask.id)).filter(
        MaintenanceTask.status == 2,
        MaintenanceTask.completed_at >= today,
        MaintenanceTask.completed_at < tomorrow,
    ).scalar()
    
    # 超期检修项
    overdue_count = db.query(func.count(MaintenanceTask.id)).filter(
        MaintenanceTask.status == 3,
        MaintenanceTask.due_date < datetime.now(),
    ).scalar()
    
    # 完成率
    total_tasks = db.query(func.count(MaintenanceTask.id)).filter(
        MaintenanceTask.due_date >= today,
        MaintenanceTask.due_date < tomorrow,
    ).scalar()
    completed_tasks = today_completed_count
    completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
    
    # 故障排行（按设备类型统计）
    fault_ranking = db.query(
        Device.device_type,
        func.count(MaintenanceTask.id).label("count")
    ).join(
        MaintenanceTask, Device.id == MaintenanceTask.device_id
    ).filter(
        MaintenanceTask.status == 3
    ).group_by(
        Device.device_type
    ).order_by(
        func.count(MaintenanceTask.id).desc()
    ).limit(10).all()
    
    fault_ranking_list = [
        {"type": item[0] or "未知", "count": item[1]}
        for item in fault_ranking
    ]
    
    # 队组排行（按完成率）
    team_ranking = db.query(
        Device.organization_id,
        func.count(MaintenanceTask.id).label("total"),
        func.sum(func.case((MaintenanceTask.status == 2, 1), else_=0)).label("completed")
    ).join(
        MaintenanceTask, Device.id == MaintenanceTask.device_id
    ).group_by(
        Device.organization_id
    ).all()
    
    team_ranking_list = []
    for item in team_ranking:
        total = item[1]
        completed = item[2] or 0
        rate = (completed / total * 100) if total > 0 else 0
        team_ranking_list.append({
            "organization_id": item[0],
            "total": total,
            "completed": completed,
            "rate": rate,
        })
    
    team_ranking_list.sort(key=lambda x: x["rate"], reverse=True)
    team_ranking_list = team_ranking_list[:10]
    
    # 完成率趋势（最近7天）
    completion_trend = []
    for i in range(7):
        date = today - timedelta(days=6 - i)
        next_date = date + timedelta(days=1)
        
        total = db.query(func.count(MaintenanceTask.id)).filter(
            MaintenanceTask.due_date >= date,
            MaintenanceTask.due_date < next_date,
        ).scalar()
        
        completed = db.query(func.count(MaintenanceTask.id)).filter(
            MaintenanceTask.status == 2,
            MaintenanceTask.completed_at >= date,
            MaintenanceTask.completed_at < next_date,
        ).scalar()
        
        rate = (completed / total * 100) if total > 0 else 0
        
        completion_trend.append({
            "date": date.strftime("%Y-%m-%d"),
            "total": total,
            "completed": completed,
            "rate": rate,
        })
    
    return DashboardResponse(
        device_count=device_count,
        today_pending_count=today_pending_count,
        today_completed_count=today_completed_count,
        overdue_count=overdue_count,
        completion_rate=completion_rate,
        fault_ranking=fault_ranking_list,
        team_ranking=team_ranking_list,
        completion_trend=completion_trend,
    )


@router.get("/device-status")
async def get_device_status(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("statistics:read")),
):
    """获取设备状态统计"""
    # 按状态统计
    status_stats = db.query(
        Device.status,
        func.count(Device.id).label("count")
    ).group_by(Device.status).all()
    
    status_list = [
        {"status": item[0], "count": item[1]}
        for item in status_stats
    ]
    
    return {"status_list": status_list}


@router.get("/maintenance-cycle")
async def get_maintenance_cycle(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("statistics:read")),
):
    """获取检修周期统计"""
    # 按周期类型统计
    cycle_stats = db.query(
        MaintenanceItem.cycle_type,
        func.count(MaintenanceItem.id).label("count")
    ).group_by(MaintenanceItem.cycle_type).all()
    
    cycle_list = [
        {"cycle_type": item[0], "count": item[1]}
        for item in cycle_stats
    ]
    
    return {"cycle_list": cycle_list}
