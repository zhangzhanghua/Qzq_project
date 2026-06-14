from datetime import datetime, timedelta
from ..core import scheduler, SessionLocal
from ..models.maintenance_task import MaintenanceTask
from ..models.maintenance_item import MaintenanceItem
from ..models.device import Device
from ..models.user import User


def generate_maintenance_tasks():
    """自动生成维护任务"""
    db = SessionLocal()
    try:
        # 获取所有启用的设备
        devices = db.query(Device).filter(Device.status == 1, Device.template_id.isnot(None)).all()
        
        for device in devices:
            # 获取设备的检修模板
            template = device.template
            if not template:
                continue
            
            # 获取模板下的检修项
            items = template.items
            for item in items:
                if item.status != 1:
                    continue
                
                # 检查是否已有待处理或处理中的任务
                existing_task = db.query(MaintenanceTask).filter(
                    MaintenanceTask.device_id == device.id,
                    MaintenanceTask.maintenance_item_id == item.id,
                    MaintenanceTask.status.in_([0, 1]),
                ).first()
                
                if existing_task:
                    continue
                
                # 计算下次维护时间
                due_date = calculate_next_due_date(item)
                
                # 获取设备的包机人
                assignees = device.assignees
                if not assignees:
                    continue
                
                # 为每个包机人创建任务
                for assignee in assignees:
                    # 生成任务编号
                    task_no = f"MT{datetime.now().strftime('%Y%m%d%H%M%S')}{device.id:04d}{item.id:04d}"
                    
                    task = MaintenanceTask(
                        task_no=task_no,
                        device_id=device.id,
                        maintenance_item_id=item.id,
                        assignee_id=assignee.id,
                        due_date=due_date,
                        status=0,
                    )
                    db.add(task)
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def calculate_next_due_date(item: MaintenanceItem) -> datetime:
    """计算下次维护时间"""
    now = datetime.now()
    
    if item.cycle_type == "daily":
        return now + timedelta(days=1)
    elif item.cycle_type == "weekly":
        return now + timedelta(weeks=1)
    elif item.cycle_type == "monthly":
        return now + timedelta(days=30)
    elif item.cycle_type == "quarterly":
        return now + timedelta(days=90)
    elif item.cycle_type == "yearly":
        return now + timedelta(days=365)
    elif item.cycle_type == "custom":
        return now + timedelta(days=item.cycle_days or 1)
    else:
        return now + timedelta(days=1)


def check_overdue_tasks():
    """检查超期任务"""
    db = SessionLocal()
    try:
        # 获取所有超期任务
        overdue_tasks = db.query(MaintenanceTask).filter(
            MaintenanceTask.status.in_([0, 1]),
            MaintenanceTask.due_date < datetime.now(),
        ).all()
        
        for task in overdue_tasks:
            task.status = 3  # 标记为超期
        
        db.commit()
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def register_tasks():
    """注册定时任务"""
    # 每天凌晨1点生成维护任务
    scheduler.add_job(
        generate_maintenance_tasks,
        "cron",
        hour=1,
        minute=0,
        id="generate_maintenance_tasks",
        replace_existing=True,
    )
    
    # 每天凌晨2点检查超期任务
    scheduler.add_job(
        check_overdue_tasks,
        "cron",
        hour=2,
        minute=0,
        id="check_overdue_tasks",
        replace_existing=True,
    )
