from sqlalchemy import Column, Integer, String, ForeignKey, Text, DateTime
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class OperationLog(BaseModel):
    __tablename__ = "operation_logs"
    
    user_id = Column(Integer, ForeignKey("users.id"), comment="操作用户ID")
    username = Column(String(50), comment="用户名")
    action = Column(String(50), nullable=False, comment="操作类型：login/logout/create/update/delete")
    module = Column(String(50), comment="操作模块")
    target_type = Column(String(50), comment="目标类型")
    target_id = Column(Integer, comment="目标ID")
    content = Column(Text, comment="操作内容")
    ip_address = Column(String(50), comment="IP地址")
    user_agent = Column(String(500), comment="User Agent")
    
    # 关系
    user = relationship("User")
