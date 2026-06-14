from sqlalchemy import Column, Integer, ForeignKey, DateTime, String
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class MaintenanceTask(BaseModel):
    __tablename__ = "maintenance_tasks"
    
    task_no = Column(String(50), unique=True, nullable=False, comment="任务编号")
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False, comment="设备ID")
    maintenance_item_id = Column(Integer, ForeignKey("maintenance_items.id"), nullable=False, comment="检修项ID")
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="分配人员ID")
    due_date = Column(DateTime, nullable=False, comment="截止时间")
    status = Column(Integer, default=0, comment="状态：0-待处理，1-处理中，2-已完成，3-已超期")
    started_at = Column(DateTime, comment="开始时间")
    completed_at = Column(DateTime, comment="完成时间")
    
    # 关系
    device = relationship("Device")
    maintenance_item = relationship("MaintenanceItem")
    assignee = relationship("User")
    maintenance_record = relationship("MaintenanceRecord", back_populates="task", uselist=False)
