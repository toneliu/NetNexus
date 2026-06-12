from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.discovery_alert_service import (
    DiscoveryService, AlertService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class ScanRequest(BaseModel):
    ip_range: str
    scan_name: Optional[str] = None

class AddDeviceRequest(BaseModel):
    ip: str
    name: Optional[str] = None
    device_type: Optional[str] = 'switch'

class AlertResolveRequest(BaseModel):
    resolved_by: Optional[str] = None

# ==================== 设备发现 ====================

discoveryController = APIRouter(prefix="/network/discovery", tags=["网络管理-设备发现"])

@discoveryController.get("/list")
async def get_discovery_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取发现记录列表"""
    try:
        service = DiscoveryService(db)
        result = await service.get_record_list(page, page_size)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@discoveryController.post("/scan")
async def start_scan(scan: ScanRequest, db: AsyncSession = Depends(get_db)):
    """开始扫描"""
    try:
        service = DiscoveryService(db)
        result = await service.ping_scan(scan.ip_range, scan.scan_name)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"扫描失败: {str(e)}")

@discoveryController.post("/add-device")
async def add_discovered_device(device: AddDeviceRequest, db: AsyncSession = Depends(get_db)):
    """添加发现的设备"""
    try:
        service = DiscoveryService(db)
        result = await service.add_discovered_device(device.ip, device.name, device.device_type)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加设备失败: {str(e)}")


# ==================== 告警管理 ====================

alertController = APIRouter(prefix="/network/alert", tags=["网络管理-告警管理"])

@alertController.get("/list")
async def get_alert_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    alert_type: Optional[str] = Query(None),
    alert_level: Optional[str] = Query(None),
    is_read: Optional[bool] = Query(None),
    is_resolved: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取告警列表"""
    try:
        service = AlertService(db)
        result = await service.get_alert_list(page, page_size, alert_type, alert_level, is_read, is_resolved)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertController.get("/stats")
async def get_alert_stats(db: AsyncSession = Depends(get_db)):
    """获取告警统计"""
    try:
        service = AlertService(db)
        stats = await service.get_alert_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertController.put("/{alert_id}/read")
async def mark_alert_read(alert_id: int, db: AsyncSession = Depends(get_db)):
    """标记已读"""
    try:
        service = AlertService(db)
        result = await service.mark_read(alert_id)
        return ResponseUtil.success(msg="已标记已读")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertController.put("/batch-read")
async def batch_mark_read(alert_ids: List[int], db: AsyncSession = Depends(get_db)):
    """批量标记已读"""
    try:
        service = AlertService(db)
        count = await service.batch_mark_read(alert_ids)
        return ResponseUtil.success(msg=f"已标记 {count} 条已读")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertController.put("/{alert_id}/resolve")
async def resolve_alert(alert_id: int, request: AlertResolveRequest, db: AsyncSession = Depends(get_db)):
    """解决告警"""
    try:
        service = AlertService(db)
        result = await service.resolve_alert(alert_id, request.resolved_by)
        return ResponseUtil.success(msg="已解决")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertController.post("/check")
async def check_device_status(db: AsyncSession = Depends(get_db)):
    """检查设备状态"""
    try:
        service = AlertService(db)
        await service.check_device_status()
        return ResponseUtil.success(msg="设备状态检查完成")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
