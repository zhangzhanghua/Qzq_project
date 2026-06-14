from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission
from ..models.user import User
from ..models.device import Device
from ..models.organization import Organization
from ..models.maintenance_template import MaintenanceTemplate

router = APIRouter(prefix="/devices", tags=["设备管理"])


class DeviceCreate(BaseModel):
    device_no: str
    device_name: str
    device_type: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    manufacturer: Optional[str] = None
    organization_id: int
    template_id: Optional[int] = None
    install_date: Optional[datetime] = None
    location: Optional[str] = None
    description: Optional[str] = None


class DeviceUpdate(BaseModel):
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    manufacturer: Optional[str] = None
    organization_id: Optional[int] = None
    template_id: Optional[int] = None
    install_date: Optional[datetime] = None
    location: Optional[str] = None
    description: Optional[str] = None
    status: Optional[int] = None


class DeviceResponse(BaseModel):
    id: int
    device_no: str
    device_name: str
    device_type: Optional[str]
    model: Optional[str]
    serial_number: Optional[str]
    manufacturer: Optional[str]
    organization: dict
    template: Optional[dict]
    install_date: Optional[str]
    location: Optional[str]
    description: Optional[str]
    status: int
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[DeviceResponse])
async def get_devices(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    device_type: Optional[str] = None,
    organization_id: Optional[int] = None,
    template_id: Optional[int] = None,
    status: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("device:list")),
):
    """获取设备列表"""
    query = db.query(Device)
    
    # 根据用户角色过滤
    if not current_user.is_superadmin and current_user.role.level >= 3:
        # 队长只能查看本队组设备
        query = query.filter(Device.organization_id == current_user.organization_id)
    
    if keyword:
        query = query.filter(
            (Device.device_no.contains(keyword)) |
            (Device.device_name.contains(keyword))
        )
    
    if device_type:
        query = query.filter(Device.device_type == device_type)
    
    if organization_id:
        query = query.filter(Device.organization_id == organization_id)
    
    if template_id:
        query = query.filter(Device.template_id == template_id)
    
    if status is not None:
        query = query.filter(Device.status == status)
    
    devices = query.offset(skip).limit(limit).all()
    
    result = []
    for device in devices:
        template_info = None
        if device.template:
            template_info = {
                "id": device.template.id,
                "name": device.template.name,
                "code": device.template.code,
            }
        
        result.append(DeviceResponse(
            id=device.id,
            device_no=device.device_no,
            device_name=device.device_name,
            device_type=device.device_type,
            model=device.model,
            serial_number=device.serial_number,
            manufacturer=device.manufacturer,
            organization={
                "id": device.organization.id,
                "name": device.organization.name,
                "code": device.organization.code,
            },
            template=template_info,
            install_date=str(device.install_date) if device.install_date else None,
            location=device.location,
            description=device.description,
            status=device.status,
            created_at=str(device.created_at),
        ))
    
    return result


@router.post("/", response_model=DeviceResponse)
async def create_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("device:create")),
):
    """创建设备"""
    # 检查设备编号是否已存在
    existing_device = db.query(Device).filter(Device.device_no == device_data.device_no).first()
    if existing_device:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="设备编号已存在",
        )
    
    # 检查组织是否存在
    organization = db.query(Organization).filter(Organization.id == device_data.organization_id).first()
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="组织不存在",
        )
    
    # 检查模板是否存在
    if device_data.template_id:
        template = db.query(MaintenanceTemplate).filter(MaintenanceTemplate.id == device_data.template_id).first()
        if not template:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="检修模板不存在",
            )
    
    # 创建设备
    device = Device(
        device_no=device_data.device_no,
        device_name=device_data.device_name,
        device_type=device_data.device_type,
        model=device_data.model,
        serial_number=device_data.serial_number,
        manufacturer=device_data.manufacturer,
        organization_id=device_data.organization_id,
        template_id=device_data.template_id,
        install_date=device_data.install_date,
        location=device_data.location,
        description=device_data.description,
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    
    template_info = None
    if device.template:
        template_info = {
            "id": device.template.id,
            "name": device.template.name,
            "code": device.template.code,
        }
    
    return DeviceResponse(
        id=device.id,
        device_no=device.device_no,
        device_name=device.device_name,
        device_type=device.device_type,
        model=device.model,
        serial_number=device.serial_number,
        manufacturer=device.manufacturer,
        organization={
            "id": device.organization.id,
            "name": device.organization.name,
            "code": device.organization.code,
        },
        template=template_info,
        install_date=str(device.install_date) if device.install_date else None,
        location=device.location,
        description=device.description,
        status=device.status,
        created_at=str(device.created_at),
    )


@router.put("/{device_id}", response_model=DeviceResponse)
async def update_device(
    device_id: int,
    device_data: DeviceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("device:update")),
):
    """更新设备"""
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="设备不存在",
        )
    
    # 更新字段
    if device_data.device_name is not None:
        device.device_name = device_data.device_name
    if device_data.device_type is not None:
        device.device_type = device_data.device_type
    if device_data.model is not None:
        device.model = device_data.model
    if device_data.serial_number is not None:
        device.serial_number = device_data.serial_number
    if device_data.manufacturer is not None:
        device.manufacturer = device_data.manufacturer
    if device_data.organization_id is not None:
        device.organization_id = device_data.organization_id
    if device_data.template_id is not None:
        device.template_id = device_data.template_id
    if device_data.install_date is not None:
        device.install_date = device_data.install_date
    if device_data.location is not None:
        device.location = device_data.location
    if device_data.description is not None:
        device.description = device_data.description
    if device_data.status is not None:
        device.status = device_data.status
    
    db.commit()
    db.refresh(device)
    
    template_info = None
    if device.template:
        template_info = {
            "id": device.template.id,
            "name": device.template.name,
            "code": device.template.code,
        }
    
    return DeviceResponse(
        id=device.id,
        device_no=device.device_no,
        device_name=device.device_name,
        device_type=device.device_type,
        model=device.model,
        serial_number=device.serial_number,
        manufacturer=device.manufacturer,
        organization={
            "id": device.organization.id,
            "name": device.organization.name,
            "code": device.organization.code,
        },
        template=template_info,
        install_date=str(device.install_date) if device.install_date else None,
        location=device.location,
        description=device.description,
        status=device.status,
        created_at=str(device.created_at),
    )


@router.delete("/{device_id}")
async def delete_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("device:delete")),
):
    """删除设备"""
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="设备不存在",
        )
    
    db.delete(device)
    db.commit()
    
    return {"message": "删除成功"}
