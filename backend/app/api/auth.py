from datetime import datetime, timedelta
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, create_access_token, get_current_user, verify_password
from ..models.user import User

router = APIRouter(prefix="/auth", tags=["认证管理"])


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_info: dict


class UserInfo(BaseModel):
    id: int
    username: str
    real_name: str
    role: dict
    organization: dict
    is_superadmin: bool


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.username == request.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
        )
    
    if user.status != 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被禁用",
        )
    
    # 创建访问令牌
    access_token = create_access_token(data={"sub": user.id})
    
    # 获取用户信息
    user_info = {
        "id": user.id,
        "username": user.username,
        "real_name": user.real_name,
        "role": {
            "id": user.role.id,
            "name": user.role.name,
            "code": user.role.code,
            "level": user.role.level,
        },
        "organization": {
            "id": user.organization.id,
            "name": user.organization.name,
            "code": user.organization.code,
            "level": user.organization.level,
        },
        "is_superadmin": user.is_superadmin,
    }
    
    return TokenResponse(
        access_token=access_token,
        user_info=user_info,
    )


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return UserInfo(
        id=current_user.id,
        username=current_user.username,
        real_name=current_user.real_name,
        role={
            "id": current_user.role.id,
            "name": current_user.role.name,
            "code": current_user.role.code,
            "level": current_user.role.level,
        },
        organization={
            "id": current_user.organization.id,
            "name": current_user.organization.name,
            "code": current_user.organization.code,
            "level": current_user.organization.level,
        },
        is_superadmin=current_user.is_superadmin,
    )


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """用户登出"""
    # 这里可以添加Token黑名单逻辑
    return {"message": "登出成功"}
