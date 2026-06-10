from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
import subprocess
import platform
from datetime import datetime

from module_network.dao.network_dao import (
    NetworkDeviceDao, NetworkInterfaceDao, NetworkHostDao,
    IpPoolDao, IpConflictDao, DeviceConnectionDao, ScheduledTaskDao
)
from module_network.entity.network_entities import NetworkDevice
from utils.page_util import PageResponseModel


class NetworkDeviceService:
    """网络设备服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.device_dao = NetworkDeviceDao()
        self.interface_dao = NetworkInterfaceDao()

    async def get_device_by_id(self, device_id: int) -> Optional[Dict]:
        """获取设备详情"""
        device = await self.device_dao.get_device_by_id(self.db, device_id)
        if device:
            return self._device_to_dict(device)
        return None

    async def get_device_list(self, page: int = 1, page_size: int = 10,
                              device_type: str = None, is_active: bool = None,
                              keyword: str = None) -> PageResponseModel:
        """获取设备列表"""
        return await self.device_dao.get_device_list(self.db, page, page_size, device_type, is_active, keyword)

    async def add_device(self, device_data: dict) -> Dict:
        """添加设备"""
        # 检查IP是否已存在
        existing = await self.device_dao.get_device_by_ip(self.db, device_data.get('ip_address'))
        if existing:
            raise ValueError(f"IP地址 {device_data.get('ip_address')} 已存在")

        device = await self.device_dao.add_device(self.db, device_data)
        return self._device_to_dict(device)

    async def update_device(self, device_id: int, device_data: dict) -> Optional[Dict]:
        """更新设备"""
        device = await self.device_dao.update_device(self.db, device_id, device_data)
        if device:
            return self._device_to_dict(device)
        return None

    async def delete_device(self, device_id: int) -> bool:
        """删除设备"""
        return await self.device_dao.delete_device(self.db, device_id)

    async def batch_delete_devices(self, device_ids: List[int]) -> int:
        """批量删除设备"""
        return await self.device_dao.batch_delete_devices(self.db, device_ids)

    async def check_device_online(self, device_id: int) -> bool:
        """检查设备是否在线"""
        device = await self.device_dao.get_device_by_id(self.db, device_id)
        if not device:
            return False

        try:
            # 使用ping检测
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, '1', '-w', '2000', device.ip_address]
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)

            is_online = result.returncode == 0
            await self.device_dao.update_device_status(self.db, device_id, is_online)
            return is_online
        except Exception:
            await self.device_dao.update_device_status(self.db, device_id, False)
            return False

    async def get_device_interfaces(self, device_id: int) -> List[Dict]:
        """获取设备接口列表"""
        interfaces = await self.interface_dao.get_interfaces_by_device(self.db, device_id)
        return [self._interface_to_dict(interface) for interface in interfaces]

    def _device_to_dict(self, device: NetworkDevice) -> Dict:
        """设备对象转字典"""
        return {
            'id': device.id,
            'name': device.name,
            'ip_address': device.ip_address,
            'mac_address': device.mac_address,
            'device_type': device.device_type,
            'model': device.model,
            'vendor': device.vendor,
            'os_version': device.os_version,
            'location': device.location,
            'is_active': device.is_active,
            'last_seen': device.last_seen.strftime('%Y-%m-%d %H:%M:%S') if device.last_seen else None,
            'username': device.username,
            'snmp_community': device.snmp_community,
            'description': device.description,
            'create_time': device.create_time.strftime('%Y-%m-%d %H:%M:%S') if device.create_time else None,
        }

    def _interface_to_dict(self, interface) -> Dict:
        """接口对象转字典"""
        return {
            'id': interface.id,
            'device_id': interface.device_id,
            'name': interface.name,
            'description': interface.description,
            'mac_address': interface.mac_address,
            'ip_address': interface.ip_address,
            'status': interface.status,
            'speed': interface.speed,
            'duplex': interface.duplex,
            'vlan_id': interface.vlan_id,
        }


class NetworkHostService:
    """终端设备服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.host_dao = NetworkHostDao()

    async def get_host_list(self, page: int = 1, page_size: int = 10,
                            is_online: bool = None, keyword: str = None) -> PageResponseModel:
        """获取终端列表"""
        return await self.host_dao.get_host_list(self.db, page, page_size, is_online, keyword)

    async def get_host_by_ip(self, ip_address: str) -> Optional[Dict]:
        """根据IP获取终端"""
        host = await self.host_dao.get_host_by_ip(self.db, ip_address)
        if host:
            return self._host_to_dict(host)
        return None

    async def add_or_update_host(self, host_data: dict) -> Dict:
        """添加或更新终端"""
        host = await self.host_dao.add_or_update_host(self.db, host_data)
        return self._host_to_dict(host)

    async def batch_add_hosts(self, hosts_data: List[dict]) -> int:
        """批量添加终端"""
        return await self.host_dao.batch_add_hosts(self.db, hosts_data)

    def _host_to_dict(self, host) -> Dict:
        """终端对象转字典"""
        return {
            'id': host.id,
            'ip_address': host.ip_address,
            'mac_address': host.mac_address,
            'hostname': host.hostname,
            'os_type': host.os_type,
            'is_online': host.is_online,
            'first_seen': host.first_seen.strftime('%Y-%m-%d %H:%M:%S') if host.first_seen else None,
            'last_seen': host.last_seen.strftime('%Y-%m-%d %H:%M:%S') if host.last_seen else None,
            'gateway_device_id': host.gateway_device_id,
            'interface_name': host.interface_name,
            'vlan_id': host.vlan_id,
            'description': host.description,
        }


class IpPoolService:
    """IP地址池服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.pool_dao = IpPoolDao()

    async def get_pool_list(self, page: int = 1, page_size: int = 10,
                            keyword: str = None) -> PageResponseModel:
        """获取地址池列表"""
        return await self.pool_dao.get_pool_list(self.db, page, page_size, keyword)

    async def add_pool(self, pool_data: dict) -> Dict:
        """添加地址池"""
        pool = await self.pool_dao.add_pool(self.db, pool_data)
        return self._pool_to_dict(pool)

    async def update_pool(self, pool_id: int, pool_data: dict) -> Optional[Dict]:
        """更新地址池"""
        pool = await self.pool_dao.update_pool(self.db, pool_id, pool_data)
        if pool:
            return self._pool_to_dict(pool)
        return None

    async def delete_pool(self, pool_id: int) -> bool:
        """删除地址池"""
        return await self.pool_dao.delete_pool(self.db, pool_id)

    def _pool_to_dict(self, pool) -> Dict:
        """地址池对象转字典"""
        return {
            'id': pool.id,
            'name': pool.name,
            'network_address': pool.network_address,
            'subnet_mask': pool.subnet_mask,
            'gateway': pool.gateway,
            'vlan_id': pool.vlan_id,
            'description': pool.description,
            'create_time': pool.create_time.strftime('%Y-%m-%d %H:%M:%S') if pool.create_time else None,
        }


class IpConflictService:
    """IP冲突服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.conflict_dao = IpConflictDao()

    async def get_conflict_list(self, page: int = 1, page_size: int = 10,
                                resolved: bool = None) -> PageResponseModel:
        """获取冲突列表"""
        return await self.conflict_dao.get_conflict_list(self.db, page, page_size, resolved)

    async def add_conflict(self, conflict_data: dict) -> Dict:
        """添加冲突记录"""
        conflict = await self.conflict_dao.add_conflict(self.db, conflict_data)
        return self._conflict_to_dict(conflict)

    async def resolve_conflict(self, conflict_id: int) -> bool:
        """解决冲突"""
        return await self.conflict_dao.resolve_conflict(self.db, conflict_id)

    def _conflict_to_dict(self, conflict) -> Dict:
        """冲突对象转字典"""
        return {
            'id': conflict.id,
            'ip_address': conflict.ip_address,
            'mac_address1': conflict.mac_address1,
            'mac_address2': conflict.mac_address2,
            'device1_id': conflict.device1_id,
            'device2_id': conflict.device2_id,
            'conflict_time': conflict.conflict_time.strftime('%Y-%m-%d %H:%M:%S') if conflict.conflict_time else None,
            'resolved': conflict.resolved,
            'resolved_time': conflict.resolved_time.strftime('%Y-%m-%d %H:%M:%S') if conflict.resolved_time else None,
            'description': conflict.description,
        }


class DeviceConnectionService:
    """设备连接关系服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.connection_dao = DeviceConnectionDao()

    async def get_connections_by_device(self, device_id: int) -> List[Dict]:
        """获取设备的所有连接"""
        connections = await self.connection_dao.get_connections_by_device(self.db, device_id)
        return [self._connection_to_dict(conn) for conn in connections]

    async def get_all_connections(self) -> List[Dict]:
        """获取所有连接"""
        connections = await self.connection_dao.get_all_connections(self.db)
        return [self._connection_to_dict(conn) for conn in connections]

    async def add_connection(self, connection_data: dict) -> Dict:
        """添加连接"""
        connection = await self.connection_dao.add_connection(self.db, connection_data)
        return self._connection_to_dict(connection)

    async def delete_connection(self, connection_id: int) -> bool:
        """删除连接"""
        return await self.connection_dao.delete_connection(self.db, connection_id)

    async def batch_add_connections(self, connections_data: List[dict]) -> int:
        """批量添加连接"""
        return await self.connection_dao.batch_add_connections(self.db, connections_data)

    def _connection_to_dict(self, connection) -> Dict:
        """连接对象转字典"""
        return {
            'id': connection.id,
            'source_device_id': connection.source_device_id,
            'target_device_id': connection.target_device_id,
            'source_interface': connection.source_interface,
            'target_interface': connection.target_interface,
            'connection_type': connection.connection_type,
            'bandwidth': connection.bandwidth,
            'status': connection.status,
            'description': connection.description,
            'create_time': connection.create_time.strftime('%Y-%m-%d %H:%M:%S') if connection.create_time else None,
        }


class ScheduledTaskService:
    """定时任务服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.task_dao = ScheduledTaskDao()

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            enabled: bool = None) -> PageResponseModel:
        """获取任务列表"""
        return await self.task_dao.get_task_list(self.db, page, page_size, enabled)

    async def get_enabled_tasks(self) -> List[Dict]:
        """获取所有启用的任务"""
        tasks = await self.task_dao.get_enabled_tasks(self.db)
        return [self._task_to_dict(task) for task in tasks]

    async def add_task(self, task_data: dict) -> Dict:
        """添加任务"""
        task = await self.task_dao.add_task(self.db, task_data)
        return self._task_to_dict(task)

    async def update_task(self, task_id: int, task_data: dict) -> Optional[Dict]:
        """更新任务"""
        task = await self.task_dao.update_task(self.db, task_id, task_data)
        if task:
            return self._task_to_dict(task)
        return None

    async def delete_task(self, task_id: int) -> bool:
        """删除任务"""
        return await self.task_dao.delete_task(self.db, task_id)

    def _task_to_dict(self, task) -> Dict:
        """任务对象转字典"""
        return {
            'id': task.id,
            'name': task.name,
            'task_type': task.task_type,
            'interval_minutes': task.interval_minutes,
            'community': task.community,
            'enabled': task.enabled,
            'last_run_time': task.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if task.last_run_time else None,
            'next_run_time': task.next_run_time.strftime('%Y-%m-%d %H:%M:%S') if task.next_run_time else None,
            'description': task.description,
            'create_time': task.create_time.strftime('%Y-%m-%d %H:%M:%S') if task.create_time else None,
        }


class NetworkDashboardService:
    """网络仪表板服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_stats(self) -> Dict[str, Any]:
        """获取仪表板统计数据"""
        # 设备统计
        result = await self.db.execute(select(func.count(NetworkDevice.id)))
        total_devices = result.scalar()

        result = await self.db.execute(
            select(func.count(NetworkDevice.id)).where(NetworkDevice.is_active == True)
        )
        online_devices = result.scalar()

        # 按类型统计设备
        result = await self.db.execute(
            select(NetworkDevice.device_type, func.count(NetworkDevice.id))
            .group_by(NetworkDevice.device_type)
        )
        device_types = result.all()

        return {
            'total_devices': total_devices,
            'online_devices': online_devices,
            'offline_devices': total_devices - online_devices,
            'device_types': {dtype: count for dtype, count in device_types},
        }

    async def get_network_health(self) -> Dict[str, Any]:
        """获取网络健康状态"""
        # 这里可以添加更复杂的健康检查逻辑
        return {
            'status': 'healthy',
            'message': '网络运行正常',
            'timestamp': datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S'),
        }
