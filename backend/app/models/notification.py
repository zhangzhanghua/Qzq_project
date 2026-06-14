from sqlalchemy import Column, Integer, String, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .base import Base, BaseModel


class Notification(BaseModel):
    __tablename__ = "notifications"
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="接收用户ID")
    title = Column(String(200), nullable=False, comment="通知标题")
    content = Column(Text, comment="通知内容")
    type = Column(String(50), comment="通知类型：system/email/wechat/dingtalk/sms")
    is_read = Column(Boolean, default=False, comment="是否已读")
    related_type = Column(String(50), comment="关联类型：task/device/record")
    related_id = Column(Integer, comment="关联ID")
    
    # 关系
    user = relationship("User")
