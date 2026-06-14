from sqlalchemy import Column, Integer, String, ForeignKey, Text, JSON, Boolean
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class MaintenanceItem(BaseModel):
    __tablename__ = "maintenance_items"
    
    template_id = Column(Integer, ForeignKey("maintenance_templates.id"), nullable=False, comment="模板ID")
    name = Column(String(100), nullable=False, comment="检修项名称")
    code = Column(String(50), nullable=False, comment="检修项编码")
    description = Column(Text, comment="描述")
    cycle_type = Column(String(20), nullable=False, comment="周期类型：daily/weekly/monthly/quarterly/yearly/custom")
    cycle_days = Column(Integer, comment="自定义周期天数")
    sort_order = Column(Integer, default=0, comment="排序")
    is_required = Column(Boolean, default=True, comment="是否必填")
    form_config = Column(JSON, comment="动态表单配置JSON")
    status = Column(Integer, default=1, comment="状态：1-启用，0-禁用")
    
    # 关系
    template = relationship("MaintenanceTemplate", back_populates="items")
    maintenance_records = relationship("MaintenanceRecord", back_populates="maintenance_item")
