from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Role(BaseModel):
    __tablename__ = "roles"
    
    name = Column(String(50), unique=True, nullable=False, comment="角色名称")
    code = Column(String(50), unique=True, nullable=False, comment="角色编码")
    description = Column(Text, comment="描述")
    level = Column(Integer, nullable=False, comment="角色层级：1-超级管理员，2-管理员，3-队长，4-维护人员")
    status = Column(Integer, default=1, comment="状态：1-启用，0-禁用")
    
    # 关系
    users = relationship("User", back_populates="role")
    permissions = relationship("Permission", secondary="role_permissions", back_populates="roles")
