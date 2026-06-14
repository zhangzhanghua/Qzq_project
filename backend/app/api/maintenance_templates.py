from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.maintenance_template import MaintenanceTemplate
from ..models.maintenance_item import MaintenanceItem

router = APIRouter(prefix="/maintenance-templates", tags=["检修模板管理"])


class MaintenanceItemCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    cycle_type: str  # daily/weekly/monthly/quarterly/yearly/custom
    cycle_days: Optional[int] = None
    sort_order: int = 0
    is_required: bool = True
    form_config: Optional[dict] = None


class MaintenanceItemUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    cycle_type: Optional[str] = None
    cycle_days: Optional[int] = None
    sort_order: Optional[int] = None
    is_required: Optional[bool] = None
    form_config: Optional[dict] = None
    status: Optional[int] = None


class MaintenanceItemResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]
    cycle_type: str
    cycle_days: Optional[int]
    sort_order: int
    is_required: bool
    form_config: Optional[dict]
    status: int
    
    class Config:
        from_attributes = True


class TemplateCreate(BaseModel):
    name: str
    code: str
    description: Optional[str] = None
    device_type: Optional[str] = None
    is_default: bool = False
    items: List[MaintenanceItemCreate] = []


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    device_type: Optional[str] = None
    is_default: Optional[bool] = None
    status: Optional[int] = None


class TemplateResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]
    device_type: Optional[str]
    is_default: bool
    status: int
    items: List[MaintenanceItemResponse]
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[TemplateResponse])
async def get_templates(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    device_type: Optional[str] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:list")),
):
    """获取检修模板列表"""
    query = db.query(MaintenanceTemplate)
    
    if keyword:
        query = query.filter(
            (MaintenanceTemplate.name.contains(keyword)) |
            (MaintenanceTemplate.code.contains(keyword))
        )
    
    if device_type:
        query = query.filter(MaintenanceTemplate.device_type == device_type)
    
    if status is not None:
        query = query.filter(MaintenanceTemplate.status == status)
    
    templates = query.offset(skip).limit(limit).all()
    
    result = []
    for template in templates:
        items = []
        for item in template.items:
            items.append(MaintenanceItemResponse(
                id=item.id,
                name=item.name,
                code=item.code,
                description=item.description,
                cycle_type=item.cycle_type,
                cycle_days=item.cycle_days,
                sort_order=item.sort_order,
                is_required=item.is_required,
                form_config=item.form_config,
                status=item.status,
            ))
        
        result.append(TemplateResponse(
            id=template.id,
            name=template.name,
            code=template.code,
            description=template.description,
            device_type=template.device_type,
            is_default=template.is_default,
            status=template.status,
            items=items,
            created_at=str(template.created_at),
        ))
    
    return result


@router.post("/", response_model=TemplateResponse)
async def create_template(
    template_data: TemplateCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:create")),
):
    """创建检修模板"""
    # 检查模板编码是否已存在
    existing_template = db.query(MaintenanceTemplate).filter(
        MaintenanceTemplate.code == template_data.code
    ).first()
    if existing_template:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="模板编码已存在",
        )
    
    # 创建模板
    template = MaintenanceTemplate(
        name=template_data.name,
        code=template_data.code,
        description=template_data.description,
        device_type=template_data.device_type,
        is_default=template_data.is_default,
    )
    db.add(template)
    db.flush()  # 获取模板ID
    
    # 创建检修项
    for item_data in template_data.items:
        item = MaintenanceItem(
            template_id=template.id,
            name=item_data.name,
            code=item_data.code,
            description=item_data.description,
            cycle_type=item_data.cycle_type,
            cycle_days=item_data.cycle_days,
            sort_order=item_data.sort_order,
            is_required=item_data.is_required,
            form_config=item_data.form_config,
        )
        db.add(item)
    
    db.commit()
    db.refresh(template)
    
    items = []
    for item in template.items:
        items.append(MaintenanceItemResponse(
            id=item.id,
            name=item.name,
            code=item.code,
            description=item.description,
            cycle_type=item.cycle_type,
            cycle_days=item.cycle_days,
            sort_order=item.sort_order,
            is_required=item.is_required,
            form_config=item.form_config,
            status=item.status,
        ))
    
    return TemplateResponse(
        id=template.id,
        name=template.name,
        code=template.code,
        description=template.description,
        device_type=template.device_type,
        is_default=template.is_default,
        status=template.status,
        items=items,
        created_at=str(template.created_at),
    )


@router.put("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: int,
    template_data: TemplateUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:update")),
):
    """更新检修模板"""
    template = db.query(MaintenanceTemplate).filter(MaintenanceTemplate.id == template_id).first()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )
    
    # 更新字段
    if template_data.name is not None:
        template.name = template_data.name
    if template_data.code is not None:
        template.code = template_data.code
    if template_data.description is not None:
        template.description = template_data.description
    if template_data.device_type is not None:
        template.device_type = template_data.device_type
    if template_data.is_default is not None:
        template.is_default = template_data.is_default
    if template_data.status is not None:
        template.status = template_data.status
    
    db.commit()
    db.refresh(template)
    
    items = []
    for item in template.items:
        items.append(MaintenanceItemResponse(
            id=item.id,
            name=item.name,
            code=item.code,
            description=item.description,
            cycle_type=item.cycle_type,
            cycle_days=item.cycle_days,
            sort_order=item.sort_order,
            is_required=item.is_required,
            form_config=item.form_config,
            status=item.status,
        ))
    
    return TemplateResponse(
        id=template.id,
        name=template.name,
        code=template.code,
        description=template.description,
        device_type=template.device_type,
        is_default=template.is_default,
        status=template.status,
        items=items,
        created_at=str(template.created_at),
    )


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:delete")),
):
    """删除检修模板"""
    template = db.query(MaintenanceTemplate).filter(MaintenanceTemplate.id == template_id).first()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )
    
    # 检查是否有设备使用该模板
    if template.devices:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该模板正在被使用，无法删除",
        )
    
    db.delete(template)
    db.commit()
    
    return {"message": "删除成功"}


@router.post("/{template_id}/items", response_model=MaintenanceItemResponse)
async def add_template_item(
    template_id: int,
    item_data: MaintenanceItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:update")),
):
    """向模板添加检修项"""
    template = db.query(MaintenanceTemplate).filter(MaintenanceTemplate.id == template_id).first()
    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="模板不存在",
        )
    
    # 检查检修项编码是否已存在
    existing_item = db.query(MaintenanceItem).filter(
        MaintenanceItem.template_id == template_id,
        MaintenanceItem.code == item_data.code,
    ).first()
    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="检修项编码已存在",
        )
    
    # 创建检修项
    item = MaintenanceItem(
        template_id=template_id,
        name=item_data.name,
        code=item_data.code,
        description=item_data.description,
        cycle_type=item_data.cycle_type,
        cycle_days=item_data.cycle_days,
        sort_order=item_data.sort_order,
        is_required=item_data.is_required,
        form_config=item_data.form_config,
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    
    return MaintenanceItemResponse(
        id=item.id,
        name=item.name,
        code=item.code,
        description=item.description,
        cycle_type=item.cycle_type,
        cycle_days=item.cycle_days,
        sort_order=item.sort_order,
        is_required=item.is_required,
        form_config=item.form_config,
        status=item.status,
    )


@router.put("/{template_id}/items/{item_id}", response_model=MaintenanceItemResponse)
async def update_template_item(
    template_id: int,
    item_id: int,
    item_data: MaintenanceItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:update")),
):
    """更新模板检修项"""
    item = db.query(MaintenanceItem).filter(
        MaintenanceItem.id == item_id,
        MaintenanceItem.template_id == template_id,
    ).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="检修项不存在",
        )
    
    # 更新字段
    if item_data.name is not None:
        item.name = item_data.name
    if item_data.code is not None:
        item.code = item_data.code
    if item_data.description is not None:
        item.description = item_data.description
    if item_data.cycle_type is not None:
        item.cycle_type = item_data.cycle_type
    if item_data.cycle_days is not None:
        item.cycle_days = item_data.cycle_days
    if item_data.sort_order is not None:
        item.sort_order = item_data.sort_order
    if item_data.is_required is not None:
        item.is_required = item_data.is_required
    if item_data.form_config is not None:
        item.form_config = item_data.form_config
    if item_data.status is not None:
        item.status = item_data.status
    
    db.commit()
    db.refresh(item)
    
    return MaintenanceItemResponse(
        id=item.id,
        name=item.name,
        code=item.code,
        description=item.description,
        cycle_type=item.cycle_type,
        cycle_days=item.cycle_days,
        sort_order=item.sort_order,
        is_required=item.is_required,
        form_config=item.form_config,
        status=item.status,
    )


@router.delete("/{template_id}/items/{item_id}")
async def delete_template_item(
    template_id: int,
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("template:update")),
):
    """删除模板检修项"""
    item = db.query(MaintenanceItem).filter(
        MaintenanceItem.id == item_id,
        MaintenanceItem.template_id == template_id,
    ).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="检修项不存在",
        )
    
    db.delete(item)
    db.commit()
    
    return {"message": "删除成功"}
