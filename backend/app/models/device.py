from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Device(BaseModel):
    __tablename__ = "devices"
    
    device_no = Column(String(50), unique=True, nullable=False, comment="设备编号")
    device_name = Column(String(100), nullable=False, comment="设备名称")
    device_type = Column(String(50), comment="设备类型")
    model = Column(String(100), comment="设备型号")
    serial_number = Column(String(100), comment="序列号")
    manufacturer = Column(String(100), comment="制造商")
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, comment="所属组织ID")
    template_id = Column(Integer, ForeignKey("maintenance_templates.id"), nullable=True, comment="检修模板ID")
    install_date = Column(DateTime, comment="安装日期")
    location = Column(String(200), comment="安装位置")
    description = Column(Text, comment="描述")
    status = Column(Integer, default=1, comment="状态：1-正常，0-禁用")
    
    # 关系
    organization = relationship("Organization", back_populates="devices")
    template = relationship("MaintenanceTemplate", back_populates="devices")
    assignees = relationship("User", secondary="device_assignments", back_populates="assigned_devices")
    maintenance_records = relationship("MaintenanceRecord", back_populates="device")
