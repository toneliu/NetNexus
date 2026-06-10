from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.sla_qos_nat_vpn_lb_entities import (
    NetSla, NetSlaMeasure, NetSlaReport, NetQosPolicy, NetQosStats,
    NetNatRule, NetNatTranslation, NetVpnTunnel, NetVpnLog,
    NetLbVirtualService, NetLbRealServer, NetLbStats
)
from utils.page_util import PageUtil, PageResponseModel


class SlaService:
    """SLA服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_sla_list(self, page: int = 1, page_size: int = 10,
                           sla_type: str = None, status: str = None) -> PageResponseModel:
        """获取SLA列表"""
        query = select(NetSla)
        if sla_type:
            query = query.where(NetSla.sla_type == sla_type)
        if status:
            query = query.where(NetSla.status == status)
        query = query.order_by(desc(NetSla.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_slas(self) -> List[Dict]:
        """获取所有SLA"""
        result = await self.db.execute(
            select(NetSla).where(NetSla.status == 'active')
        )
        slas = result.scalars().all()
        return [self._sla_to_dict(s) for s in slas]

    async def add_sla(self, sla_data: dict) -> Dict:
        """添加SLA"""
        sla = NetSla(**sla_data)
        self.db.add(sla)
        await self.db.flush()
        await self.db.commit()
        return self._sla_to_dict(sla)

    async def update_sla(self, sla_id: int, sla_data: dict) -> Optional[Dict]:
        """更新SLA"""
        result = await self.db.execute(select(NetSla).where(NetSla.id == sla_id))
        sla = result.scalars().first()
        if not sla:
            return None
        for key, value in sla_data.items():
            if hasattr(sla, key):
                setattr(sla, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._sla_to_dict(sla)

    async def delete_sla(self, sla_id: int) -> bool:
        """删除SLA"""
        await self.db.execute(delete(NetSlaMeasure).where(NetSlaMeasure.sla_id == sla_id))
        await self.db.execute(delete(NetSlaReport).where(NetSlaReport.sla_id == sla_id))
        await self.db.execute(delete(NetSla).where(NetSla.id == sla_id))
        await self.db.commit()
        return True

    async def get_sla_stats(self) -> Dict:
        """获取SLA统计"""
        result = await self.db.execute(
            select(NetSla.sla_type, func.count(NetSla.id))
            .where(NetSla.status == 'active')
            .group_by(NetSla.sla_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetSla.id)).where(NetSla.status == 'active')
        )
        total = result.scalar()

        return {'total': total, 'type_stats': type_stats}

    def _sla_to_dict(self, sla: NetSla) -> Dict:
        return {
            'id': sla.id, 'name': sla.name, 'sla_type': sla.sla_type,
            'target_value': float(sla.target_value) if sla.target_value else None,
            'target_unit': sla.target_unit,
            'threshold_warning': float(sla.threshold_warning) if sla.threshold_warning else None,
            'threshold_critical': float(sla.threshold_critical) if sla.threshold_critical else None,
            'service_name': sla.service_name, 'customer_name': sla.customer_name,
            'status': sla.status,
            'start_date': sla.start_date.strftime('%Y-%m-%d') if sla.start_date else None,
            'end_date': sla.end_date.strftime('%Y-%m-%d') if sla.end_date else None,
        }


class QosService:
    """QoS服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              policy_type: str = None, device_id: int = None) -> PageResponseModel:
        """获取QoS策略列表"""
        query = select(NetQosPolicy)
        if policy_type:
            query = query.where(NetQosPolicy.policy_type == policy_type)
        if device_id:
            query = query.where(NetQosPolicy.device_id == device_id)
        query = query.order_by(NetQosPolicy.priority)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self) -> List[Dict]:
        """获取所有策略"""
        result = await self.db.execute(
            select(NetQosPolicy).where(NetQosPolicy.is_active == True)
            .order_by(NetQosPolicy.priority)
        )
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加策略"""
        policy = NetQosPolicy(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetQosPolicy).where(NetQosPolicy.id == policy_id))
        policy = result.scalars().first()
        if not policy:
            return None
        for key, value in policy_data.items():
            if hasattr(policy, key):
                setattr(policy, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def delete_policy(self, policy_id: int) -> bool:
        """删除策略"""
        await self.db.execute(delete(NetQosStats).where(NetQosStats.policy_id == policy_id))
        await self.db.execute(delete(NetQosPolicy).where(NetQosPolicy.id == policy_id))
        await self.db.commit()
        return True

    def _policy_to_dict(self, policy: NetQosPolicy) -> Dict:
        return {
            'id': policy.id, 'name': policy.name, 'policy_type': policy.policy_type,
            'priority': policy.priority, 'device_id': policy.device_id,
            'interface_name': policy.interface_name,
            'match_conditions': json.loads(policy.match_conditions) if policy.match_conditions else None,
            'action_config': json.loads(policy.action_config) if policy.action_config else None,
            'bandwidth_limit': float(policy.bandwidth_limit) if policy.bandwidth_limit else None,
            'dscp_marking': policy.dscp_marking, 'queue_type': policy.queue_type,
            'is_active': policy.is_active, 'description': policy.description,
        }


class NatService:
    """NAT服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            nat_type: str = None, device_id: int = None) -> PageResponseModel:
        """获取NAT规则列表"""
        query = select(NetNatRule)
        if nat_type:
            query = query.where(NetNatRule.nat_type == nat_type)
        if device_id:
            query = query.where(NetNatRule.device_id == device_id)
        query = query.order_by(desc(NetNatRule.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        result = await self.db.execute(
            select(NetNatRule).where(NetNatRule.is_active == True)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetNatRule(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetNatRule).where(NetNatRule.id == rule_id))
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
        await self.db.execute(delete(NetNatRule).where(NetNatRule.id == rule_id))
        await self.db.commit()
        return True

    def _rule_to_dict(self, rule: NetNatRule) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'nat_type': rule.nat_type,
            'direction': rule.direction, 'device_id': rule.device_id,
            'inside_local': rule.inside_local, 'inside_global': rule.inside_global,
            'outside_local': rule.outside_local, 'outside_global': rule.outside_global,
            'protocol': rule.protocol, 'hit_count': rule.hit_count,
            'is_active': rule.is_active, 'description': rule.description,
        }


class VpnService:
    """VPN服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_tunnel_list(self, page: int = 1, page_size: int = 10,
                              vpn_type: str = None, status: str = None) -> PageResponseModel:
        """获取VPN隧道列表"""
        query = select(NetVpnTunnel)
        if vpn_type:
            query = query.where(NetVpnTunnel.vpn_type == vpn_type)
        if status:
            query = query.where(NetVpnTunnel.status == status)
        query = query.order_by(desc(NetVpnTunnel.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_tunnels(self) -> List[Dict]:
        """获取所有隧道"""
        result = await self.db.execute(
            select(NetVpnTunnel).where(NetVpnTunnel.status == 'active')
        )
        tunnels = result.scalars().all()
        return [self._tunnel_to_dict(t) for t in tunnels]

    async def add_tunnel(self, tunnel_data: dict) -> Dict:
        """添加隧道"""
        tunnel = NetVpnTunnel(**tunnel_data)
        self.db.add(tunnel)
        await self.db.flush()
        await self.db.commit()
        return self._tunnel_to_dict(tunnel)

    async def update_tunnel(self, tunnel_id: int, tunnel_data: dict) -> Optional[Dict]:
        """更新隧道"""
        result = await self.db.execute(select(NetVpnTunnel).where(NetVpnTunnel.id == tunnel_id))
        tunnel = result.scalars().first()
        if not tunnel:
            return None
        for key, value in tunnel_data.items():
            if hasattr(tunnel, key):
                setattr(tunnel, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._tunnel_to_dict(tunnel)

    async def delete_tunnel(self, tunnel_id: int) -> bool:
        """删除隧道"""
        await self.db.execute(delete(NetVpnLog).where(NetVpnLog.tunnel_id == tunnel_id))
        await self.db.execute(delete(NetVpnTunnel).where(NetVpnTunnel.id == tunnel_id))
        await self.db.commit()
        return True

    async def get_vpn_stats(self) -> Dict:
        """获取VPN统计"""
        result = await self.db.execute(
            select(NetVpnTunnel.vpn_type, func.count(NetVpnTunnel.id))
            .where(NetVpnTunnel.status == 'active')
            .group_by(NetVpnTunnel.vpn_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(NetVpnTunnel.status, func.count(NetVpnTunnel.id))
            .group_by(NetVpnTunnel.status)
        )
        status_stats = {s: c for s, c in result.all()}

        return {'type_stats': type_stats, 'status_stats': status_stats}

    def _tunnel_to_dict(self, tunnel: NetVpnTunnel) -> Dict:
        return {
            'id': tunnel.id, 'name': tunnel.name, 'vpn_type': tunnel.vpn_type,
            'device_id': tunnel.device_id,
            'local_endpoint': tunnel.local_endpoint, 'remote_endpoint': tunnel.remote_endpoint,
            'local_subnet': tunnel.local_subnet, 'remote_subnet': tunnel.remote_subnet,
            'encryption': tunnel.encryption, 'authentication': tunnel.authentication,
            'status': tunnel.status,
            'bytes_in': tunnel.bytes_in, 'bytes_out': tunnel.bytes_out,
            'established_time': tunnel.established_time.strftime('%Y-%m-%d %H:%M:%S') if tunnel.established_time else None,
        }


class LoadBalanceService:
    """负载均衡服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_service_list(self, page: int = 1, page_size: int = 10,
                               status: str = None) -> PageResponseModel:
        """获取虚拟服务列表"""
        query = select(NetLbVirtualService)
        if status:
            query = query.where(NetLbVirtualService.status == status)
        query = query.order_by(desc(NetLbVirtualService.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_services(self) -> List[Dict]:
        """获取所有虚拟服务"""
        result = await self.db.execute(
            select(NetLbVirtualService).where(NetLbVirtualService.status == 'active')
        )
        services = result.scalars().all()
        return [self._service_to_dict(s) for s in services]

    async def get_service_by_id(self, service_id: int) -> Optional[Dict]:
        """获取虚拟服务详情"""
        result = await self.db.execute(select(NetLbVirtualService).where(NetLbVirtualService.id == service_id))
        service = result.scalars().first()
        if not service:
            return None

        service_dict = self._service_to_dict(service)

        # 获取后端服务器
        result = await self.db.execute(
            select(NetLbRealServer).where(NetLbRealServer.service_id == service_id)
        )
        servers = result.scalars().all()
        service_dict['servers'] = [self._server_to_dict(s) for s in servers]

        return service_dict

    async def add_service(self, service_data: dict) -> Dict:
        """添加虚拟服务"""
        service = NetLbVirtualService(**service_data)
        self.db.add(service)
        await self.db.flush()
        await self.db.commit()
        return self._service_to_dict(service)

    async def update_service(self, service_id: int, service_data: dict) -> Optional[Dict]:
        """更新虚拟服务"""
        result = await self.db.execute(select(NetLbVirtualService).where(NetLbVirtualService.id == service_id))
        service = result.scalars().first()
        if not service:
            return None
        for key, value in service_data.items():
            if hasattr(service, key):
                setattr(service, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._service_to_dict(service)

    async def delete_service(self, service_id: int) -> bool:
        """删除虚拟服务"""
        await self.db.execute(delete(NetLbRealServer).where(NetLbRealServer.service_id == service_id))
        await self.db.execute(delete(NetLbStats).where(NetLbStats.service_id == service_id))
        await self.db.execute(delete(NetLbVirtualService).where(NetLbVirtualService.id == service_id))
        await self.db.commit()
        return True

    async def add_server(self, server_data: dict) -> Dict:
        """添加后端服务器"""
        server = NetLbRealServer(**server_data)
        self.db.add(server)
        await self.db.flush()
        await self.db.commit()
        return self._server_to_dict(server)

    async def get_servers_by_service(self, service_id: int) -> List[Dict]:
        """获取服务的后端服务器"""
        result = await self.db.execute(
            select(NetLbRealServer).where(NetLbRealServer.service_id == service_id)
        )
        servers = result.scalars().all()
        return [self._server_to_dict(s) for s in servers]

    async def update_server(self, server_id: int, server_data: dict) -> Optional[Dict]:
        """更新后端服务器"""
        result = await self.db.execute(select(NetLbRealServer).where(NetLbRealServer.id == server_id))
        server = result.scalars().first()
        if not server:
            return None
        for key, value in server_data.items():
            if hasattr(server, key):
                setattr(server, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._server_to_dict(server)

    async def delete_server(self, server_id: int) -> bool:
        """删除后端服务器"""
        await self.db.execute(delete(NetLbRealServer).where(NetLbRealServer.id == server_id))
        await self.db.commit()
        return True

    async def get_lb_stats(self) -> Dict:
        """获取负载均衡统计"""
        result = await self.db.execute(select(func.count(NetLbVirtualService.id)))
        total_services = result.scalar()

        result = await self.db.execute(
            select(func.count(NetLbVirtualService.id)).where(NetLbVirtualService.status == 'active')
        )
        active_services = result.scalar()

        result = await self.db.execute(select(func.count(NetLbRealServer.id)))
        total_servers = result.scalar()

        result = await self.db.execute(
            select(func.count(NetLbRealServer.id)).where(NetLbRealServer.health_status == 'healthy')
        )
        healthy_servers = result.scalar()

        return {
            'total_services': total_services, 'active_services': active_services,
            'total_servers': total_servers, 'healthy_servers': healthy_servers,
            'unhealthy_servers': total_servers - healthy_servers
        }

    def _service_to_dict(self, service: NetLbVirtualService) -> Dict:
        return {
            'id': service.id, 'name': service.name, 'vip': service.vip,
            'vport': service.vport, 'protocol': service.protocol,
            'lb_method': service.lb_method, 'persistence': service.persistence,
            'health_check': json.loads(service.health_check) if service.health_check else None,
            'max_connections': service.max_connections,
            'current_connections': service.current_connections,
            'status': service.status, 'description': service.description,
        }

    def _server_to_dict(self, server: NetLbRealServer) -> Dict:
        return {
            'id': server.id, 'service_id': server.service_id, 'name': server.name,
            'ip_address': server.ip_address, 'port': server.port,
            'weight': server.weight, 'max_connections': server.max_connections,
            'current_connections': server.current_connections,
            'health_status': server.health_status,
            'last_check_time': server.last_check_time.strftime('%Y-%m-%d %H:%M:%S') if server.last_check_time else None,
            'status': server.status,
        }
