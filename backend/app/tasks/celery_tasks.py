from ..core import celery_app, redis_client
from ..models.notification import Notification
from ..models.user import User
from ..models.maintenance_task import MaintenanceTask


@celery_app.task(bind=True, max_retries=3)
def send_notification(self, user_id: int, title: str, content: str, notification_type: str = "system"):
    """发送通知"""
    try:
        from ..core import SessionLocal
        db = SessionLocal()
        
        # 创建通知记录
        notification = Notification(
            user_id=user_id,
            title=title,
            content=content,
            type=notification_type,
        )
        db.add(notification)
        db.commit()
        
        # 发送到Redis供实时推送
        redis_client.publish(f"notification:{user_id}", f"{title}: {content}")
        
        db.close()
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def send_task_reminder(self, task_id: int):
    """发送任务提醒"""
    try:
        from ..core import SessionLocal
        db = SessionLocal()
        
        task = db.query(MaintenanceTask).filter(MaintenanceTask.id == task_id).first()
        if not task:
            return
        
        # 发送提醒给维护人员
        send_notification.delay(
            task.assignee_id,
            "维护任务提醒",
            f"您有一个维护任务即将到期：{task.device.device_name} - {task.maintenance_item.name}",
            "system",
        )
        
        db.close()
    except Exception as exc:
        self.retry(exc=exc, countdown=60)


@celery_app.task(bind=True, max_retries=3)
def send_overdue_notification(self, task_id: int):
    """发送超期通知"""
    try:
        from ..core import SessionLocal
        db = SessionLocal()
        
        task = db.query(MaintenanceTask).filter(MaintenanceTask.id == task_id).first()
        if not task:
            return
        
        # 发送超期通知给维护人员
        send_notification.delay(
            task.assignee_id,
            "维护任务超期",
            f"您的维护任务已超期：{task.device.device_name} - {task.maintenance_item.name}",
            "system",
        )
        
        # 发送超期通知给队长
        if task.device.assignees:
            for assignee in task.device.assignees:
                if assignee.id != task.assignee_id:
                    send_notification.delay(
                        assignee.id,
                        "维护任务超期",
                        f"队组设备维护任务已超期：{task.device.device_name} - {task.maintenance_item.name}",
                        "system",
                    )
        
        db.close()
    except Exception as exc:
        self.retry(exc=exc, countdown=60)
