from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime

from config.get_db import get_db
from module_network.service.network_service import (
    NetworkDeviceService, NetworkHostService, IpPoolService,
    IpConflictService, DeviceConnectionService, ScheduledTaskService, NetworkDashboardService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class DeviceCreate(BaseModel):
    name: str
    ip_address: str
    device_type: str
    model: str
    location: str
    mac_address: Optional[str] = None
    vendor: Optional[str] = None
    os_version: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    enable_password: Optional[str] = None
    snmp_community: Optional[str] = None
    snmp_version: Optional[str] = None
    description: Optional[str] = None

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    ip_address: Optional[str] = None
    device_type: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    mac_address: Optional[str] = None
    vendor: Optional[str] = None
    os_version: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    enable_password: Optional[str] = None
    snmp_community: Optional[str] = None
    snmp_version: Optional[str] = None
    description: Optional[str] = None

class HostCreate(BaseModel):
    ip_address: str
    mac_address: Optional[str] = None
    hostname: Optional[str] = None
    os_type: Optional[str] = None
    gateway_device_id: Optional[int] = None
    interface_name: Optional[str] = None
    vlan_id: Optional[int] = None
    description: Optional[str] = None

class IpPoolCreate(BaseModel):
    name: str
    network_address: str
    subnet_mask: str
    gateway: Optional[str] = None
    vlan_id: Optional[int] = None
    description: Optional[str] = None

class ConnectionCreate(BaseModel):
    source_device_id: int
    target_device_id: int
    source_interface: Optional[str] = None
    target_interface: Optional[str] = None
    connection_type: Optional[str] = "ethernet"
    bandwidth: Optional[int] = None
    description: Optional[str] = None

class ScheduledTaskCreate(BaseModel):
    name: str
    task_type: str
    interval_minutes: int
    community: Optional[str] = None
    enabled: Optional[bool] = True
    description: Optional[str] = None

# ==================== 控制器 ====================

networkDeviceController = APIRouter(prefix="/network/device", tags=["网络管理-设备管理"])

@networkDeviceController.get("/list")
async def get_device_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    device_type: Optional[str] = Query(None, description="设备类型"),
    is_active: Optional[bool] = Query(None, description="是否在线"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取设备列表"""
    try:
        service = NetworkDeviceService(db)
        result = await service.get_device_list(page, page_size, device_type, is_active, keyword)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkDeviceController.get("/{device_id}")
async def get_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备详情"""
    try:
        service = NetworkDeviceService(db)
        device = await service.get_device_by_id(device_id)
        if not device:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(data=device)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkDeviceController.post("")
async def add_device(device: DeviceCreate, db: AsyncSession = Depends(get_db)):
    """添加设备"""
    try:
        service = NetworkDeviceService(db)
        result = await service.add_device(device.model_dump())
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=f"添加设备失败: {str(e)}")

@networkDeviceController.put("/{device_id}")
async def update_device(device_id: int, device: DeviceUpdate, db: AsyncSession = Depends(get_db)):
    """更新设备"""
    try:
        service = NetworkDeviceService(db)
        result = await service.update_device(device_id, device.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新设备失败: {str(e)}")

@networkDeviceController.delete("/{device_id}")
async def delete_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """删除设备"""
    try:
        service = NetworkDeviceService(db)
        result = await service.delete_device(device_id)
        if not result:
            return ResponseUtil.error(msg="设备不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除设备失败: {str(e)}")

@networkDeviceController.delete("/batch/{device_ids}")
async def batch_delete_devices(device_ids: str, db: AsyncSession = Depends(get_db)):
    """批量删除设备"""
    try:
        ids = [int(id) for id in device_ids.split(",")]
        service = NetworkDeviceService(db)
        count = await service.batch_delete_devices(ids)
        return ResponseUtil.success(msg=f"成功删除 {count} 个设备")
    except Exception as e:
        return ResponseUtil.error(msg=f"批量删除失败: {str(e)}")

@networkDeviceController.get("/{device_id}/check")
async def check_device_status(device_id: int, db: AsyncSession = Depends(get_db)):
    """检查设备在线状态"""
    try:
        service = NetworkDeviceService(db)
        is_online = await service.check_device_online(device_id)
        return ResponseUtil.success(data={"is_online": is_online})
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkDeviceController.get("/{device_id}/interfaces")
async def get_device_interfaces(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备接口列表"""
    try:
        service = NetworkDeviceService(db)
        interfaces = await service.get_device_interfaces(device_id)
        return ResponseUtil.success(data=interfaces)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 终端设备管理 ====================

networkHostController = APIRouter(prefix="/network/host", tags=["网络管理-终端管理"])

@networkHostController.get("/list")
async def get_host_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_online: Optional[bool] = Query(None, description="是否在线"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取终端列表"""
    try:
        service = NetworkHostService(db)
        result = await service.get_host_list(page, page_size, is_online, keyword)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkHostController.get("/{ip_address}")
async def get_host_by_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    """根据IP获取终端"""
    try:
        service = NetworkHostService(db)
        host = await service.get_host_by_ip(ip_address)
        if not host:
            return ResponseUtil.error(msg="终端不存在")
        return ResponseUtil.success(data=host)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkHostController.post("")
async def add_host(host: HostCreate, db: AsyncSession = Depends(get_db)):
    """添加终端"""
    try:
        service = NetworkHostService(db)
        result = await service.add_or_update_host(host.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加终端失败: {str(e)}")

@networkHostController.post("/batch")
async def batch_add_hosts(hosts: List[HostCreate], db: AsyncSession = Depends(get_db)):
    """批量添加终端"""
    try:
        service = NetworkHostService(db)
        count = await service.batch_add_hosts([h.model_dump() for h in hosts])
        return ResponseUtil.success(msg=f"成功添加 {count} 个终端")
    except Exception as e:
        return ResponseUtil.error(msg=f"批量添加失败: {str(e)}")


# ==================== IP地址池管理 ====================

ipPoolController = APIRouter(prefix="/network/ip-pool", tags=["网络管理-地址池"])

@ipPoolController.get("/list")
async def get_pool_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    keyword: Optional[str] = Query(None, description="关键字"),
    db: AsyncSession = Depends(get_db)
):
    """获取地址池列表"""
    try:
        service = IpPoolService(db)
        result = await service.get_pool_list(page, page_size, keyword)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipPoolController.post("")
async def add_pool(pool: IpPoolCreate, db: AsyncSession = Depends(get_db)):
    """添加地址池"""
    try:
        service = IpPoolService(db)
        result = await service.add_pool(pool.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加地址池失败: {str(e)}")

@ipPoolController.put("/{pool_id}")
async def update_pool(pool_id: int, pool: IpPoolCreate, db: AsyncSession = Depends(get_db)):
    """更新地址池"""
    try:
        service = IpPoolService(db)
        result = await service.update_pool(pool_id, pool.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="地址池不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新地址池失败: {str(e)}")

@ipPoolController.delete("/{pool_id}")
async def delete_pool(pool_id: int, db: AsyncSession = Depends(get_db)):
    """删除地址池"""
    try:
        service = IpPoolService(db)
        result = await service.delete_pool(pool_id)
        if not result:
            return ResponseUtil.error(msg="地址池不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除地址池失败: {str(e)}")


# ==================== IP冲突管理 ====================

ipConflictController = APIRouter(prefix="/network/ip-conflict", tags=["网络管理-IP冲突"])

@ipConflictController.get("/list")
async def get_conflict_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    resolved: Optional[bool] = Query(None, description="是否已解决"),
    db: AsyncSession = Depends(get_db)
):
    """获取冲突列表"""
    try:
        service = IpConflictService(db)
        result = await service.get_conflict_list(page, page_size, resolved)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipConflictController.put("/{conflict_id}/resolve")
async def resolve_conflict(conflict_id: int, db: AsyncSession = Depends(get_db)):
    """解决冲突"""
    try:
        service = IpConflictService(db)
        result = await service.resolve_conflict(conflict_id)
        if not result:
            return ResponseUtil.error(msg="冲突记录不存在")
        return ResponseUtil.success(msg="已解决")
    except Exception as e:
        return ResponseUtil.error(msg=f"解决冲突失败: {str(e)}")


# ==================== 设备连接管理 ====================

deviceConnectionController = APIRouter(prefix="/network/connection", tags=["网络管理-设备连接"])

@deviceConnectionController.get("/list")
async def get_all_connections(db: AsyncSession = Depends(get_db)):
    """获取所有连接"""
    try:
        service = DeviceConnectionService(db)
        connections = await service.get_all_connections()
        return ResponseUtil.success(data=connections)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceConnectionController.get("/device/{device_id}")
async def get_connections_by_device(device_id: int, db: AsyncSession = Depends(get_db)):
    """获取设备的所有连接"""
    try:
        service = DeviceConnectionService(db)
        connections = await service.get_connections_by_device(device_id)
        return ResponseUtil.success(data=connections)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceConnectionController.post("")
async def add_connection(connection: ConnectionCreate, db: AsyncSession = Depends(get_db)):
    """添加连接"""
    try:
        service = DeviceConnectionService(db)
        result = await service.add_connection(connection.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加连接失败: {str(e)}")

@deviceConnectionController.delete("/{connection_id}")
async def delete_connection(connection_id: int, db: AsyncSession = Depends(get_db)):
    """删除连接"""
    try:
        service = DeviceConnectionService(db)
        result = await service.delete_connection(connection_id)
        if not result:
            return ResponseUtil.error(msg="连接不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除连接失败: {str(e)}")


# ==================== 定时任务管理 ====================

scheduledTaskController = APIRouter(prefix="/network/scheduler", tags=["网络管理-定时任务"])

@scheduledTaskController.get("/list")
async def get_task_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    enabled: Optional[bool] = Query(None, description="是否启用"),
    db: AsyncSession = Depends(get_db)
):
    """获取任务列表"""
    try:
        service = ScheduledTaskService(db)
        result = await service.get_task_list(page, page_size, enabled)
        return ResponseUtil.success(data=vars(result) if hasattr(result, "__dict__") else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@scheduledTaskController.post("")
async def add_task(task: ScheduledTaskCreate, db: AsyncSession = Depends(get_db)):
    """添加任务"""
    try:
        service = ScheduledTaskService(db)
        result = await service.add_task(task.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加任务失败: {str(e)}")

@scheduledTaskController.put("/{task_id}")
async def update_task(task_id: int, task: ScheduledTaskCreate, db: AsyncSession = Depends(get_db)):
    """更新任务"""
    try:
        service = ScheduledTaskService(db)
        result = await service.update_task(task_id, task.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新任务失败: {str(e)}")

@scheduledTaskController.delete("/{task_id}")
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    """删除任务"""
    try:
        service = ScheduledTaskService(db)
        result = await service.delete_task(task_id)
        if not result:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除任务失败: {str(e)}")


# ==================== 网络仪表板 ====================

networkDashboardController = APIRouter(prefix="/network/dashboard", tags=["网络管理-仪表板"])

@networkDashboardController.get("/stats")
async def get_dashboard_stats(db: AsyncSession = Depends(get_db)):
    """获取仪表板统计数据"""
    try:
        service = NetworkDashboardService(db)
        stats = await service.get_dashboard_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkDashboardController.get("/health")
async def get_network_health(db: AsyncSession = Depends(get_db)):
    """获取网络健康状态"""
    try:
        service = NetworkDashboardService(db)
        health = await service.get_network_health()
        return ResponseUtil.success(data=health)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

# ==================== 种子数据 ====================

@networkDeviceController.post("/seed")
async def seed_devices(db: AsyncSession = Depends(get_db)):
    """初始化示例设备数据"""
    try:
        from module_network.entity.network_entities import NetworkDevice
        from sqlalchemy import select, func

        # 检查是否已有数据
        existing = await db.execute(select(func.count(NetworkDevice.id)))
        if existing.scalar() > 0:
            return ResponseUtil.success(msg="设备数据已存在，跳过初始化")

        devices_data = [
            {
                'name': '核心交换机-1F', 'ip_address': '192.168.1.1', 'device_type': 'switch',
                'model': 'S5720-52X-SI', 'location': '1楼机房', 'vendor': 'Huawei',
                'username': 'admin', 'password': 'admin@123', 'is_active': True,
                'description': '1楼核心交换机'
            },
            {
                'name': '汇聚交换机-2F', 'ip_address': '192.168.1.2', 'device_type': 'switch',
                'model': 'S5130-52S-HI', 'location': '2楼机房', 'vendor': 'H3C',
                'username': 'admin', 'password': 'admin@123', 'is_active': True,
                'description': '2楼汇聚交换机'
            },
            {
                'name': '接入交换机-3F', 'ip_address': '192.168.1.3', 'device_type': 'switch',
                'model': 'Catalyst 2960', 'location': '3楼机房', 'vendor': 'Cisco',
                'username': 'admin', 'password': 'admin@123', 'is_active': True,
                'description': '3楼接入交换机'
            },
            {
                'name': '出口路由器', 'ip_address': '192.168.1.254', 'device_type': 'router',
                'model': 'AR2220E', 'location': '1楼机房', 'vendor': 'Huawei',
                'username': 'admin', 'password': 'admin@123', 'is_active': True,
                'description': '出口路由器'
            },
            {
                'name': '防火墙', 'ip_address': '192.168.1.253', 'device_type': 'firewall',
                'model': 'USG6310E', 'location': '1楼机房', 'vendor': 'Huawei',
                'username': 'admin', 'password': 'admin@123', 'is_active': False,
                'description': '出口防火墙（离线维护中）'
            },
            {
                'name': '无线控制器', 'ip_address': '192.168.1.10', 'device_type': 'switch',
                'model': 'AC6005', 'location': '1楼机房', 'vendor': 'Huawei',
                'username': 'admin', 'password': 'admin@123', 'is_active': True,
                'description': '无线AP控制器'
            },
        ]

        created = []
        for data in devices_data:
            device = NetworkDevice(**data)
            db.add(device)
            created.append(data['name'])

        await db.commit()
        return ResponseUtil.success(msg=f"初始化完成: 创建了 {len(created)} 个设备", data=created)
    except Exception as e:
        return ResponseUtil.error(msg=f"初始化失败: {str(e)}")
