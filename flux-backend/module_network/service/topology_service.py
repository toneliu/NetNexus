from sqlalchemy import select, func, and_, or_, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.topology_entities import TopologyView, TopologyViewDevice, TopologyViewConnection
from module_network.entity.network_entities import NetworkDevice, DeviceConnection
from utils.page_util import PageUtil, PageResponseModel


class TopologyService:
    """拓扑服务层"""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ==================== 拓扑CRUD ====================

    async def get_topology_list(self, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取拓扑列表"""
        query = select(TopologyView).order_by(TopologyView.create_time.desc())
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_topologies(self) -> List[Dict]:
        """获取所有拓扑"""
        result = await self.db.execute(
            select(TopologyView).where(TopologyView.is_active == True).order_by(TopologyView.name)
        )
        topologies = result.scalars().all()
        return [self._topology_to_dict(t) for t in topologies]

    async def get_topology_by_id(self, topology_id: int) -> Optional[Dict]:
        """获取拓扑详情"""
        result = await self.db.execute(
            select(TopologyView).where(TopologyView.id == topology_id)
        )
        topology = result.scalars().first()
        if topology:
            return self._topology_to_dict(topology)
        return None

    async def create_topology(self, data: dict) -> Dict:
        """创建拓扑"""
        topology = TopologyView(**data)
        self.db.add(topology)
        await self.db.flush()

        # 自动添加所有设备到拓扑（网格布局）
        devices_result = await self.db.execute(
            select(NetworkDevice).where(NetworkDevice.del_flag == '0')
        )
        devices = devices_result.scalars().all()

        cols = 4
        for i, device in enumerate(devices):
            row = i // cols
            col = i % cols
            topo_device = TopologyViewDevice(
                topology_id=topology.id,
                device_id=device.id,
                position_x=100 + col * 200,
                position_y=100 + row * 150,
                is_visible=True
            )
            self.db.add(topo_device)

        # 自动添加设备连接
        connections_result = await self.db.execute(select(DeviceConnection))
        connections = connections_result.scalars().all()
        for conn in connections:
            topo_conn = TopologyViewConnection(
                topology_id=topology.id,
                source_device_id=conn.source_device_id,
                target_device_id=conn.target_device_id,
                source_interface=conn.source_interface,
                target_interface=conn.target_interface,
                connection_type=conn.connection_type,
                bandwidth=conn.bandwidth,
                status=bool(conn.status),
                description=conn.description,
                is_visible=True
            )
            self.db.add(topo_conn)

        await self.db.commit()
        await self.db.refresh(topology)
        return self._topology_to_dict(topology)

    async def update_topology(self, topology_id: int, data: dict) -> Optional[Dict]:
        """更新拓扑"""
        result = await self.db.execute(
            select(TopologyView).where(TopologyView.id == topology_id)
        )
        topology = result.scalars().first()
        if not topology:
            return None

        for key, value in data.items():
            if hasattr(topology, key):
                setattr(topology, key, value)

        await self.db.flush()
        await self.db.commit()
        await self.db.refresh(topology)
        return self._topology_to_dict(topology)

    async def delete_topology(self, topology_id: int) -> bool:
        """删除拓扑"""
        await self.db.execute(
            delete(TopologyViewDevice).where(TopologyViewDevice.topology_id == topology_id)
        )
        await self.db.execute(
            delete(TopologyViewConnection).where(TopologyViewConnection.topology_id == topology_id)
        )
        await self.db.execute(
            delete(TopologyView).where(TopologyView.id == topology_id)
        )
        await self.db.commit()
        return True

    # ==================== 拓扑数据 ====================

    async def get_topology_data(self, topology_id: int) -> Optional[Dict]:
        """获取拓扑完整数据（节点+边+视图状态）"""
        topology = await self.get_topology_by_id(topology_id)
        if not topology:
            return None

        # 获取拓扑设备
        devices_result = await self.db.execute(
            select(TopologyViewDevice).where(TopologyViewDevice.topology_id == topology_id)
        )
        topo_devices = devices_result.scalars().all()

        # 获取设备详情
        nodes = []
        for td in topo_devices:
            if not td.is_visible:
                continue
            device_result = await self.db.execute(
                select(NetworkDevice).where(NetworkDevice.id == td.device_id)
            )
            device = device_result.scalars().first()
            if device:
                nodes.append({
                    'id': str(device.id),
                    'device_id': device.id,
                    'name': device.name,
                    'ip_address': device.ip_address,
                    'device_type': device.device_type,
                    'model': device.model,
                    'vendor': device.vendor,
                    'is_active': device.is_active,
                    'location': device.location,
                    'position_x': td.position_x,
                    'position_y': td.position_y,
                })

        # 获取拓扑连接
        connections_result = await self.db.execute(
            select(TopologyViewConnection).where(TopologyViewConnection.topology_id == topology_id)
        )
        topo_connections = connections_result.scalars().all()

        edges = []
        for tc in topo_connections:
            if not tc.is_visible:
                continue
            # 获取源设备和目标设备名称
            source_result = await self.db.execute(
                select(NetworkDevice).where(NetworkDevice.id == tc.source_device_id)
            )
            target_result = await self.db.execute(
                select(NetworkDevice).where(NetworkDevice.id == tc.target_device_id)
            )
            source = source_result.scalars().first()
            target = target_result.scalars().first()

            if source and target:
                edges.append({
                    'id': str(tc.id),
                    'source': str(tc.source_device_id),
                    'target': str(tc.target_device_id),
                    'source_name': source.name,
                    'target_name': target.name,
                    'source_interface': tc.source_interface,
                    'target_interface': tc.target_interface,
                    'connection_type': tc.connection_type,
                    'bandwidth': tc.bandwidth,
                    'status': tc.status,
                    'description': tc.description,
                })

        return {
            'topology': topology,
            'nodes': nodes,
            'edges': edges,
            'view_state': {
                'zoom_level': topology.get('zoom_level', 1.0),
                'center_x': topology.get('center_x', 0.0),
                'center_y': topology.get('center_y', 0.0),
            }
        }

    # ==================== 设备管理 ====================

    async def add_device_to_topology(self, topology_id: int, device_id: int,
                                      position_x: int = 0, position_y: int = 0) -> Dict:
        """添加设备到拓扑"""
        # 检查是否已存在
        result = await self.db.execute(
            select(TopologyViewDevice).where(
                and_(TopologyViewDevice.topology_id == topology_id,
                     TopologyViewDevice.device_id == device_id)
            )
        )
        if result.scalars().first():
            raise ValueError("设备已在拓扑中")

        topo_device = TopologyViewDevice(
            topology_id=topology_id,
            device_id=device_id,
            position_x=position_x,
            position_y=position_y,
            is_visible=True
        )
        self.db.add(topo_device)
        await self.db.commit()
        await self.db.refresh(topo_device)
        return self._topo_device_to_dict(topo_device)

    async def update_device_position(self, topology_id: int, device_id: int,
                                      position_x: int, position_y: int) -> bool:
        """更新设备位置"""
        await self.db.execute(
            update(TopologyViewDevice)
            .where(and_(
                TopologyViewDevice.topology_id == topology_id,
                TopologyViewDevice.device_id == device_id
            ))
            .values(position_x=position_x, position_y=position_y)
        )
        await self.db.commit()
        return True

    async def save_positions(self, topology_id: int, positions: List[Dict]) -> bool:
        """批量保存设备位置"""
        for pos in positions:
            await self.db.execute(
                update(TopologyViewDevice)
                .where(and_(
                    TopologyViewDevice.topology_id == topology_id,
                    TopologyViewDevice.device_id == pos['device_id']
                ))
                .values(position_x=pos['position_x'], position_y=pos['position_y'])
            )
        await self.db.commit()
        return True

    async def remove_device_from_topology(self, topology_id: int, device_id: int) -> bool:
        """从拓扑移除设备"""
        # 删除相关连接
        await self.db.execute(
            delete(TopologyViewConnection).where(
                and_(TopologyViewConnection.topology_id == topology_id,
                     or_(
                         TopologyViewConnection.source_device_id == device_id,
                         TopologyViewConnection.target_device_id == device_id
                     ))
            )
        )
        # 删除设备
        await self.db.execute(
            delete(TopologyViewDevice).where(
                and_(TopologyViewDevice.topology_id == topology_id,
                     TopologyViewDevice.device_id == device_id)
            )
        )
        await self.db.commit()
        return True

    # ==================== 连接管理 ====================

    async def add_connection(self, topology_id: int, data: dict) -> Dict:
        """添加连接"""
        # 检查是否已存在
        result = await self.db.execute(
            select(TopologyViewConnection).where(
                and_(
                    TopologyViewConnection.topology_id == topology_id,
                    or_(
                        and_(
                            TopologyViewConnection.source_device_id == data['source_device_id'],
                            TopologyViewConnection.target_device_id == data['target_device_id']
                        ),
                        and_(
                            TopologyViewConnection.source_device_id == data['target_device_id'],
                            TopologyViewConnection.target_device_id == data['source_device_id']
                        )
                    )
                )
            )
        )
        if result.scalars().first():
            raise ValueError("连接已存在")

        conn = TopologyViewConnection(topology_id=topology_id, **data)
        self.db.add(conn)
        await self.db.commit()
        await self.db.refresh(conn)
        return self._topo_connection_to_dict(conn)

    async def update_connection(self, topology_id: int, connection_id: int, data: dict) -> Optional[Dict]:
        """更新连接"""
        result = await self.db.execute(
            select(TopologyViewConnection).where(
                and_(TopologyViewConnection.id == connection_id,
                     TopologyViewConnection.topology_id == topology_id)
            )
        )
        conn = result.scalars().first()
        if not conn:
            return None

        for key, value in data.items():
            if hasattr(conn, key):
                setattr(conn, key, value)

        await self.db.commit()
        await self.db.refresh(conn)
        return self._topo_connection_to_dict(conn)

    async def delete_connection(self, topology_id: int, connection_id: int) -> bool:
        """删除连接"""
        await self.db.execute(
            delete(TopologyViewConnection).where(
                and_(TopologyViewConnection.id == connection_id,
                     TopologyViewConnection.topology_id == topology_id)
            )
        )
        await self.db.commit()
        return True

    # ==================== 视图状态 ====================

    async def save_view_state(self, topology_id: int, zoom_level: float,
                               center_x: float, center_y: float) -> bool:
        """保存视图状态"""
        await self.db.execute(
            update(TopologyView)
            .where(TopologyView.id == topology_id)
            .values(zoom_level=zoom_level, center_x=center_x, center_y=center_y)
        )
        await self.db.commit()
        return True

    async def get_view_state(self, topology_id: int) -> Optional[Dict]:
        """获取视图状态"""
        result = await self.db.execute(
            select(TopologyView).where(TopologyView.id == topology_id)
        )
        topology = result.scalars().first()
        if topology:
            return {
                'zoom_level': topology.zoom_level,
                'center_x': topology.center_x,
                'center_y': topology.center_y,
            }
        return None

    # ==================== 物理拓扑 ====================

    async def get_physical_topology(self) -> Dict:
        """获取物理拓扑（直接从设备和连接表）"""
        # 获取所有设备
        devices_result = await self.db.execute(
            select(NetworkDevice).where(NetworkDevice.del_flag == '0')
        )
        devices = devices_result.scalars().all()

        nodes = []
        for device in devices:
            nodes.append({
                'id': str(device.id),
                'name': device.name,
                'ip_address': device.ip_address,
                'device_type': device.device_type,
                'model': device.model,
                'vendor': device.vendor,
                'is_active': device.is_active,
                'location': device.location,
            })

        # 获取所有连接
        connections_result = await self.db.execute(select(DeviceConnection))
        connections = connections_result.scalars().all()

        edges = []
        for conn in connections:
            # 获取设备名称
            source_result = await self.db.execute(
                select(NetworkDevice).where(NetworkDevice.id == conn.source_device_id)
            )
            target_result = await self.db.execute(
                select(NetworkDevice).where(NetworkDevice.id == conn.target_device_id)
            )
            source = source_result.scalars().first()
            target = target_result.scalars().first()

            if source and target:
                edges.append({
                    'id': str(conn.id),
                    'source': str(conn.source_device_id),
                    'target': str(conn.target_device_id),
                    'source_name': source.name,
                    'target_name': target.name,
                    'source_interface': conn.source_interface,
                    'target_interface': conn.target_interface,
                    'connection_type': conn.connection_type,
                    'bandwidth': conn.bandwidth,
                    'status': bool(conn.status),
                    'description': conn.description,
                })

        return {'nodes': nodes, 'edges': edges}

    # ==================== 转换方法 ====================

    def _topology_to_dict(self, topology: TopologyView) -> Dict:
        return {
            'id': topology.id,
            'name': topology.name,
            'description': topology.description,
            'topology_type': topology.topology_type,
            'is_active': topology.is_active,
            'zoom_level': topology.zoom_level,
            'center_x': topology.center_x,
            'center_y': topology.center_y,
            'create_by': topology.create_by,
            'create_time': topology.create_time.strftime('%Y-%m-%d %H:%M:%S') if topology.create_time else None,
        }

    def _topo_device_to_dict(self, td: TopologyViewDevice) -> Dict:
        return {
            'id': td.id,
            'topology_id': td.topology_id,
            'device_id': td.device_id,
            'position_x': td.position_x,
            'position_y': td.position_y,
            'is_visible': td.is_visible,
        }

    def _topo_connection_to_dict(self, tc: TopologyViewConnection) -> Dict:
        return {
            'id': tc.id,
            'topology_id': tc.topology_id,
            'source_device_id': tc.source_device_id,
            'target_device_id': tc.target_device_id,
            'source_interface': tc.source_interface,
            'target_interface': tc.target_interface,
            'connection_type': tc.connection_type,
            'bandwidth': tc.bandwidth,
            'status': tc.status,
            'description': tc.description,
            'is_visible': tc.is_visible,
        }
