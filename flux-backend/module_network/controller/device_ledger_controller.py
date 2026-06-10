from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import date

from config.get_db import get_db
from module_network.service.device_ledger_service import RoomService, CabinetService, DeviceLedgerService
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class RoomCreate(BaseModel):
    name: str
    code: str
    location: Optional[str] = None
    floor: Optional[str] = None
    area: Optional[float] = None
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    power_capacity: Optional[float] = None
    contact_person: Optional[str] = None
    contact_phone: Optional[str] = None
    description: Optional[str] = None

class CabinetCreate(BaseModel):
    name: str
    code: str
    room_id: int
    row_no: Optional[str] = None
    col_no: Optional[str] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None
    total_u: Optional[int] = 42
    power_capacity: Optional[float] = None
    description: Optional[str] = None

class DeviceLedgerCreate(BaseModel):
    asset_code: Optional[str] = None
    device_name: str
    device_type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    firmware_version: Optional[str] = None
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    cabinet_id: Optional[int] = None
    start_u: Optional[int] = None
    end_u: Optional[int] = None
    power_consumption: Optional[float] = None
    purchase_date: Optional[str] = None
    warranty_date: Optional[str] = None
    supplier: Optional[str] = None
    purchase_price: Optional[float] = None
    depreciation_rate: Optional[float] = None
    current_value: Optional[float] = None
    status: Optional[str] = "in_use"
    responsible_user_id: Optional[int] = None
    responsible_user_name: Optional[str] = None
    remark: Optional[str] = None

class MaintenanceCreate(BaseModel):
    device_ledger_id: int
    maintenance_type: str
    maintenance_date: str
    maintenance_user: Optional[str] = None
    description: Optional[str] = None
    result: Optional[str] = None
    cost: Optional[float] = None
    next_maintenance_date: Optional[str] = None

# ==================== 控制器 ====================

roomController = APIRouter(prefix="/network/room", tags=["网络管理-机房管理"])

@roomController.get("/list")
async def get_room_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    status: Optional[str] = Query(None, description="状态"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取机房列表"""
    try:
        service = RoomService(db)
        result = await service.get_room_list(page, page_size, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@roomController.get("/all")
async def get_all_rooms(db: AsyncSession = Depends(get_db)):
    """获取所有机房"""
    try:
        service = RoomService(db)
        rooms = await service.get_all_rooms()
        return ResponseUtil.success(data=rooms)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@roomController.get("/{room_id}")
async def get_room(room_id: int, db: AsyncSession = Depends(get_db)):
    """获取机房详情"""
    try:
        service = RoomService(db)
        room = await service.get_room_by_id(room_id)
        if not room:
            return ResponseUtil.error(msg="机房不存在")
        return ResponseUtil.success(data=room)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@roomController.post("")
@Log(title="机房管理", business_type=BusinessType.INSERT)
async def add_room(room: RoomCreate, db: AsyncSession = Depends(get_db)):
    """添加机房"""
    try:
        service = RoomService(db)
        result = await service.add_room(room.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加机房失败: {str(e)}")

@roomController.put("/{room_id}")
@Log(title="机房管理", business_type=BusinessType.UPDATE)
async def update_room(room_id: int, room: RoomCreate, db: AsyncSession = Depends(get_db)):
    """更新机房"""
    try:
        service = RoomService(db)
        result = await service.update_room(room_id, room.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="机房不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新机房失败: {str(e)}")

@roomController.delete("/{room_id}")
@Log(title="机房管理", business_type=BusinessType.DELETE)
async def delete_room(room_id: int, db: AsyncSession = Depends(get_db)):
    """删除机房"""
    try:
        service = RoomService(db)
        result = await service.delete_room(room_id)
        if not result:
            return ResponseUtil.error(msg="机房不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除机房失败: {str(e)}")


# ==================== 机柜管理 ====================

cabinetController = APIRouter(prefix="/network/cabinet", tags=["网络管理-机柜管理"])

@cabinetController.get("/list")
async def get_cabinet_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    room_id: Optional[int] = Query(None, description="机房ID"),
    status: Optional[str] = Query(None, description="状态"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取机柜列表"""
    try:
        service = CabinetService(db)
        result = await service.get_cabinet_list(page, page_size, room_id, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cabinetController.get("/room/{room_id}")
async def get_cabinets_by_room(room_id: int, db: AsyncSession = Depends(get_db)):
    """获取机房下的所有机柜"""
    try:
        service = CabinetService(db)
        cabinets = await service.get_cabinets_by_room(room_id)
        return ResponseUtil.success(data=cabinets)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cabinetController.get("/{cabinet_id}")
async def get_cabinet(cabinet_id: int, db: AsyncSession = Depends(get_db)):
    """获取机柜详情"""
    try:
        service = CabinetService(db)
        cabinet = await service.get_cabinet_by_id(cabinet_id)
        if not cabinet:
            return ResponseUtil.error(msg="机柜不存在")
        return ResponseUtil.success(data=cabinet)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@cabinetController.post("")
@Log(title="机柜管理", business_type=BusinessType.INSERT)
async def add_cabinet(cabinet: CabinetCreate, db: AsyncSession = Depends(get_db)):
    """添加机柜"""
    try:
        service = CabinetService(db)
        result = await service.add_cabinet(cabinet.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加机柜失败: {str(e)}")

@cabinetController.put("/{cabinet_id}")
@Log(title="机柜管理", business_type=BusinessType.UPDATE)
async def update_cabinet(cabinet_id: int, cabinet: CabinetCreate, db: AsyncSession = Depends(get_db)):
    """更新机柜"""
    try:
        service = CabinetService(db)
        result = await service.update_cabinet(cabinet_id, cabinet.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="机柜不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新机柜失败: {str(e)}")

@cabinetController.delete("/{cabinet_id}")
@Log(title="机柜管理", business_type=BusinessType.DELETE)
async def delete_cabinet(cabinet_id: int, db: AsyncSession = Depends(get_db)):
    """删除机柜"""
    try:
        service = CabinetService(db)
        result = await service.delete_cabinet(cabinet_id)
        if not result:
            return ResponseUtil.error(msg="机柜不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除机柜失败: {str(e)}")


# ==================== 设备台账管理 ====================

deviceLedgerController = APIRouter(prefix="/network/device-ledger", tags=["网络管理-设备台账"])

@deviceLedgerController.get("/list")
async def get_ledger_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    device_type: Optional[str] = Query(None, description="设备类型"),
    cabinet_id: Optional[int] = Query(None, description="机柜ID"),
    status: Optional[str] = Query(None, description="状态"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取台账列表"""
    try:
        service = DeviceLedgerService(db)
        result = await service.get_ledger_list(page, page_size, device_type, cabinet_id, status, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLedgerController.get("/cabinet/{cabinet_id}")
async def get_ledgers_by_cabinet(cabinet_id: int, db: AsyncSession = Depends(get_db)):
    """获取机柜中的所有设备"""
    try:
        service = DeviceLedgerService(db)
        ledgers = await service.get_ledgers_by_cabinet(cabinet_id)
        return ResponseUtil.success(data=ledgers)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLedgerController.get("/stats")
async def get_device_stats(db: AsyncSession = Depends(get_db)):
    """获取设备统计"""
    try:
        service = DeviceLedgerService(db)
        stats = await service.get_device_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLedgerController.get("/{ledger_id}")
async def get_ledger(ledger_id: int, db: AsyncSession = Depends(get_db)):
    """获取台账详情"""
    try:
        service = DeviceLedgerService(db)
        ledger = await service.get_ledger_by_id(ledger_id)
        if not ledger:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(data=ledger)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceLedgerController.post("")
@Log(title="设备台账", business_type=BusinessType.INSERT)
async def add_ledger(ledger: DeviceLedgerCreate, db: AsyncSession = Depends(get_db)):
    """添加台账"""
    try:
        ledger_data = ledger.model_dump()
        ledger_data['create_by'] = '管理员'  # TODO: 从token获取

        service = DeviceLedgerService(db)
        result = await service.add_ledger(ledger_data)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"添加设备失败: {str(e)}")

@deviceLedgerController.put("/{ledger_id}")
@Log(title="设备台账", business_type=BusinessType.UPDATE)
async def update_ledger(ledger_id: int, ledger: DeviceLedgerCreate, db: AsyncSession = Depends(get_db)):
    """更新台账"""
    try:
        service = DeviceLedgerService(db)
        result = await service.update_ledger(ledger_id, ledger.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新设备失败: {str(e)}")

@deviceLedgerController.delete("/{ledger_id}")
@Log(title="设备台账", business_type=BusinessType.DELETE)
async def delete_ledger(ledger_id: int, db: AsyncSession = Depends(get_db)):
    """删除台账"""
    try:
        service = DeviceLedgerService(db)
        result = await service.delete_ledger(ledger_id)
        if not result:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除设备失败: {str(e)}")


# ==================== 维护记录 ====================

maintenanceController = APIRouter(prefix="/network/maintenance", tags=["网络管理-维护记录"])

@maintenanceController.get("/list")
async def get_maintenance_list(
    device_ledger_id: int = Query(..., description="设备台账ID"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: AsyncSession = Depends(get_db)
):
    """获取维护记录列表"""
    try:
        service = DeviceLedgerService(db)
        result = await service.get_maintenance_list(device_ledger_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@maintenanceController.post("")
@Log(title="维护记录", business_type=BusinessType.INSERT)
async def add_maintenance(maintenance: MaintenanceCreate, db: AsyncSession = Depends(get_db)):
    """添加维护记录"""
    try:
        maintenance_data = maintenance.model_dump()
        maintenance_data['create_by'] = '管理员'  # TODO: 从token获取

        service = DeviceLedgerService(db)
        result = await service.add_maintenance(maintenance_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加维护记录失败: {str(e)}")
