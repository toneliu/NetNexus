from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.advanced_service import (
    DeviceGroupService, BatchCommandService, UserCommandService,
    DeviceTagService, ConfigVersionService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class DeviceGroupCreate(BaseModel):
    name: str
    code: str
    parent_id: Optional[int] = 0
    description: Optional[str] = None
    icon: Optional[str] = 'folder'
    sort_order: Optional[int] = 0

class GroupDeviceCreate(BaseModel):
    device_ids: List[int]

class BatchCommandCreate(BaseModel):
    batch_name: Optional[str] = None
    command_key: Optional[str] = None
    command_text: str
    device_ids: List[int]

class UserCommandCreate(BaseModel):
    name: str
    command_key: Optional[str] = None
    command_text: str
    command_type: Optional[str] = 'query'
    description: Optional[str] = None
    is_public: Optional[bool] = False

class DeviceTagCreate(BaseModel):
    name: str
    color: Optional[str] = '#409eff'

class DeviceTagsCreate(BaseModel):
    tag_ids: List[int]

class ConfigVersionCreate(BaseModel):
    device_id: int
    config_content: str
    change_type: Optional[str] = 'manual'
    change_summary: Optional[str] = None

# ==================== 设备分组 ====================

deviceGroupController = APIRouter(prefix="/network/device-group", tags=["网络管理-设备分组"])

@deviceGroupController.get("/list")
async def get_group_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    parent_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取分组列表"""
    try:
        service = DeviceGroupService(db)
        result = await service.get_group_list(page, page_size, parent_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceGroupController.get("/tree")
async def get_group_tree(db: AsyncSession = Depends(get_db)):
    """获取分组树形结构"""
    try:
        service = DeviceGroupService(db)
        tree = await service.get_group_tree()
        return ResponseUtil.success(data=tree)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceGroupController.get("/all")
async def get_all_groups(db: AsyncSession = Depends(get_db)):
    """获取所有分组"""
    try:
        service = DeviceGroupService(db)
        groups = await service.get_all_groups()
        return ResponseUtil.success(data=groups)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceGroupController.post("")
@Log(title="设备分组", business_type=BusinessType.INSERT)
async def add_group(group: DeviceGroupCreate, db: AsyncSession = Depends(get_db)):
    """添加分组"""
    try:
        service = DeviceGroupService(db)
        result = await service.add_group(group.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加分组失败: {str(e)}")

@deviceGroupController.put("/{group_id}")
@Log(title="设备分组", business_type=BusinessType.UPDATE)
async def update_group(group_id: int, group: DeviceGroupCreate, db: AsyncSession = Depends(get_db)):
    """更新分组"""
    try:
        service = DeviceGroupService(db)
        result = await service.update_group(group_id, group.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="分组不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新分组失败: {str(e)}")

@deviceGroupController.delete("/{group_id}")
@Log(title="设备分组", business_type=BusinessType.DELETE)
async def delete_group(group_id: int, db: AsyncSession = Depends(get_db)):
    """删除分组"""
    try:
        service = DeviceGroupService(db)
        await service.delete_group(group_id)
        return ResponseUtil.success(msg="删除成功")
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@deviceGroupController.post("/{group_id}/devices")
@Log(title="设备分组", business_type=BusinessType.INSERT)
async def add_devices_to_group(group_id: int, data: GroupDeviceCreate, db: AsyncSession = Depends(get_db)):
    """添加设备到分组"""
    try:
        service = DeviceGroupService(db)
        count = await service.add_device_to_group(group_id, data.device_ids)
        return ResponseUtil.success(msg=f"成功添加 {count} 个设备")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceGroupController.delete("/{group_id}/devices/{device_id}")
@Log(title="设备分组", business_type=BusinessType.DELETE)
async def remove_device_from_group(group_id: int, device_id: int, db: AsyncSession = Depends(get_db)):
    """从分组移除设备"""
    try:
        service = DeviceGroupService(db)
        await service.remove_device_from_group(group_id, device_id)
        return ResponseUtil.success(msg="移除成功")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceGroupController.get("/{group_id}/devices")
async def get_group_devices(
    group_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取分组下的设备"""
    try:
        service = DeviceGroupService(db)
        result = await service.get_group_devices(group_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 批量命令 ====================

batchCommandController = APIRouter(prefix="/network/batch-command", tags=["网络管理-批量命令"])

@batchCommandController.get("/list")
async def get_batch_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取批量命令列表"""
    try:
        service = BatchCommandService(db)
        result = await service.get_batch_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchCommandController.post("")
@Log(title="批量命令", business_type=BusinessType.INSERT)
async def create_batch(batch: BatchCommandCreate, db: AsyncSession = Depends(get_db)):
    """创建批量命令"""
    try:
        service = BatchCommandService(db)
        batch_data = batch.model_dump()
        batch_data['device_ids'] = json.dumps(batch_data['device_ids'])
        batch_data['device_count'] = len(batch.device_ids)
        batch_data['create_by'] = '管理员'  # TODO: 从token获取
        result = await service.create_batch(batch_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"创建失败: {str(e)}")

@batchCommandController.get("/{batch_id}/details")
async def get_batch_details(batch_id: int, db: AsyncSession = Depends(get_db)):
    """获取批次执行详情"""
    try:
        service = BatchCommandService(db)
        details = await service.get_batch_details(batch_id)
        return ResponseUtil.success(data=details)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 用户命令 ====================

userCommandController = APIRouter(prefix="/network/user-command", tags=["网络管理-自定义命令"])

@userCommandController.get("/list")
async def get_command_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    is_public: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取命令列表"""
    try:
        service = UserCommandService(db)
        result = await service.get_command_list(page, page_size, is_public=is_public)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@userCommandController.get("/all")
async def get_all_commands(db: AsyncSession = Depends(get_db)):
    """获取所有可用命令"""
    try:
        service = UserCommandService(db)
        result = await service.get_command_list(page_size=100, is_public=True)
        return ResponseUtil.success(data=result.rows if hasattr(result, 'rows') else [])
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@userCommandController.post("")
@Log(title="自定义命令", business_type=BusinessType.INSERT)
async def add_command(command: UserCommandCreate, db: AsyncSession = Depends(get_db)):
    """添加命令"""
    try:
        service = UserCommandService(db)
        command_data = command.model_dump()
        command_data['user_id'] = 1  # TODO: 从token获取
        result = await service.add_command(command_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@userCommandController.put("/{command_id}")
@Log(title="自定义命令", business_type=BusinessType.UPDATE)
async def update_command(command_id: int, command: UserCommandCreate, db: AsyncSession = Depends(get_db)):
    """更新命令"""
    try:
        service = UserCommandService(db)
        result = await service.update_command(command_id, command.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="命令不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@userCommandController.delete("/{command_id}")
@Log(title="自定义命令", business_type=BusinessType.DELETE)
async def delete_command(command_id: int, db: AsyncSession = Depends(get_db)):
    """删除命令"""
    try:
        service = UserCommandService(db)
        await service.delete_command(command_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 设备标签 ====================

deviceTagController = APIRouter(prefix="/network/device-tag", tags=["网络管理-设备标签"])

@deviceTagController.get("/list")
async def get_tag_list(db: AsyncSession = Depends(get_db)):
    """获取标签列表"""
    try:
        service = DeviceTagService(db)
        tags = await service.get_all_tags()
        return ResponseUtil.success(data=tags)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceTagController.post("")
@Log(title="设备标签", business_type=BusinessType.INSERT)
async def add_tag(tag: DeviceTagCreate, db: AsyncSession = Depends(get_db)):
    """添加标签"""
    try:
        service = DeviceTagService(db)
        result = await service.add_tag(tag.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@deviceTagController.delete("/{tag_id}")
@Log(title="设备标签", business_type=BusinessType.DELETE)
async def delete_tag(tag_id: int, db: AsyncSession = Depends(get_db)):
    """删除标签"""
    try:
        service = DeviceTagService(db)
        await service.delete_tag(tag_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@deviceTagController.post("/device/{device_id}")
@Log(title="设备标签", business_type=BusinessType.INSERT)
async def add_device_tags(device_id: int, data: DeviceTagsCreate, db: AsyncSession = Depends(get_db)):
    """添加设备标签"""
    try:
        service = DeviceTagService(db)
        count = await service.add_device_tags(device_id, data.tag_ids)
        return ResponseUtil.success(msg=f"成功添加 {count} 个标签")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceTagController.get("/device/{device_id}")
async def get_device_tags(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备标签"""
    try:
        service = DeviceTagService(db)
        tags = await service.get_device_tags(device_id)
        return ResponseUtil.success(data=tags)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置版本 ====================

configVersionController = APIRouter(prefix="/network/config-version", tags=["网络管理-配置版本"])

@configVersionController.get("/list")
async def get_version_list(
    device_id: int = Query(...),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取配置版本列表"""
    try:
        service = ConfigVersionService(db)
        result = await service.get_version_list(device_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configVersionController.post("")
@Log(title="配置版本", business_type=BusinessType.INSERT)
async def add_version(version: ConfigVersionCreate, db: AsyncSession = Depends(get_db)):
    """添加配置版本"""
    try:
        service = ConfigVersionService(db)
        version_data = version.model_dump()
        version_data['create_by'] = '管理员'  # TODO: 从token获取
        result = await service.add_version(version_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configVersionController.get("/compare")
async def compare_versions(
    device_id: int = Query(...),
    version1: int = Query(...),
    version2: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    """比较配置版本"""
    try:
        service = ConfigVersionService(db)
        result = await service.compare_versions(device_id, version1, version2)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
