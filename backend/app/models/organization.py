from sqlalchemy import Column, Integer, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Organization(BaseModel):
    __tablename__ = "organizations"
    
    name = Column(String(100), nullable=False, comment="组织名称")
    code = Column(String(50), unique=True, nullable=False, comment="组织编码")
    parent_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, comment="父组织ID")
    level = Column(Integer, nullable=False, comment="组织层级：1-集团，2-公司，3-科室，4-队组")
    description = Column(Text, comment="描述")
    status = Column(Integer, default=1, comment="状态：1-启用，0-禁用")
    
    # 关系
    parent = relationship("Organization", remote_side=lambda: Organization.id, backref="children")
    users = relationship("User", back_populates="organization")
    devices = relationship("Device", back_populates="organization")
