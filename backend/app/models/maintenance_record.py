from sqlalchemy import Column, Integer, ForeignKey, DateTime, Text, JSON, func
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class MaintenanceRecord(BaseModel):
    __tablename__ = "maintenance_records"
    
    task_id = Column(Integer, ForeignKey("maintenance_tasks.id"), nullable=False, comment="任务ID")
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False, comment="设备ID")
    maintenance_item_id = Column(Integer, ForeignKey("maintenance_items.id"), nullable=False, comment="检修项ID")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="操作人员ID")
    content = Column(Text, comment="检修内容")
    form_data = Column(JSON, comment="动态表单数据JSON")
    images = Column(JSON, comment="图片地址JSON数组")
    videos = Column(JSON, comment="视频地址JSON数组")
    attachments = Column(JSON, comment="附件地址JSON数组")
    remark = Column(Text, comment="备注")
    completed_at = Column(DateTime, default=func.now(), comment="完成时间")
    
    # 关系
    task = relationship("MaintenanceTask", back_populates="maintenance_record")
    device = relationship("Device", back_populates="maintenance_records")
    maintenance_item = relationship("MaintenanceItem", back_populates="maintenance_records")
    user = relationship("User", back_populates="maintenance_records")
