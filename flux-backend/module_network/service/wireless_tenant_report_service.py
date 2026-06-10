from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.wireless_tenant_report_entities import (
    NetWirelessAp, NetWirelessSsid, NetWirelessClient,
    NetTenant, NetTenantResource, NetReportTemplate, NetReportRecord,
    NetZtpTemplate, NetZtpRecord, NetSimulationScene, NetSimulationRun
)
from utils.page_util import PageUtil, PageResponseModel


class WirelessService:
    """无线网络服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_ap_list(self, page: int = 1, page_size: int = 10,
                          status: str = None, ap_group: str = None) -> PageResponseModel:
        """获取AP列表"""
        query = select(NetWirelessAp)
        if status:
            query = query.where(NetWirelessAp.status == status)
        if ap_group:
            query = query.where(NetWirelessAp.ap_group == ap_group)
        query = query.order_by(desc(NetWirelessAp.client_count))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_aps(self) -> List[Dict]:
        """获取所有AP"""
        result = await self.db.execute(
            select(NetWirelessAp).order_by(NetWirelessAp.name)
        )
        aps = result.scalars().all()
        return [self._ap_to_dict(ap) for ap in aps]

    async def get_ap_by_id(self, ap_id: int) -> Optional[Dict]:
        """获取AP详情"""
        result = await self.db.execute(select(NetWirelessAp).where(NetWirelessAp.id == ap_id))
        ap = result.scalars().first()
        return self._ap_to_dict(ap) if ap else None

    async def add_ap(self, ap_data: dict) -> Dict:
        """添加AP"""
        ap = NetWirelessAp(**ap_data)
        self.db.add(ap)
        await self.db.flush()
        await self.db.commit()
        return self._ap_to_dict(ap)

    async def update_ap(self, ap_id: int, ap_data: dict) -> Optional[Dict]:
        """更新AP"""
        result = await self.db.execute(select(NetWirelessAp).where(NetWirelessAp.id == ap_id))
        ap = result.scalars().first()
        if not ap:
            return None
        for key, value in ap_data.items():
            if hasattr(ap, key):
                setattr(ap, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._ap_to_dict(ap)

    async def delete_ap(self, ap_id: int) -> bool:
        """删除AP"""
        await self.db.execute(delete(NetWirelessAp).where(NetWirelessAp.id == ap_id))
        await self.db.commit()
        return True

    async def get_ssid_list(self, is_active: bool = None) -> List[Dict]:
        """获取SSID列表"""
        query = select(NetWirelessSsid)
        if is_active is not None:
            query = query.where(NetWirelessSsid.is_active == is_active)
        result = await self.db.execute(query)
        ssids = result.scalars().all()
        return [self._ssid_to_dict(s) for s in ssids]

    async def add_ssid(self, ssid_data: dict) -> Dict:
        """添加SSID"""
        ssid = NetWirelessSsid(**ssid_data)
        self.db.add(ssid)
        await self.db.flush()
        await self.db.commit()
        return self._ssid_to_dict(ssid)

    async def update_ssid(self, ssid_id: int, ssid_data: dict) -> Optional[Dict]:
        """更新SSID"""
        result = await self.db.execute(select(NetWirelessSsid).where(NetWirelessSsid.id == ssid_id))
        ssid = result.scalars().first()
        if not ssid:
            return None
        for key, value in ssid_data.items():
            if hasattr(ssid, key):
                setattr(ssid, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._ssid_to_dict(ssid)

    async def delete_ssid(self, ssid_id: int) -> bool:
        """删除SSID"""
        await self.db.execute(delete(NetWirelessSsid).where(NetWirelessSsid.id == ssid_id))
        await self.db.commit()
        return True

    async def get_client_list(self, page: int = 1, page_size: int = 10,
                              ap_id: int = None, status: str = None) -> PageResponseModel:
        """获取客户端列表"""
        query = select(NetWirelessClient)
        if ap_id:
            query = query.where(NetWirelessClient.ap_id == ap_id)
        if status:
            query = query.where(NetWirelessClient.status == status)
        query = query.order_by(desc(NetWirelessClient.last_activity))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_wireless_stats(self) -> Dict:
        """获取无线网络统计"""
        result = await self.db.execute(select(func.count(NetWirelessAp.id)))
        total_aps = result.scalar()

        result = await self.db.execute(
            select(func.count(NetWirelessAp.id)).where(NetWirelessAp.status == 'online')
        )
        online_aps = result.scalar()

        result = await self.db.execute(
            select(func.count(NetWirelessClient.id)).where(NetWirelessClient.status == 'connected')
        )
        connected_clients = result.scalar()

        result = await self.db.execute(
            select(func.sum(NetWirelessAp.client_count)).where(NetWirelessAp.status == 'online')
        )
        total_clients = result.scalar() or 0

        return {
            'total_aps': total_aps,
            'online_aps': online_aps,
            'offline_aps': total_aps - online_aps,
            'connected_clients': connected_clients,
            'total_clients': total_clients
        }

    def _ap_to_dict(self, ap: NetWirelessAp) -> Dict:
        return {
            'id': ap.id, 'name': ap.name, 'mac_address': ap.mac_address,
            'ip_address': ap.ip_address, 'model': ap.model, 'location': ap.location,
            'ap_group': ap.ap_group, 'status': ap.status, 'channel': ap.channel,
            'band': ap.band, 'client_count': ap.client_count,
            'cpu_usage': float(ap.cpu_usage) if ap.cpu_usage else None,
            'memory_usage': float(ap.memory_usage) if ap.memory_usage else None,
            'uptime': ap.uptime,
            'last_seen': ap.last_seen.strftime('%Y-%m-%d %H:%M:%S') if ap.last_seen else None,
        }

    def _ssid_to_dict(self, ssid: NetWirelessSsid) -> Dict:
        return {
            'id': ssid.id, 'name': ssid.name, 'ssid': ssid.ssid,
            'security_type': ssid.security_type, 'vlan_id': ssid.vlan_id,
            'band': ssid.band, 'max_clients': ssid.max_clients,
            'is_hidden': ssid.is_hidden, 'is_active': ssid.is_active,
        }


class TenantService:
    """租户服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_tenant_list(self, page: int = 1, page_size: int = 10,
                              status: str = None, keyword: str = None) -> PageResponseModel:
        """获取租户列表"""
        query = select(NetTenant)
        if status:
            query = query.where(NetTenant.status == status)
        if keyword:
            query = query.where(or_(
                NetTenant.name.like(f"%{keyword}%"),
                NetTenant.code.like(f"%{keyword}%")
            ))
        query = query.order_by(desc(NetTenant.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_tenants(self) -> List[Dict]:
        """获取所有租户"""
        result = await self.db.execute(
            select(NetTenant).where(NetTenant.status == 'active').order_by(NetTenant.name)
        )
        tenants = result.scalars().all()
        return [self._tenant_to_dict(t) for t in tenants]

    async def get_tenant_by_id(self, tenant_id: int) -> Optional[Dict]:
        """获取租户详情"""
        result = await self.db.execute(select(NetTenant).where(NetTenant.id == tenant_id))
        tenant = result.scalars().first()
        return self._tenant_to_dict(tenant) if tenant else None

    async def add_tenant(self, tenant_data: dict) -> Dict:
        """添加租户"""
        tenant = NetTenant(**tenant_data)
        self.db.add(tenant)
        await self.db.flush()
        await self.db.commit()
        return self._tenant_to_dict(tenant)

    async def update_tenant(self, tenant_id: int, tenant_data: dict) -> Optional[Dict]:
        """更新租户"""
        result = await self.db.execute(select(NetTenant).where(NetTenant.id == tenant_id))
        tenant = result.scalars().first()
        if not tenant:
            return None
        for key, value in tenant_data.items():
            if hasattr(tenant, key):
                setattr(tenant, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._tenant_to_dict(tenant)

    async def delete_tenant(self, tenant_id: int) -> bool:
        """删除租户"""
        await self.db.execute(delete(NetTenantResource).where(NetTenantResource.tenant_id == tenant_id))
        await self.db.execute(delete(NetTenant).where(NetTenant.id == tenant_id))
        await self.db.commit()
        return True

    async def bind_resource(self, tenant_id: int, resource_type: str, resource_id: int) -> Dict:
        """绑定资源"""
        rel = NetTenantResource(tenant_id=tenant_id, resource_type=resource_type, resource_id=resource_id)
        self.db.add(rel)
        await self.db.flush()
        await self.db.commit()
        return {'tenant_id': tenant_id, 'resource_type': resource_type, 'resource_id': resource_id}

    async def get_tenant_resources(self, tenant_id: int, resource_type: str = None) -> List[Dict]:
        """获取租户资源"""
        query = select(NetTenantResource).where(NetTenantResource.tenant_id == tenant_id)
        if resource_type:
            query = query.where(NetTenantResource.resource_type == resource_type)
        result = await self.db.execute(query)
        resources = result.scalars().all()
        return [{'id': r.id, 'resource_type': r.resource_type, 'resource_id': r.resource_id} for r in resources]

    def _tenant_to_dict(self, tenant: NetTenant) -> Dict:
        return {
            'id': tenant.id, 'name': tenant.name, 'code': tenant.code,
            'contact_person': tenant.contact_person, 'contact_phone': tenant.contact_phone,
            'contact_email': tenant.contact_email, 'address': tenant.address,
            'max_devices': tenant.max_devices, 'max_users': tenant.max_users,
            'vlan_range': tenant.vlan_range, 'ip_range': tenant.ip_range,
            'status': tenant.status,
            'expire_date': tenant.expire_date.strftime('%Y-%m-%d') if tenant.expire_date else None,
            'description': tenant.description,
        }


class ReportService:
    """报表服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                report_type: str = None) -> PageResponseModel:
        """获取报表模板列表"""
        query = select(NetReportTemplate)
        if report_type:
            query = query.where(NetReportTemplate.report_type == report_type)
        query = query.order_by(desc(NetReportTemplate.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self) -> List[Dict]:
        """获取所有模板"""
        result = await self.db.execute(select(NetReportTemplate).order_by(NetReportTemplate.name))
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetReportTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(select(NetReportTemplate).where(NetReportTemplate.id == template_id))
        template = result.scalars().first()
        if not template:
            return None
        for key, value in template_data.items():
            if hasattr(template, key):
                setattr(template, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def delete_template(self, template_id: int) -> bool:
        """删除模板"""
        await self.db.execute(delete(NetReportTemplate).where(NetReportTemplate.id == template_id))
        await self.db.commit()
        return True

    async def generate_report(self, template_id: int, create_by: str = None) -> Dict:
        """生成报表"""
        result = await self.db.execute(select(NetReportTemplate).where(NetReportTemplate.id == template_id))
        template = result.scalars().first()
        if not template:
            raise ValueError("模板不存在")

        record = NetReportRecord(
            template_id=template_id,
            report_name=f"{template.name} - {datetime.now().strftime('%Y%m%d%H%M%S')}",
            report_type=template.report_type,
            file_format='pdf',
            status='completed',
            create_by=create_by
        )
        self.db.add(record)
        await self.db.flush()
        await self.db.commit()
        return self._record_to_dict(record)

    async def get_record_list(self, page: int = 1, page_size: int = 10,
                              report_type: str = None) -> PageResponseModel:
        """获取报表记录"""
        query = select(NetReportRecord)
        if report_type:
            query = query.where(NetReportRecord.report_type == report_type)
        query = query.order_by(desc(NetReportRecord.generate_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _template_to_dict(self, template: NetReportTemplate) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'report_type': template.report_type,
            'data_source': template.data_source,
            'columns': json.loads(template.columns) if template.columns else [],
            'chart_type': template.chart_type,
            'is_scheduled': template.is_scheduled,
            'schedule_cron': template.schedule_cron,
        }

    def _record_to_dict(self, record: NetReportRecord) -> Dict:
        return {
            'id': record.id, 'template_id': record.template_id,
            'report_name': record.report_name, 'report_type': record.report_type,
            'file_format': record.file_format, 'status': record.status,
            'generate_time': record.generate_time.strftime('%Y-%m-%d %H:%M:%S') if record.generate_time else None,
            'download_count': record.download_count,
        }


class ZtpService:
    """零配置服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                device_type: str = None, vendor: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(NetZtpTemplate)
        if device_type:
            query = query.where(NetZtpTemplate.device_type == device_type)
        if vendor:
            query = query.where(NetZtpTemplate.vendor == vendor)
        query = query.order_by(desc(NetZtpTemplate.priority))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self) -> List[Dict]:
        """获取所有模板"""
        result = await self.db.execute(
            select(NetZtpTemplate).where(NetZtpTemplate.is_active == True)
            .order_by(desc(NetZtpTemplate.priority))
        )
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetZtpTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(select(NetZtpTemplate).where(NetZtpTemplate.id == template_id))
        template = result.scalars().first()
        if not template:
            return None
        for key, value in template_data.items():
            if hasattr(template, key):
                setattr(template, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def delete_template(self, template_id: int) -> bool:
        """删除模板"""
        await self.db.execute(delete(NetZtpTemplate).where(NetZtpTemplate.id == template_id))
        await self.db.commit()
        return True

    async def get_record_list(self, page: int = 1, page_size: int = 10,
                              status: str = None) -> PageResponseModel:
        """获取记录列表"""
        query = select(NetZtpRecord)
        if status:
            query = query.where(NetZtpRecord.status == status)
        query = query.order_by(desc(NetZtpRecord.discover_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_record(self, record_data: dict) -> Dict:
        """添加记录"""
        record = NetZtpRecord(**record_data)
        self.db.add(record)
        await self.db.flush()
        await self.db.commit()
        return self._record_to_dict(record)

    def _template_to_dict(self, template: NetZtpTemplate) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'device_type': template.device_type,
            'vendor': template.vendor, 'model': template.model,
            'match_rules': json.loads(template.match_rules) if template.match_rules else None,
            'config_template': template.config_template,
            'priority': template.priority, 'is_active': template.is_active,
        }

    def _record_to_dict(self, record: NetZtpRecord) -> Dict:
        return {
            'id': record.id, 'device_mac': record.device_mac, 'device_ip': record.device_ip,
            'device_model': record.device_model, 'template_id': record.template_id,
            'status': record.status, 'config_content': record.config_content,
            'error_msg': record.error_msg,
            'discover_time': record.discover_time.strftime('%Y-%m-%d %H:%M:%S') if record.discover_time else None,
            'complete_time': record.complete_time.strftime('%Y-%m-%d %H:%M:%S') if record.complete_time else None,
        }


class SimulationService:
    """网络仿真服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_scene_list(self, page: int = 1, page_size: int = 10,
                             status: str = None) -> PageResponseModel:
        """获取场景列表"""
        query = select(NetSimulationScene)
        if status:
            query = query.where(NetSimulationScene.status == status)
        query = query.order_by(desc(NetSimulationScene.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_scenes(self) -> List[Dict]:
        """获取所有场景"""
        result = await self.db.execute(select(NetSimulationScene).order_by(NetSimulationScene.name))
        scenes = result.scalars().all()
        return [self._scene_to_dict(s) for s in scenes]

    async def get_scene_by_id(self, scene_id: int) -> Optional[Dict]:
        """获取场景详情"""
        result = await self.db.execute(select(NetSimulationScene).where(NetSimulationScene.id == scene_id))
        scene = result.scalars().first()
        return self._scene_to_dict(scene) if scene else None

    async def add_scene(self, scene_data: dict) -> Dict:
        """添加场景"""
        scene = NetSimulationScene(**scene_data)
        self.db.add(scene)
        await self.db.flush()
        await self.db.commit()
        return self._scene_to_dict(scene)

    async def update_scene(self, scene_id: int, scene_data: dict) -> Optional[Dict]:
        """更新场景"""
        result = await self.db.execute(select(NetSimulationScene).where(NetSimulationScene.id == scene_id))
        scene = result.scalars().first()
        if not scene:
            return None
        for key, value in scene_data.items():
            if hasattr(scene, key):
                setattr(scene, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._scene_to_dict(scene)

    async def delete_scene(self, scene_id: int) -> bool:
        """删除场景"""
        await self.db.execute(delete(NetSimulationRun).where(NetSimulationRun.scene_id == scene_id))
        await self.db.execute(delete(NetSimulationScene).where(NetSimulationScene.id == scene_id))
        await self.db.commit()
        return True

    async def start_simulation(self, scene_id: int, execute_by: str = None) -> Dict:
        """开始仿真"""
        run = NetSimulationRun(scene_id=scene_id, execute_by=execute_by)
        self.db.add(run)
        await self.db.flush()
        await self.db.commit()
        return self._run_to_dict(run)

    async def get_run_list(self, scene_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetSimulationRun)
        if scene_id:
            query = query.where(NetSimulationRun.scene_id == scene_id)
        query = query.order_by(desc(NetSimulationRun.start_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _scene_to_dict(self, scene: NetSimulationScene) -> Dict:
        return {
            'id': scene.id, 'name': scene.name, 'description': scene.description,
            'topology_data': json.loads(scene.topology_data) if scene.topology_data else None,
            'device_configs': json.loads(scene.device_configs) if scene.device_configs else None,
            'test_cases': json.loads(scene.test_cases) if scene.test_cases else None,
            'status': scene.status,
        }

    def _run_to_dict(self, run: NetSimulationRun) -> Dict:
        return {
            'id': run.id, 'scene_id': run.scene_id, 'status': run.status,
            'start_time': run.start_time.strftime('%Y-%m-%d %H:%M:%S') if run.start_time else None,
            'end_time': run.end_time.strftime('%Y-%m-%d %H:%M:%S') if run.end_time else None,
            'duration': run.duration,
            'result_data': json.loads(run.result_data) if run.result_data else None,
            'execute_by': run.execute_by,
        }
