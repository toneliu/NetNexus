from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.topology_service import TopologyService
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class TopologyCreate(BaseModel):
    name: str
    description: Optional[str] = None
    topology_type: Optional[str] = 'physical'

class TopologyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    topology_type: Optional[str] = None
    is_active: Optional[bool] = None

class DevicePosition(BaseModel):
    device_id: int
    position_x: int
    position_y: int

class SavePositionsRequest(BaseModel):
    positions: List[DevicePosition]

class AddDeviceRequest(BaseModel):
    device_id: int
    position_x: Optional[int] = 0
    position_y: Optional[int] = 0

class AddConnectionRequest(BaseModel):
    source_device_id: int
    target_device_id: int
    source_interface: Optional[str] = None
    target_interface: Optional[str] = None
    connection_type: Optional[str] = 'ethernet'
    bandwidth: Optional[int] = None
    description: Optional[str] = None

class UpdateConnectionRequest(BaseModel):
    source_interface: Optional[str] = None
    target_interface: Optional[str] = None
    connection_type: Optional[str] = None
    bandwidth: Optional[int] = None
    status: Optional[bool] = None
    description: Optional[str] = None

class SaveViewRequest(BaseModel):
    zoom_level: float
    center_x: float
    center_y: float

# ==================== 控制器 ====================

topologyController = APIRouter(prefix="/network/topology", tags=["网络管理-网络拓扑"])

# ---- 拓扑CRUD ----

@topologyController.get("/list")
async def get_topology_list(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """获取拓扑列表"""
    try:
        service = TopologyService(db)
        result = await service.get_topology_list(page, page_size)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.get("/all")
async def get_all_topologies(db: AsyncSession = Depends(get_db)):
    """获取所有拓扑"""
    try:
        service = TopologyService(db)
        result = await service.get_all_topologies()
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.get("/physical")
async def get_physical_topology(db: AsyncSession = Depends(get_db)):
    """获取物理拓扑"""
    try:
        service = TopologyService(db)
        result = await service.get_physical_topology()
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.get("/{topology_id}")
async def get_topology(topology_id: int, db: AsyncSession = Depends(get_db)):
    """获取拓扑详情"""
    try:
        service = TopologyService(db)
        result = await service.get_topology_by_id(topology_id)
        if not result:
            return ResponseUtil.error(msg="拓扑不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.post("")
async def create_topology(data: TopologyCreate, db: AsyncSession = Depends(get_db)):
    """创建拓扑"""
    try:
        service = TopologyService(db)
        result = await service.create_topology(data.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"创建失败: {str(e)}")

@topologyController.put("/{topology_id}")
async def update_topology(topology_id: int, data: TopologyUpdate, db: AsyncSession = Depends(get_db)):
    """更新拓扑"""
    try:
        service = TopologyService(db)
        result = await service.update_topology(topology_id, data.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="拓扑不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@topologyController.delete("/{topology_id}")
async def delete_topology(topology_id: int, db: AsyncSession = Depends(get_db)):
    """删除拓扑"""
    try:
        service = TopologyService(db)
        await service.delete_topology(topology_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

# ---- 拓扑数据 ----

@topologyController.get("/{topology_id}/data")
async def get_topology_data(topology_id: int, db: AsyncSession = Depends(get_db)):
    """获取拓扑完整数据"""
    try:
        service = TopologyService(db)
        result = await service.get_topology_data(topology_id)
        if not result:
            return ResponseUtil.error(msg="拓扑不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

# ---- 设备管理 ----

@topologyController.post("/{topology_id}/devices")
async def add_device(topology_id: int, data: AddDeviceRequest, db: AsyncSession = Depends(get_db)):
    """添加设备到拓扑"""
    try:
        service = TopologyService(db)
        result = await service.add_device_to_topology(
            topology_id, data.device_id, data.position_x, data.position_y
        )
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@topologyController.put("/{topology_id}/devices/{device_id}/position")
async def update_device_position(topology_id: int, device_id: int,
                                  data: DevicePosition, db: AsyncSession = Depends(get_db)):
    """更新设备位置"""
    try:
        service = TopologyService(db)
        await service.update_device_position(topology_id, device_id, data.position_x, data.position_y)
        return ResponseUtil.success(msg="位置已更新")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.post("/{topology_id}/save-positions")
async def save_positions(topology_id: int, data: SavePositionsRequest, db: AsyncSession = Depends(get_db)):
    """批量保存设备位置"""
    try:
        service = TopologyService(db)
        positions = [p.model_dump() for p in data.positions]
        await service.save_positions(topology_id, positions)
        return ResponseUtil.success(msg="位置已保存")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.delete("/{topology_id}/devices/{device_id}")
async def remove_device(topology_id: int, device_id: int, db: AsyncSession = Depends(get_db)):
    """从拓扑移除设备"""
    try:
        service = TopologyService(db)
        await service.remove_device_from_topology(topology_id, device_id)
        return ResponseUtil.success(msg="已移除")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

# ---- 连接管理 ----

@topologyController.post("/{topology_id}/connections")
async def add_connection(topology_id: int, data: AddConnectionRequest, db: AsyncSession = Depends(get_db)):
    """添加连接"""
    try:
        service = TopologyService(db)
        result = await service.add_connection(topology_id, data.model_dump())
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@topologyController.put("/{topology_id}/connections/{connection_id}")
async def update_connection(topology_id: int, connection_id: int,
                             data: UpdateConnectionRequest, db: AsyncSession = Depends(get_db)):
    """更新连接"""
    try:
        service = TopologyService(db)
        result = await service.update_connection(topology_id, connection_id, data.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="连接不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@topologyController.delete("/{topology_id}/connections/{connection_id}")
async def delete_connection(topology_id: int, connection_id: int, db: AsyncSession = Depends(get_db)):
    """删除连接"""
    try:
        service = TopologyService(db)
        await service.delete_connection(topology_id, connection_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

# ---- 视图状态 ----

@topologyController.post("/{topology_id}/save-view")
async def save_view(topology_id: int, data: SaveViewRequest, db: AsyncSession = Depends(get_db)):
    """保存视图状态"""
    try:
        service = TopologyService(db)
        await service.save_view_state(topology_id, data.zoom_level, data.center_x, data.center_y)
        return ResponseUtil.success(msg="视图已保存")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyController.get("/{topology_id}/view")
async def get_view(topology_id: int, db: AsyncSession = Depends(get_db)):
    """获取视图状态"""
    try:
        service = TopologyService(db)
        result = await service.get_view_state(topology_id)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
