from sqlalchemy import select, func, and_, or_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json
import asyncio
import subprocess
import platform

from module_network.entity.discovery_alert_entities import (
    DiscoveryRecord, NetAlert, AlertRule, TopologyMap, SnmpCollector
)
from module_network.entity.network_entities import NetworkDevice
from utils.page_util import PageUtil, PageResponseModel


class DiscoveryService:
    """设备发现服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_record_list(self, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取发现记录列表"""
        query = select(DiscoveryRecord).order_by(desc(DiscoveryRecord.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def ping_scan(self, ip_range: str, scan_name: str = None) -> Dict:
        """Ping扫描"""
        import ipaddress

        record = DiscoveryRecord(
            scan_name=scan_name or f"Ping扫描 {ip_range}",
            scan_type='ping',
            ip_range=ip_range,
            status='running'
        )
        self.db.add(record)
        await self.db.flush()

        try:
            # 解析IP范围
            if '-' in ip_range:
                parts = ip_range.split('-')
                start_ip = ipaddress.ip_address(parts[0].strip())
                end_ip = ipaddress.ip_address(parts[1].strip())
                ips = []
                current = start_ip
                while current <= end_ip:
                    ips.append(str(current))
                    current = ipaddress.ip_address(int(current) + 1)
            elif '/' in ip_range:
                network = ipaddress.ip_network(ip_range, strict=False)
                ips = [str(ip) for ip in network.hosts()]
            else:
                ips = [ip_range]

            record.total_ips = len(ips)

            # 并发ping
            found_devices = []
            new_devices = []

            for ip in ips:
                is_alive = await self._ping(ip)
                if is_alive:
                    found_devices.append(ip)
                    # 检查是否已存在
                    existing = await self.db.execute(
                        select(NetworkDevice).where(NetworkDevice.ip_address == ip)
                    )
                    if not existing.scalars().first():
                        new_devices.append(ip)

            record.found_count = len(found_devices)
            record.new_count = len(new_devices)
            record.status = 'completed'
            record.end_time = datetime.utcnow()
            record.duration = int((record.end_time - record.start_time).total_seconds())
            record.result_data = json.dumps({
                'found': found_devices,
                'new': new_devices
            })

            await self.db.commit()

            return {
                'record_id': record.id,
                'total_ips': record.total_ips,
                'found_count': record.found_count,
                'new_count': record.new_count,
                'found_devices': found_devices,
                'new_devices': new_devices,
                'duration': record.duration
            }

        except Exception as e:
            record.status = 'failed'
            await self.db.commit()
            raise e

    async def _ping(self, ip: str, timeout: int = 2) -> bool:
        """Ping单个IP"""
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, '1', '-w', str(timeout * 1000), ip]
            result = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await result.wait()
            return result.returncode == 0
        except Exception:
            return False

    async def add_discovered_device(self, ip: str, name: str = None,
                                     device_type: str = 'switch') -> Dict:
        """添加发现的设备"""
        device = NetworkDevice(
            name=name or f"Device-{ip}",
            ip_address=ip,
            device_type=device_type,
            model='Unknown',
            location='Auto-discovered',
            is_active=True
        )
        self.db.add(device)
        await self.db.commit()
        return {'id': device.id, 'ip': ip, 'name': device.name}


class AlertService:
    """告警服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_alert_list(self, page: int = 1, page_size: int = 10,
                             alert_type: str = None, alert_level: str = None,
                             is_read: bool = None, is_resolved: bool = None) -> PageResponseModel:
        """获取告警列表"""
        query = select(NetAlert)

        if alert_type:
            query = query.where(NetAlert.alert_type == alert_type)
        if alert_level:
            query = query.where(NetAlert.alert_level == alert_level)
        if is_read is not None:
            query = query.where(NetAlert.is_read == is_read)
        if is_resolved is not None:
            query = query.where(NetAlert.is_resolved == is_resolved)

        query = query.order_by(desc(NetAlert.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_alert_stats(self) -> Dict:
        """获取告警统计"""
        # 总告警数
        result = await self.db.execute(select(func.count(NetAlert.id)))
        total = result.scalar()

        # 未读告警
        result = await self.db.execute(
            select(func.count(NetAlert.id)).where(NetAlert.is_read == False)
        )
        unread = result.scalar()

        # 未解决告警
        result = await self.db.execute(
            select(func.count(NetAlert.id)).where(NetAlert.is_resolved == False)
        )
        unresolved = result.scalar()

        # 按级别统计
        result = await self.db.execute(
            select(NetAlert.alert_level, func.count(NetAlert.id))
            .where(NetAlert.is_resolved == False)
            .group_by(NetAlert.alert_level)
        )
        level_stats = {level: count for level, count in result.all()}

        # 最近24小时告警数
        yesterday = datetime.utcnow() - timedelta(hours=24)
        result = await self.db.execute(
            select(func.count(NetAlert.id)).where(NetAlert.create_time >= yesterday)
        )
        last_24h = result.scalar()

        return {
            'total': total,
            'unread': unread,
            'unresolved': unresolved,
            'level_stats': level_stats,
            'last_24h': last_24h
        }

    async def create_alert(self, alert_data: dict) -> Dict:
        """创建告警"""
        alert = NetAlert(**alert_data)
        self.db.add(alert)
        await self.db.commit()
        return self._alert_to_dict(alert)

    async def mark_read(self, alert_id: int) -> bool:
        """标记已读"""
        result = await self.db.execute(
            select(NetAlert).where(NetAlert.id == alert_id)
        )
        alert = result.scalars().first()
        if alert:
            alert.is_read = True
            await self.db.commit()
            return True
        return False

    async def batch_mark_read(self, alert_ids: List[int]) -> int:
        """批量标记已读"""
        from sqlalchemy import update
        await self.db.execute(
            update(NetAlert).where(NetAlert.id.in_(alert_ids)).values(is_read=True)
        )
        await self.db.commit()
        return len(alert_ids)

    async def resolve_alert(self, alert_id: int, resolved_by: str = None) -> bool:
        """解决告警"""
        result = await self.db.execute(
            select(NetAlert).where(NetAlert.id == alert_id)
        )
        alert = result.scalars().first()
        if alert:
            alert.is_resolved = True
            alert.resolved_time = datetime.utcnow()
            alert.resolved_by = resolved_by
            await self.db.commit()
            return True
        return False

    async def check_device_status(self):
        """检查设备状态并生成告警"""
        devices = await self.db.execute(
            select(NetworkDevice).where(NetworkDevice.del_flag == '0')
        )
        devices = devices.scalars().all()

        for device in devices:
            is_alive = await self._ping_device(device.ip_address)

            if not device.is_active and is_alive:
                # 设备上线
                device.is_active = True
                device.last_seen = datetime.utcnow()
                await self.create_alert({
                    'alert_type': 'device_up',
                    'alert_level': 'info',
                    'device_id': device.id,
                    'device_name': device.name,
                    'device_ip': device.ip_address,
                    'title': f'设备上线: {device.name}',
                    'content': f'设备 {device.name} ({device.ip_address}) 已恢复在线'
                })
            elif device.is_active and not is_alive:
                # 设备离线
                device.is_active = False
                await self.create_alert({
                    'alert_type': 'device_down',
                    'alert_level': 'critical',
                    'device_id': device.id,
                    'device_name': device.name,
                    'device_ip': device.ip_address,
                    'title': f'设备离线: {device.name}',
                    'content': f'设备 {device.name} ({device.ip_address}) 已离线'
                })

        await self.db.commit()

    async def _ping_device(self, ip: str) -> bool:
        """Ping设备"""
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, '1', '-w', '2000', ip]
            result = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            await result.wait()
            return result.returncode == 0
        except Exception:
            return False

    def _alert_to_dict(self, alert: NetAlert) -> Dict:
        return {
            'id': alert.id,
            'alert_type': alert.alert_type,
            'alert_level': alert.alert_level,
            'device_id': alert.device_id,
            'device_name': alert.device_name,
            'device_ip': alert.device_ip,
            'title': alert.title,
            'content': alert.content,
            'is_read': alert.is_read,
            'is_resolved': alert.is_resolved,
            'resolved_time': alert.resolved_time.strftime('%Y-%m-%d %H:%M:%S') if alert.resolved_time else None,
            'resolved_by': alert.resolved_by,
            'create_time': alert.create_time.strftime('%Y-%m-%d %H:%M:%S') if alert.create_time else None,
        }


class TopologyService:
    """拓扑服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_topology_list(self) -> List[Dict]:
        """获取拓扑图列表"""
        result = await self.db.execute(
            select(TopologyMap).order_by(desc(TopologyMap.is_default), desc(TopologyMap.create_time))
        )
        maps = result.scalars().all()
        return [self._map_to_dict(m) for m in maps]

    async def get_topology_by_id(self, topology_id: int) -> Optional[Dict]:
        """获取拓扑图详情"""
        result = await self.db.execute(
            select(TopologyMap).where(TopologyMap.id == topology_id)
        )
        topo = result.scalars().first()
        if topo:
            return self._map_to_dict(topo)
        return None

    async def generate_topology(self) -> Dict:
        """自动生成拓扑图"""
        # 获取所有设备
        devices_result = await self.db.execute(
            select(NetworkDevice).where(NetworkDevice.del_flag == '0')
        )
        devices = devices_result.scalars().all()

        # 获取所有连接
        from module_network.entity.network_entities import DeviceConnection
        connections_result = await self.db.execute(select(DeviceConnection))
        connections = connections_result.scalars().all()

        # 构建拓扑数据
        nodes = []
        for device in devices:
            nodes.append({
                'id': str(device.id),
                'name': device.name,
                'ip': device.ip_address,
                'type': device.device_type,
                'is_active': device.is_active,
                'x': 0,
                'y': 0
            })

        edges = []
        for conn in connections:
            edges.append({
                'source': str(conn.source_device_id),
                'target': str(conn.target_device_id),
                'source_interface': conn.source_interface,
                'target_interface': conn.target_interface,
                'bandwidth': conn.bandwidth,
                'status': conn.status
            })

        topology_data = json.dumps({'nodes': nodes, 'edges': edges})

        # 保存拓扑图
        topo = TopologyMap(
            name=f'自动生成拓扑 {datetime.utcnow().strftime("%Y-%m-%d %H:%M")}',
            layout_type='auto',
            topology_data=topology_data,
            create_by='system'
        )
        self.db.add(topo)
        await self.db.commit()

        return self._map_to_dict(topo)

    async def update_topology(self, topology_id: int, data: dict) -> Optional[Dict]:
        """更新拓扑图"""
        result = await self.db.execute(
            select(TopologyMap).where(TopologyMap.id == topology_id)
        )
        topo = result.scalars().first()
        if not topo:
            return None

        for key, value in data.items():
            if hasattr(topo, key):
                setattr(topo, key, value)

        await self.db.commit()
        return self._map_to_dict(topo)

    def _map_to_dict(self, topo: TopologyMap) -> Dict:
        return {
            'id': topo.id,
            'name': topo.name,
            'description': topo.description,
            'layout_type': topo.layout_type,
            'topology_data': json.loads(topo.topology_data) if topo.topology_data else None,
            'is_default': topo.is_default,
            'create_by': topo.create_by,
            'create_time': topo.create_time.strftime('%Y-%m-%d %H:%M:%S') if topo.create_time else None,
        }
