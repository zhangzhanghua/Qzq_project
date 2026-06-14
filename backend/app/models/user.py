from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, Text, DateTime, Table, func
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class User(BaseModel):
    __tablename__ = "users"
    
    username = Column(String(50), unique=True, nullable=False, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    real_name = Column(String(50), nullable=False, comment="真实姓名")
    phone = Column(String(20), comment="手机号")
    email = Column(String(100), comment="邮箱")
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False, comment="角色ID")
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=False, comment="组织ID")
    status = Column(Integer, default=1, comment="状态：1-启用，0-禁用")
    is_superadmin = Column(Boolean, default=False, comment="是否超级管理员")
    
    # 关系
    role = relationship("Role", back_populates="users")
    organization = relationship("Organization", back_populates="users")
    maintenance_records = relationship("MaintenanceRecord", back_populates="user")
    assigned_devices = relationship("Device", secondary="device_assignments", back_populates="assignees")


# 设备分配关联表（包机人）
device_assignments = Table(
    "device_assignments",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("device_id", Integer, ForeignKey("devices.id"), primary_key=True),
    Column("assigned_at", DateTime, default=func.now(), comment="分配时间"),
)
