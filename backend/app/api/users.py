from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.role import Role
from ..models.organization import Organization
from ..core.security import get_password_hash

router = APIRouter(prefix="/users", tags=["用户管理"])


class UserCreate(BaseModel):
    username: str
    password: str
    real_name: str
    phone: Optional[str] = None
    email: Optional[str] = None
    role_id: int
    organization_id: int


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    role_id: Optional[int] = None
    organization_id: Optional[int] = None
    status: Optional[int] = None


class UserResponse(BaseModel):
    id: int
    username: str
    real_name: str
    phone: Optional[str]
    email: Optional[str]
    role: dict
    organization: dict
    status: int
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    role_id: Optional[int] = None,
    organization_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("user:list")),
):
    """获取用户列表"""
    query = db.query(User)
    
    if keyword:
        query = query.filter(
            (User.username.contains(keyword)) |
            (User.real_name.contains(keyword))
        )
    
    if role_id:
        query = query.filter(User.role_id == role_id)
    
    if organization_id:
        query = query.filter(User.organization_id == organization_id)
    
    users = query.offset(skip).limit(limit).all()
    
    result = []
    for user in users:
        result.append(UserResponse(
            id=user.id,
            username=user.username,
            real_name=user.real_name,
            phone=user.phone,
            email=user.email,
            role={
                "id": user.role.id,
                "name": user.role.name,
                "code": user.role.code,
            },
            organization={
                "id": user.organization.id,
                "name": user.organization.name,
                "code": user.organization.code,
            },
            status=user.status,
            created_at=str(user.created_at),
        ))
    
    return result


@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("user:create")),
):
    """创建用户"""
    # 检查用户名是否已存在
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在",
        )
    
    # 检查角色是否存在
    role = db.query(Role).filter(Role.id == user_data.role_id).first()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色不存在",
        )
    
    # 检查组织是否存在
    organization = db.query(Organization).filter(Organization.id == user_data.organization_id).first()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="组织不存在",
        )
    
    # 创建用户
    user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        real_name=user_data.real_name,
        phone=user_data.phone,
        email=user_data.email,
        role_id=user_data.role_id,
        organization_id=user_data.organization_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserResponse(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        phone=user.phone,
        email=user.email,
        role={
            "id": user.role.id,
            "name": user.role.name,
            "code": user.role.code,
        },
        organization={
            "id": user.organization.id,
            "name": user.organization.name,
            "code": user.organization.code,
        },
        status=user.status,
        created_at=str(user.created_at),
    )


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("user:update")),
):
    """更新用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 更新字段
    if user_data.real_name is not None:
        user.real_name = user_data.real_name
    if user_data.phone is not None:
        user.phone = user_data.phone
    if user_data.email is not None:
        user.email = user_data.email
    if user_data.role_id is not None:
        user.role_id = user_data.role_id
    if user_data.organization_id is not None:
        user.organization_id = user_data.organization_id
    if user_data.status is not None:
        user.status = user_data.status
    
    db.commit()
    db.refresh(user)
    
    return UserResponse(
        id=user.id,
        username=user.username,
        real_name=user.real_name,
        phone=user.phone,
        email=user.email,
        role={
            "id": user.role.id,
            "name": user.role.name,
            "code": user.role.code,
        },
        organization={
            "id": user.organization.id,
            "name": user.organization.name,
            "code": user.organization.code,
        },
        status=user.status,
        created_at=str(user.created_at),
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("user:delete")),
):
    """删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 超级管理员不能删除自己
    if user.is_superadmin and user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除超级管理员",
        )
    
    db.delete(user)
    db.commit()
    
    return {"message": "删除成功"}


@router.post("/{user_id}/reset-password")
async def reset_password(
    user_id: int,
    new_password: str = "123456",
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("user:reset_password")),
):
    """重置用户密码"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    user.password_hash = get_password_hash(new_password)
    db.commit()
    
    return {"message": "密码重置成功"}
