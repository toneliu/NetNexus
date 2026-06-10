from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.plugin_service import (
    PluginService, ConfigBackupService, InspectionService, TrafficService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class PluginCreate(BaseModel):
    name: str
    code: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    model_pattern: Optional[str] = None
    description: Optional[str] = None

class PluginBindCreate(BaseModel):
    device_id: int
    plugin_id: int
    override_config: Optional[dict] = None

class BackupCreate(BaseModel):
    device_id: int
    device_name: Optional[str] = None
    config_content: str
    backup_type: Optional[str] = "manual"

class InspectionTaskCreate(BaseModel):
    name: str
    task_type: str
    device_ids: List[int]
    cron_expression: Optional[str] = None
    command_keys: List[str]
    notify_on_error: Optional[bool] = True

# ==================== 控制器 ====================

pluginController = APIRouter(prefix="/network/plugin", tags=["网络管理-插件管理"])

@pluginController.get("/list")
async def get_plugin_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取插件列表"""
    try:
        service = PluginService(db)
        result = await service.get_plugin_list(page, page_size, vendor, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@pluginController.get("/all")
async def get_all_plugins(db: AsyncSession = Depends(get_db)):
    """获取所有插件"""
    try:
        service = PluginService(db)
        plugins = await service.get_all_plugins()
        return ResponseUtil.success(data=plugins)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@pluginController.get("/{plugin_id}")
async def get_plugin(plugin_id: int, db: AsyncSession = Depends(get_db)):
    """获取插件详情"""
    try:
        service = PluginService(db)
        plugin = await service.get_plugin_by_id(plugin_id)
        if not plugin:
            return ResponseUtil.error(msg="插件不存在")
        return ResponseUtil.success(data=plugin)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@pluginController.get("/{plugin_id}/commands")
async def get_plugin_commands(plugin_id: int, db: AsyncSession = Depends(get_db)):
    """获取插件的命令列表"""
    try:
        service = PluginService(db)
        commands = await service.get_commands_by_plugin(plugin_id)
        return ResponseUtil.success(data=commands)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@pluginController.post("")
@Log(title="插件管理", business_type=BusinessType.INSERT)
async def add_plugin(plugin: PluginCreate, db: AsyncSession = Depends(get_db)):
    """添加插件"""
    try:
        service = PluginService(db)
        result = await service.add_plugin(plugin.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加插件失败: {str(e)}")

@pluginController.post("/bind")
@Log(title="插件绑定", business_type=BusinessType.INSERT)
async def bind_device_plugin(bind: PluginBindCreate, db: AsyncSession = Depends(get_db)):
    """绑定设备插件"""
    try:
        service = PluginService(db)
        result = await service.bind_device_plugin(bind.device_id, bind.plugin_id, bind.override_config)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"绑定失败: {str(e)}")

@pluginController.get("/device/{device_id}")
async def get_device_plugin(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备绑定的插件"""
    try:
        service = PluginService(db)
        result = await service.get_device_plugin(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@pluginController.get("/device/{device_id}/command/{command_key}")
async def get_device_command(device_id: int, command_key: str, db: AsyncSession = Depends(get_db)):
    """获取设备命令"""
    try:
        service = PluginService(db)
        result = await service.execute_command(device_id, command_key)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置备份 ====================

configBackupController = APIRouter(prefix="/network/config-backup", tags=["网络管理-配置备份"])

@configBackupController.get("/list")
async def get_backup_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取备份列表"""
    try:
        service = ConfigBackupService(db)
        result = await service.get_backup_list(page, page_size, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configBackupController.post("")
@Log(title="配置备份", business_type=BusinessType.INSERT)
async def add_backup(backup: BackupCreate, db: AsyncSession = Depends(get_db)):
    """添加备份"""
    try:
        service = ConfigBackupService(db)
        result = await service.add_backup(backup.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"备份失败: {str(e)}")

@configBackupController.get("/device/{device_id}/latest")
async def get_latest_backup(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备最新备份"""
    try:
        service = ConfigBackupService(db)
        result = await service.get_latest_backup(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configBackupController.get("/device/{device_id}/compare")
async def compare_configs(device_id: int, db: AsyncSession = Depends(get_db)):
    """比较配置差异"""
    try:
        service = ConfigBackupService(db)
        result = await service.compare_configs(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 巡检管理 ====================

inspectionController = APIRouter(prefix="/network/inspection", tags=["网络管理-巡检管理"])

@inspectionController.get("/task/list")
async def get_task_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取巡检任务列表"""
    try:
        service = InspectionService(db)
        result = await service.get_task_list(page, page_size, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@inspectionController.post("/task")
@Log(title="巡检任务", business_type=BusinessType.INSERT)
async def add_task(task: InspectionTaskCreate, db: AsyncSession = Depends(get_db)):
    """添加巡检任务"""
    try:
        import json
        service = InspectionService(db)
        task_data = task.model_dump()
        task_data['device_ids'] = json.dumps(task_data['device_ids'])
        task_data['command_keys'] = json.dumps(task_data['command_keys'])
        result = await service.add_task(task_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加任务失败: {str(e)}")

@inspectionController.get("/record/list")
async def get_record_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None),
    task_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取巡检记录列表"""
    try:
        service = InspectionService(db)
        result = await service.get_record_list(page, page_size, device_id, task_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 流量监控 ====================

trafficController = APIRouter(prefix="/network/traffic", tags=["网络管理-流量监控"])

@trafficController.get("/device/{device_id}")
async def get_device_traffic(
    device_id: int,
    interface_name: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    """获取设备流量数据"""
    try:
        service = TrafficService(db)
        result = await service.get_traffic_data(device_id, interface_name, hours)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficController.get("/device/{device_id}/latest")
async def get_latest_traffic(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备最新流量"""
    try:
        service = TrafficService(db)
        result = await service.get_latest_traffic(device_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
