from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Permission(BaseModel):
    __tablename__ = "permissions"
    
    name = Column(String(100), nullable=False, comment="权限名称")
    code = Column(String(100), unique=True, nullable=False, comment="权限编码")
    module = Column(String(50), nullable=False, comment="所属模块")
    description = Column(Text, comment="描述")
    
    # 关系
    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")


# 角色权限关联表
from sqlalchemy import Table, ForeignKey

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True),
)
