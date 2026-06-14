from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.organization import Organization

router = APIRouter(prefix="/organizations", tags=["组织管理"])


class OrganizationCreate(BaseModel):
    name: str
    code: str
    parent_id: Optional[int] = None
    level: int
    description: Optional[str] = None


class OrganizationUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    parent_id: Optional[int] = None
    level: Optional[int] = None
    description: Optional[str] = None
    status: Optional[int] = None


class OrganizationResponse(BaseModel):
    id: int
    name: str
    code: str
    parent_id: Optional[int]
    level: int
    description: Optional[str]
    status: int
    children: List["OrganizationResponse"] = []
    
    class Config:
        from_attributes = True


@router.get("/tree", response_model=List[OrganizationResponse])
async def get_organization_tree(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("organization:list")),
):
    """获取组织树"""
    # 获取所有组织
    organizations = db.query(Organization).filter(Organization.status == 1).all()
    
    # 构建树结构
    org_map = {org.id: org for org in organizations}
    tree = []
    
    for org in organizations:
        if org.parent_id is None:
            tree.append(org)
        else:
            parent = org_map.get(org.parent_id)
            if parent:
                if not hasattr(parent, "children"):
                    parent.children = []
                parent.children.append(org)
    
    def convert_to_dict(org):
        result = {
            "id": org.id,
            "name": org.name,
            "code": org.code,
            "parent_id": org.parent_id,
            "level": org.level,
            "description": org.description,
            "status": org.status,
            "children": [],
        }
        if hasattr(org, "children") and org.children:
            result["children"] = [convert_to_dict(child) for child in org.children]
        return result
    
    return [convert_to_dict(org) for org in tree]


@router.get("/", response_model=List[OrganizationResponse])
async def get_organizations(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    level: Optional[int] = None,
    parent_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("organization:list")),
):
    """获取组织列表"""
    query = db.query(Organization)
    
    if keyword:
        query = query.filter(
            (Organization.name.contains(keyword)) |
            (Organization.code.contains(keyword))
        )
    
    if level is not None:
        query = query.filter(Organization.level == level)
    
    if parent_id is not None:
        query = query.filter(Organization.parent_id == parent_id)
    
    organizations = query.offset(skip).limit(limit).all()
    
    result = []
    for org in organizations:
        result.append(OrganizationResponse(
            id=org.id,
            name=org.name,
            code=org.code,
            parent_id=org.parent_id,
            level=org.level,
            description=org.description,
            status=org.status,
            children=[],
        ))
    
    return result


@router.post("/", response_model=OrganizationResponse)
async def create_organization(
    org_data: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("organization:create")),
):
    """创建组织"""
    # 检查组织编码是否已存在
    existing_org = db.query(Organization).filter(Organization.code == org_data.code).first()
    if existing_org:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="组织编码已存在",
        )
    
    # 检查父组织是否存在
    if org_data.parent_id:
        parent_org = db.query(Organization).filter(Organization.id == org_data.parent_id).first()
        if not parent_org:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="父组织不存在",
            )
    
    # 创建组织
    org = Organization(
        name=org_data.name,
        code=org_data.code,
        parent_id=org_data.parent_id,
        level=org_data.level,
        description=org_data.description,
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        code=org.code,
        parent_id=org.parent_id,
        level=org.level,
        description=org.description,
        status=org.status,
        children=[],
    )


@router.put("/{org_id}", response_model=OrganizationResponse)
async def update_organization(
    org_id: int,
    org_data: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("organization:update")),
):
    """更新组织"""
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="组织不存在",
        )
    
    # 更新字段
    if org_data.name is not None:
        org.name = org_data.name
    if org_data.code is not None:
        org.code = org_data.code
    if org_data.parent_id is not None:
        org.parent_id = org_data.parent_id
    if org_data.level is not None:
        org.level = org_data.level
    if org_data.description is not None:
        org.description = org_data.description
    if org_data.status is not None:
        org.status = org_data.status
    
    db.commit()
    db.refresh(org)
    
    return OrganizationResponse(
        id=org.id,
        name=org.name,
        code=org.code,
        parent_id=org.parent_id,
        level=org.level,
        description=org.description,
        status=org.status,
        children=[],
    )


@router.delete("/{org_id}")
async def delete_organization(
    org_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("organization:delete")),
):
    """删除组织"""
    org = db.query(Organization).filter(Organization.id == org_id).first()
    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="组织不存在",
        )
    
    # 检查是否有子组织
    if org.children:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该组织下有子组织，无法删除",
        )
    
    # 检查是否有用户
    if org.users:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该组织下有用户，无法删除",
        )
    
    db.delete(org)
    db.commit()
    
    return {"message": "删除成功"}
