from typing import Optional, List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..core import get_db, get_current_user, check_permission, ftp_client
from ..models.user import User
from ..models.maintenance_record import MaintenanceRecord
from ..models.maintenance_task import MaintenanceTask
from ..models.device import Device
from ..models.maintenance_item import MaintenanceItem

router = APIRouter(prefix="/maintenance-records", tags=["维护记录管理"])


class RecordCreate(BaseModel):
    task_id: int
    content: Optional[str] = None
    form_data: Optional[dict] = None
    remark: Optional[str] = None


class RecordResponse(BaseModel):
    id: int
    task: dict
    device: dict
    maintenance_item: dict
    user: dict
    content: Optional[str]
    form_data: Optional[dict]
    images: Optional[List[str]]
    videos: Optional[List[str]]
    attachments: Optional[List[str]]
    remark: Optional[str]
    completed_at: str
    created_at: str
    
    class Config:
        from_attributes = True


@router.get("/", response_model=List[RecordResponse])
async def get_records(
    skip: int = 0,
    limit: int = 100,
    keyword: Optional[str] = None,
    device_id: Optional[int] = None,
    maintenance_item_id: Optional[int] = None,
    user_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("record:list")),
):
    """获取维护记录列表"""
    query = db.query(MaintenanceRecord)
    
    # 根据用户角色过滤
    if current_user.role.level == 4:
        # 维护人员只能查看自己的记录
        query = query.filter(MaintenanceRecord.user_id == current_user.id)
    elif current_user.role.level == 3:
        # 队长只能查看本队组记录
        query = query.filter(MaintenanceRecord.device.has(
            Device.organization_id == current_user.organization_id
        ))
    
    if keyword:
        query = query.filter(MaintenanceRecord.content.contains(keyword))
    
    if device_id:
        query = query.filter(MaintenanceRecord.device_id == device_id)
    
    if maintenance_item_id:
        query = query.filter(MaintenanceRecord.maintenance_item_id == maintenance_item_id)
    
    if user_id:
        query = query.filter(MaintenanceRecord.user_id == user_id)
    
    if start_date:
        query = query.filter(MaintenanceRecord.completed_at >= start_date)
    
    if end_date:
        query = query.filter(MaintenanceRecord.completed_at <= end_date)
    
    records = query.order_by(MaintenanceRecord.completed_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for record in records:
        result.append(RecordResponse(
            id=record.id,
            task={
                "id": record.task.id,
                "task_no": record.task.task_no,
            },
            device={
                "id": record.device.id,
                "device_no": record.device.device_no,
                "device_name": record.device.device_name,
            },
            maintenance_item={
                "id": record.maintenance_item.id,
                "name": record.maintenance_item.name,
                "code": record.maintenance_item.code,
            },
            user={
                "id": record.user.id,
                "username": record.user.username,
                "real_name": record.user.real_name,
            },
            content=record.content,
            form_data=record.form_data,
            images=record.images,
            videos=record.videos,
            attachments=record.attachments,
            remark=record.remark,
            completed_at=str(record.completed_at),
            created_at=str(record.created_at),
        ))
    
    return result


@router.post("/", response_model=RecordResponse)
async def create_record(
    record_data: RecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("record:create")),
):
    """创建维护记录"""
    # 检查任务是否存在
    task = db.query(MaintenanceTask).filter(MaintenanceTask.id == record_data.task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="任务不存在",
        )
    
    # 检查任务状态
    if task.status not in [0, 1]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="任务状态不正确",
        )
    
    # 创建维护记录
    record = MaintenanceRecord(
        task_id=record_data.task_id,
        device_id=task.device_id,
        maintenance_item_id=task.maintenance_item_id,
        user_id=current_user.id,
        content=record_data.content,
        form_data=record_data.form_data,
        remark=record_data.remark,
        completed_at=datetime.now(),
    )
    db.add(record)
    
    # 更新任务状态
    task.status = 2
    task.completed_at = datetime.now()
    
    db.commit()
    db.refresh(record)
    
    return RecordResponse(
        id=record.id,
        task={
            "id": record.task.id,
            "task_no": record.task.task_no,
        },
        device={
            "id": record.device.id,
            "device_no": record.device.device_no,
            "device_name": record.device.device_name,
        },
        maintenance_item={
            "id": record.maintenance_item.id,
            "name": record.maintenance_item.name,
            "code": record.maintenance_item.code,
        },
        user={
            "id": record.user.id,
            "username": record.user.username,
            "real_name": record.user.real_name,
        },
        content=record.content,
        form_data=record.form_data,
        images=record.images,
        videos=record.videos,
        attachments=record.attachments,
        remark=record.remark,
        completed_at=str(record.completed_at),
        created_at=str(record.created_at),
    )


@router.post("/{record_id}/upload-images")
async def upload_images(
    record_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("record:update")),
):
    """上传图片"""
    record = db.query(MaintenanceRecord).filter(MaintenanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="记录不存在",
        )
    
    # 检查权限
    if record.user_id != current_user.id and current_user.role.level > 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权上传",
        )
    
    # 上传文件
    uploaded_files = []
    for file in files:
        # 生成远程路径
        remote_path = f"images/{record.device.device_no}/{datetime.now().strftime('%Y%m%d')}/{file.filename}"
        
        # 上传到FTP
        file_content = await file.read()
        import io
        file_obj = io.BytesIO(file_content)
        ftp_path = ftp_client.upload_file(file_obj, remote_path)
        
        uploaded_files.append(ftp_path)
    
    # 更新记录
    if record.images:
        record.images.extend(uploaded_files)
    else:
        record.images = uploaded_files
    
    db.commit()
    
    return {"message": "上传成功", "files": uploaded_files}


@router.post("/{record_id}/upload-videos")
async def upload_videos(
    record_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("record:update")),
):
    """上传视频"""
    record = db.query(MaintenanceRecord).filter(MaintenanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="记录不存在",
        )
    
    # 检查权限
    if record.user_id != current_user.id and current_user.role.level > 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权上传",
        )
    
    # 上传文件
    uploaded_files = []
    for file in files:
        # 生成远程路径
        remote_path = f"videos/{record.device.device_no}/{datetime.now().strftime('%Y%m%d')}/{file.filename}"
        
        # 上传到FTP
        file_content = await file.read()
        import io
        file_obj = io.BytesIO(file_content)
        ftp_path = ftp_client.upload_file(file_obj, remote_path)
        
        uploaded_files.append(ftp_path)
    
    # 更新记录
    if record.videos:
        record.videos.extend(uploaded_files)
    else:
        record.videos = uploaded_files
    
    db.commit()
    
    return {"message": "上传成功", "files": uploaded_files}


@router.post("/{record_id}/upload-attachments")
async def upload_attachments(
    record_id: int,
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(check_permission("record:update")),
):
    """上传附件"""
    record = db.query(MaintenanceRecord).filter(MaintenanceRecord.id == record_id).first()
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="记录不存在",
        )
    
    # 检查权限
    if record.user_id != current_user.id and current_user.role.level > 3:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权上传",
        )
    
    # 上传文件
    uploaded_files = []
    for file in files:
        # 生成远程路径
        remote_path = f"attachments/{record.device.device_no}/{datetime.now().strftime('%Y%m%d')}/{file.filename}"
        
        # 上传到FTP
        file_content = await file.read()
        import io
        file_obj = io.BytesIO(file_content)
        ftp_path = ftp_client.upload_file(file_obj, remote_path)
        
        uploaded_files.append(ftp_path)
    
    # 更新记录
    if record.attachments:
        record.attachments.extend(uploaded_files)
    else:
        record.attachments = uploaded_files
    
    db.commit()
    
    return {"message": "上传成功", "files": uploaded_files}
