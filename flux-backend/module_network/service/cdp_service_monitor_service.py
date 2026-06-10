from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.cdp_service_monitor_entities import (
    NetLldpNeighbor, NetLldpHistory, NetServiceMonitor, NetServiceMonitorLog,
    NetCable, NetPatchPanel, NetPatchPanelPort,
    NetAlertEscalation, NetAlertEscalationLog, NetPortMapping, NetDevicePower
)
from utils.page_util import PageUtil, PageResponseModel


class LldpService:
    """链路层发现服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_neighbor_list(self, device_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取邻居列表"""
        query = select(NetLldpNeighbor)
        if device_id:
            query = query.where(NetLldpNeighbor.device_id == device_id)
        query = query.order_by(NetLldpNeighbor.device_id, NetLldpNeighbor.local_interface)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_neighbors(self, device_id: int = None) -> List[Dict]:
        """获取所有邻居"""
        query = select(NetLldpNeighbor)
        if device_id:
            query = query.where(NetLldpNeighbor.device_id == device_id)
        result = await self.db.execute(query)
        neighbors = result.scalars().all()
        return [self._neighbor_to_dict(n) for n in neighbors]

    async def get_topology_data(self) -> Dict:
        """获取拓扑数据"""
        result = await self.db.execute(select(NetLldpNeighbor))
        neighbors = result.scalars().all()

        nodes = set()
        links = []
        for n in neighbors:
            nodes.add(n.device_id)
            if n.remote_device_id:
                nodes.add(n.remote_device_id)
                links.append({
                    'source': str(n.device_id),
                    'target': str(n.remote_device_id),
                    'source_interface': n.local_interface,
                    'target_interface': n.remote_interface
                })

        return {
            'nodes': list(nodes),
            'links': links
        }

    async def add_neighbor(self, neighbor_data: dict) -> Dict:
        """添加邻居"""
        neighbor = NetLldpNeighbor(**neighbor_data)
        self.db.add(neighbor)
        await self.db.flush()
        await self.db.commit()
        return self._neighbor_to_dict(neighbor)

    async def update_neighbors(self, device_id: int, neighbors: List[dict]) -> int:
        """更新设备邻居"""
        # 删除旧邻居
        await self.db.execute(delete(NetLldpNeighbor).where(NetLldpNeighbor.device_id == device_id))
        # 添加新邻居
        count = 0
        for data in neighbors:
            data['device_id'] = device_id
            neighbor = NetLldpNeighbor(**data)
            self.db.add(neighbor)
            count += 1
        await self.db.commit()
        return count

    async def get_neighbor_stats(self) -> Dict:
        """获取邻居统计"""
        result = await self.db.execute(select(func.count(NetLldpNeighbor.id)))
        total = result.scalar()

        result = await self.db.execute(
            select(NetLldpNeighbor.device_id, func.count(NetLldpNeighbor.id))
            .group_by(NetLldpNeighbor.device_id)
        )
        device_stats = {d: c for d, c in result.all()}

        return {'total': total, 'device_stats': device_stats}

    def _neighbor_to_dict(self, neighbor: NetLldpNeighbor) -> Dict:
        return {
            'id': neighbor.id, 'device_id': neighbor.device_id,
            'local_interface': neighbor.local_interface,
            'remote_device_name': neighbor.remote_device_name,
            'remote_device_id': neighbor.remote_device_id,
            'remote_interface': neighbor.remote_interface,
            'remote_management_ip': neighbor.remote_management_ip,
            'capability': neighbor.capability,
            'last_update': neighbor.last_update.strftime('%Y-%m-%d %H:%M:%S') if neighbor.last_update else None,
        }


class ServiceMonitorService:
    """网络服务监控服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_monitor_list(self, page: int = 1, page_size: int = 10,
                               service_type: str = None, status: str = None) -> PageResponseModel:
        """获取监控列表"""
        query = select(NetServiceMonitor)
        if service_type:
            query = query.where(NetServiceMonitor.service_type == service_type)
        if status:
            query = query.where(NetServiceMonitor.status == status)
        query = query.order_by(NetServiceMonitor.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_monitors(self) -> List[Dict]:
        """获取所有监控"""
        result = await self.db.execute(
            select(NetServiceMonitor).where(NetServiceMonitor.is_active == True)
        )
        monitors = result.scalars().all()
        return [self._monitor_to_dict(m) for m in monitors]

    async def get_monitor_by_id(self, monitor_id: int) -> Optional[Dict]:
        """获取监控详情"""
        result = await self.db.execute(select(NetServiceMonitor).where(NetServiceMonitor.id == monitor_id))
        monitor = result.scalars().first()
        return self._monitor_to_dict(monitor) if monitor else None

    async def add_monitor(self, monitor_data: dict) -> Dict:
        """添加监控"""
        monitor = NetServiceMonitor(**monitor_data)
        self.db.add(monitor)
        await self.db.flush()
        await self.db.commit()
        return self._monitor_to_dict(monitor)

    async def update_monitor(self, monitor_id: int, monitor_data: dict) -> Optional[Dict]:
        """更新监控"""
        result = await self.db.execute(select(NetServiceMonitor).where(NetServiceMonitor.id == monitor_id))
        monitor = result.scalars().first()
        if not monitor:
            return None
        for key, value in monitor_data.items():
            if hasattr(monitor, key):
                setattr(monitor, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._monitor_to_dict(monitor)

    async def delete_monitor(self, monitor_id: int) -> bool:
        """删除监控"""
        await self.db.execute(delete(NetServiceMonitorLog).where(NetServiceMonitorLog.monitor_id == monitor_id))
        await self.db.execute(delete(NetServiceMonitor).where(NetServiceMonitor.id == monitor_id))
        await self.db.commit()
        return True

    async def add_check_result(self, result_data: dict) -> Dict:
        """添加检查结果"""
        result = NetServiceMonitorLog(**result_data)
        self.db.add(result)
        await self.db.flush()
        await self.db.commit()
        return self._log_to_dict(result)

    async def get_check_logs(self, monitor_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取检查日志"""
        query = select(NetServiceMonitorLog).where(NetServiceMonitorLog.monitor_id == monitor_id)
        query = query.order_by(desc(NetServiceMonitorLog.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_monitor_stats(self) -> Dict:
        """获取监控统计"""
        result = await self.db.execute(
            select(NetServiceMonitor.status, func.count(NetServiceMonitor.id))
            .group_by(NetServiceMonitor.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetServiceMonitor.service_type, func.count(NetServiceMonitor.id))
            .where(NetServiceMonitor.is_active == True)
            .group_by(NetServiceMonitor.service_type)
        )
        type_stats = {t: c for t, c in result.all()}

        return {'status_stats': status_stats, 'type_stats': type_stats}

    def _monitor_to_dict(self, monitor: NetServiceMonitor) -> Dict:
        return {
            'id': monitor.id, 'name': monitor.name, 'service_type': monitor.service_type,
            'target_host': monitor.target_host, 'target_port': monitor.target_port,
            'check_interval': monitor.check_interval, 'status': monitor.status,
            'response_time': monitor.response_time,
            'last_check_time': monitor.last_check_time.strftime('%Y-%m-%d %H:%M:%S') if monitor.last_check_time else None,
            'uptime_24h': float(monitor.uptime_24h) if monitor.uptime_24h else None,
            'uptime_7d': float(monitor.uptime_7d) if monitor.uptime_7d else None,
            'description': monitor.description,
        }

    def _log_to_dict(self, log: NetServiceMonitorLog) -> Dict:
        return {
            'id': log.id, 'monitor_id': log.monitor_id, 'status': log.status,
            'response_time': log.response_time, 'status_code': log.status_code,
            'error_msg': log.error_msg,
            'check_time': log.check_time.strftime('%Y-%m-%d %H:%M:%S') if log.check_time else None,
        }


class CableService:
    """线缆管理服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_cable_list(self, page: int = 1, page_size: int = 10,
                             cable_type: str = None, status: str = None,
                             keyword: str = None) -> PageResponseModel:
        """获取线缆列表"""
        query = select(NetCable)
        if cable_type:
            query = query.where(NetCable.cable_type == cable_type)
        if status:
            query = query.where(NetCable.status == status)
        if keyword:
            query = query.where(or_(
                NetCable.cable_code.like(f"%{keyword}%"),
                NetCable.source_device_name.like(f"%{keyword}%"),
                NetCable.dest_device_name.like(f"%{keyword}%")
            ))
        query = query.order_by(NetCable.cable_code)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_cables(self) -> List[Dict]:
        """获取所有线缆"""
        result = await self.db.execute(
            select(NetCable).where(NetCable.status == 'active')
        )
        cables = result.scalars().all()
        return [self._cable_to_dict(c) for c in cables]

    async def add_cable(self, cable_data: dict) -> Dict:
        """添加线缆"""
        cable = NetCable(**cable_data)
        self.db.add(cable)
        await self.db.flush()
        await self.db.commit()
        return self._cable_to_dict(cable)

    async def update_cable(self, cable_id: int, cable_data: dict) -> Optional[Dict]:
        """更新线缆"""
        result = await self.db.execute(select(NetCable).where(NetCable.id == cable_id))
        cable = result.scalars().first()
        if not cable:
            return None
        for key, value in cable_data.items():
            if hasattr(cable, key):
                setattr(cable, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._cable_to_dict(cable)

    async def delete_cable(self, cable_id: int) -> bool:
        """删除线缆"""
        await self.db.execute(delete(NetCable).where(NetCable.id == cable_id))
        await self.db.commit()
        return True

    async def get_cable_stats(self) -> Dict:
        """获取线缆统计"""
        result = await self.db.execute(
            select(NetCable.cable_type, func.count(NetCable.id))
            .where(NetCable.status == 'active')
            .group_by(NetCable.cable_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(NetCable.status, func.count(NetCable.id))
            .group_by(NetCable.status)
        )
        status_stats = {s: c for s, c in result.all()}

        return {'type_stats': type_stats, 'status_stats': status_stats}

    def _cable_to_dict(self, cable: NetCable) -> Dict:
        return {
            'id': cable.id, 'cable_code': cable.cable_code, 'cable_type': cable.cable_type,
            'length': float(cable.length) if cable.length else None, 'color': cable.color,
            'source_device_name': cable.source_device_name, 'source_port': cable.source_port,
            'dest_device_name': cable.dest_device_name, 'dest_port': cable.dest_port,
            'status': cable.status,
            'install_date': cable.install_date.strftime('%Y-%m-%d') if cable.install_date else None,
        }


class PatchPanelService:
    """配线架服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_panel_list(self, page: int = 1, page_size: int = 10,
                             cabinet_id: int = None, panel_type: str = None) -> PageResponseModel:
        """获取配线架列表"""
        query = select(NetPatchPanel)
        if cabinet_id:
            query = query.where(NetPatchPanel.cabinet_id == cabinet_id)
        if panel_type:
            query = query.where(NetPatchPanel.panel_type == panel_type)
        query = query.order_by(NetPatchPanel.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_panels(self) -> List[Dict]:
        """获取所有配线架"""
        result = await self.db.execute(select(NetPatchPanel))
        panels = result.scalars().all()
        return [self._panel_to_dict(p) for p in panels]

    async def add_panel(self, panel_data: dict) -> Dict:
        """添加配线架"""
        panel = NetPatchPanel(**panel_data)
        self.db.add(panel)
        await self.db.flush()
        await self.db.commit()
        return self._panel_to_dict(panel)

    async def update_panel(self, panel_id: int, panel_data: dict) -> Optional[Dict]:
        """更新配线架"""
        result = await self.db.execute(select(NetPatchPanel).where(NetPatchPanel.id == panel_id))
        panel = result.scalars().first()
        if not panel:
            return None
        for key, value in panel_data.items():
            if hasattr(panel, key):
                setattr(panel, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._panel_to_dict(panel)

    async def delete_panel(self, panel_id: int) -> bool:
        """删除配线架"""
        await self.db.execute(delete(NetPatchPanelPort).where(NetPatchPanelPort.panel_id == panel_id))
        await self.db.execute(delete(NetPatchPanel).where(NetPatchPanel.id == panel_id))
        await self.db.commit()
        return True

    async def get_panel_ports(self, panel_id: int) -> List[Dict]:
        """获取配线架端口"""
        result = await self.db.execute(
            select(NetPatchPanelPort).where(NetPatchPanelPort.panel_id == panel_id)
            .order_by(NetPatchPanelPort.port_number)
        )
        ports = result.scalars().all()
        return [self._port_to_dict(p) for p in ports]

    async def update_port(self, port_id: int, port_data: dict) -> Optional[Dict]:
        """更新端口"""
        result = await self.db.execute(select(NetPatchPanelPort).where(NetPatchPanelPort.id == port_id))
        port = result.scalars().first()
        if not port:
            return None
        for key, value in port_data.items():
            if hasattr(port, key):
                setattr(port, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._port_to_dict(port)

    def _panel_to_dict(self, panel: NetPatchPanel) -> Dict:
        return {
            'id': panel.id, 'name': panel.name, 'code': panel.code,
            'panel_type': panel.panel_type, 'port_count': panel.port_count,
            'used_ports': panel.used_ports, 'cabinet_id': panel.cabinet_id,
            'u_position': panel.u_position,
            'usage_rate': round(panel.used_ports / panel.port_count * 100, 2) if panel.port_count > 0 else 0,
        }

    def _port_to_dict(self, port: NetPatchPanelPort) -> Dict:
        return {
            'id': port.id, 'panel_id': port.panel_id, 'port_number': port.port_number,
            'port_name': port.port_name, 'status': port.status,
            'connected_device_id': port.connected_device_id,
            'connected_port': port.connected_port, 'label': port.label,
        }


class AlertEscalationService:
    """告警升级服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            alert_type: str = None) -> PageResponseModel:
        """获取升级规则列表"""
        query = select(NetAlertEscalation)
        if alert_type:
            query = query.where(NetAlertEscalation.alert_type == alert_type)
        query = query.order_by(NetAlertEscalation.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        result = await self.db.execute(
            select(NetAlertEscalation).where(NetAlertEscalation.is_active == True)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetAlertEscalation(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetAlertEscalation).where(NetAlertEscalation.id == rule_id))
        rule = result.scalars().first()
        if not rule:
            return None
        for key, value in rule_data.items():
            if hasattr(rule, key):
                setattr(rule, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def delete_rule(self, rule_id: int) -> bool:
        """删除规则"""
        await self.db.execute(delete(NetAlertEscalation).where(NetAlertEscalation.id == rule_id))
        await self.db.commit()
        return True

    async def get_escalation_logs(self, page: int = 1, page_size: int = 10,
                                  alert_id: int = None) -> PageResponseModel:
        """获取升级日志"""
        query = select(NetAlertEscalationLog)
        if alert_id:
            query = query.where(NetAlertEscalationLog.alert_id == alert_id)
        query = query.order_by(desc(NetAlertEscalationLog.escalation_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _rule_to_dict(self, rule: NetAlertEscalation) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'alert_type': rule.alert_type,
            'severity': rule.severity,
            'escalation_levels': json.loads(rule.escalation_levels) if rule.escalation_levels else [],
            'is_active': rule.is_active,
        }


class PortMappingService:
    """端口映射服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_port_list(self, device_id: int, page: int = 1, page_size: int = 10,
                            oper_status: str = None) -> PageResponseModel:
        """获取端口列表"""
        query = select(NetPortMapping).where(NetPortMapping.device_id == device_id)
        if oper_status:
            query = query.where(NetPortMapping.oper_status == oper_status)
        query = query.order_by(NetPortMapping.port_name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_ports(self, device_id: int) -> List[Dict]:
        """获取设备所有端口"""
        result = await self.db.execute(
            select(NetPortMapping).where(NetPortMapping.device_id == device_id)
        )
        ports = result.scalars().all()
        return [self._port_to_dict(p) for p in ports]

    async def update_port(self, port_id: int, port_data: dict) -> Optional[Dict]:
        """更新端口"""
        result = await self.db.execute(select(NetPortMapping).where(NetPortMapping.id == port_id))
        port = result.scalars().first()
        if not port:
            return None
        for key, value in port_data.items():
            if hasattr(port, key):
                setattr(port, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._port_to_dict(port)

    async def batch_update_ports(self, device_id: int, ports: List[dict]) -> int:
        """批量更新端口"""
        count = 0
        for port_data in ports:
            port_name = port_data.get('port_name')
            result = await self.db.execute(
                select(NetPortMapping).where(
                    and_(NetPortMapping.device_id == device_id, NetPortMapping.port_name == port_name)
                )
            )
            port = result.scalars().first()
            if port:
                for key, value in port_data.items():
                    if hasattr(port, key):
                        setattr(port, key, value)
            else:
                port_data['device_id'] = device_id
                port = NetPortMapping(**port_data)
                self.db.add(port)
            count += 1
        await self.db.commit()
        return count

    async def get_port_stats(self, device_id: int) -> Dict:
        """获取端口统计"""
        result = await self.db.execute(
            select(NetPortMapping.oper_status, func.count(NetPortMapping.id))
            .where(NetPortMapping.device_id == device_id)
            .group_by(NetPortMapping.oper_status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(select(func.count(NetPortMapping.id)).where(NetPortMapping.device_id == device_id))
        total = result.scalar()

        return {'total': total, 'status_stats': status_stats}

    def _port_to_dict(self, port: NetPortMapping) -> Dict:
        return {
            'id': port.id, 'device_id': port.device_id, 'port_name': port.port_name,
            'port_type': port.port_type, 'speed': port.speed,
            'admin_status': port.admin_status, 'oper_status': port.oper_status,
            'description': port.description, 'vlan_id': port.vlan_id,
            'mac_address': port.mac_address,
            'connected_device_name': port.connected_device_name,
            'connected_port': port.connected_port,
            'in_octets': port.in_octets, 'out_octets': port.out_octets,
            'in_errors': port.in_errors, 'out_errors': port.out_errors,
        }
