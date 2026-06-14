from sqlalchemy import Column, Integer, String, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class MaintenanceTemplate(BaseModel):
    __tablename__ = "maintenance_templates"
    
    name = Column(String(100), nullable=False, comment="模板名称")
    code = Column(String(50), unique=True, nullable=False, comment="模板编码")
    description = Column(Text, comment="描述")
    device_type = Column(String(50), comment="适用设备类型")
    status = Column(Integer, default=1, comment="状态：1-启用，0-禁用")
    is_default = Column(Boolean, default=False, comment="是否默认模板")
    
    # 关系
    devices = relationship("Device", back_populates="template")
    items = relationship("MaintenanceItem", back_populates="template", cascade="all, delete-orphan")
