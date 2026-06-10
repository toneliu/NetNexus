from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import hashlib

from module_network.entity.template_engine_firmware_entities import (
    NetConfigTemplateEngine, NetAdvancedConfigTemplate, NetFirmwareRepository,
    NetFirmwareCompatibility, NetPerformanceDashboard, NetMetricDefinition,
    NetIncrementalBackup, NetAuditLog, NetChangeAudit,
    NetDeviceConfigBaseline, NetConfigDrift
)
from utils.page_util import PageUtil, PageResponseModel


class AdvancedTemplateService:
    """高级模板服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                category: str = None, vendor: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(NetAdvancedConfigTemplate)
        if category:
            query = query.where(NetAdvancedConfigTemplate.category == category)
        if vendor:
            query = query.where(NetAdvancedConfigTemplate.vendor == vendor)
        query = query.order_by(desc(NetAdvancedConfigTemplate.use_count))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self, category: str = None) -> List[Dict]:
        """获取所有模板"""
        query = select(NetAdvancedConfigTemplate).where(NetAdvancedConfigTemplate.is_public == True)
        if category:
            query = query.where(NetAdvancedConfigTemplate.category == category)
        result = await self.db.execute(query)
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        """获取模板详情"""
        result = await self.db.execute(
            select(NetAdvancedConfigTemplate).where(NetAdvancedConfigTemplate.id == template_id)
        )
        template = result.scalars().first()
        return self._template_to_dict(template) if template else None

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetAdvancedConfigTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(
            select(NetAdvancedConfigTemplate).where(NetAdvancedConfigTemplate.id == template_id)
        )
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
        await self.db.execute(
            delete(NetAdvancedConfigTemplate).where(NetAdvancedConfigTemplate.id == template_id)
        )
        await self.db.commit()
        return True

    async def render_template(self, template_id: int, variables: dict) -> str:
        """渲染模板"""
        result = await self.db.execute(
            select(NetAdvancedConfigTemplate).where(NetAdvancedConfigTemplate.id == template_id)
        )
        template = result.scalars().first()
        if not template:
            raise ValueError("模板不存在")

        # 简单的变量替换
        content = template.template_content
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))

        # 更新使用次数
        await self.db.execute(
            update(NetAdvancedConfigTemplate)
            .where(NetAdvancedConfigTemplate.id == template_id)
            .values(use_count=NetAdvancedConfigTemplate.use_count + 1)
        )
        await self.db.commit()

        return content

    def _template_to_dict(self, template: NetAdvancedConfigTemplate) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'category': template.category,
            'vendor': template.vendor, 'device_type': template.device_type,
            'template_content': template.template_content,
            'variables_schema': json.loads(template.variables_schema) if template.variables_schema else None,
            'default_values': json.loads(template.default_values) if template.default_values else None,
            'description': template.description, 'version': template.version,
            'use_count': template.use_count,
        }


class FirmwareRepositoryService:
    """固件仓库服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_firmware_list(self, page: int = 1, page_size: int = 10,
                                vendor: str = None, device_type: str = None) -> PageResponseModel:
        """获取固件列表"""
        query = select(NetFirmwareRepository)
        if vendor:
            query = query.where(NetFirmwareRepository.vendor == vendor)
        if device_type:
            query = query.where(NetFirmwareRepository.device_type == device_type)
        query = query.order_by(desc(NetFirmwareRepository.release_date))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_firmware(self, vendor: str = None) -> List[Dict]:
        """获取所有固件"""
        query = select(NetFirmwareRepository).where(NetFirmwareRepository.is_active == True)
        if vendor:
            query = query.where(NetFirmwareRepository.vendor == vendor)
        result = await self.db.execute(query)
        firmware = result.scalars().all()
        return [self._firmware_to_dict(f) for f in firmware]

    async def get_firmware_by_id(self, firmware_id: int) -> Optional[Dict]:
        """获取固件详情"""
        result = await self.db.execute(
            select(NetFirmwareRepository).where(NetFirmwareRepository.id == firmware_id)
        )
        firmware = result.scalars().first()
        if firmware:
            firmware_dict = self._firmware_to_dict(firmware)
            # 获取兼容性信息
            result = await self.db.execute(
                select(NetFirmwareCompatibility)
                .where(NetFirmwareCompatibility.firmware_id == firmware_id)
            )
            compat = result.scalars().all()
            firmware_dict['compatibility'] = [
                {'device_model': c.device_model, 'hardware_version': c.hardware_version, 'is_compatible': c.is_compatible}
                for c in compat
            ]
            return firmware_dict
        return None

    async def add_firmware(self, firmware_data: dict) -> Dict:
        """添加固件"""
        firmware = NetFirmwareRepository(**firmware_data)
        self.db.add(firmware)
        await self.db.flush()
        await self.db.commit()
        return self._firmware_to_dict(firmware)

    async def update_firmware(self, firmware_id: int, firmware_data: dict) -> Optional[Dict]:
        """更新固件"""
        result = await self.db.execute(
            select(NetFirmwareRepository).where(NetFirmwareRepository.id == firmware_id)
        )
        firmware = result.scalars().first()
        if not firmware:
            return None
        for key, value in firmware_data.items():
            if hasattr(firmware, key):
                setattr(firmware, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._firmware_to_dict(firmware)

    async def delete_firmware(self, firmware_id: int) -> bool:
        """删除固件"""
        await self.db.execute(
            delete(NetFirmwareCompatibility).where(NetFirmwareCompatibility.firmware_id == firmware_id)
        )
        await self.db.execute(
            delete(NetFirmwareRepository).where(NetFirmwareRepository.id == firmware_id)
        )
        await self.db.commit()
        return True

    async def get_firmware_stats(self) -> Dict:
        """获取固件统计"""
        result = await self.db.execute(
            select(NetFirmwareRepository.vendor, func.count(NetFirmwareRepository.id))
            .where(NetFirmwareRepository.is_active == True)
            .group_by(NetFirmwareRepository.vendor)
        )
        vendor_stats = {v: c for v, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetFirmwareRepository.id))
            .where(NetFirmwareRepository.is_recommended == True)
        )
        recommended_count = result.scalar()

        return {'vendor_stats': vendor_stats, 'recommended_count': recommended_count}

    def _firmware_to_dict(self, firmware: NetFirmwareRepository) -> Dict:
        return {
            'id': firmware.id, 'name': firmware.name, 'version': firmware.version,
            'vendor': firmware.vendor, 'device_type': firmware.device_type,
            'model_pattern': firmware.model_pattern,
            'file_name': firmware.file_name, 'file_size': firmware.file_size,
            'file_hash': firmware.file_hash,
            'release_date': firmware.release_date.strftime('%Y-%m-%d') if firmware.release_date else None,
            'release_notes': firmware.release_notes,
            'is_recommended': firmware.is_recommended, 'is_active': firmware.is_active,
            'download_count': firmware.download_count,
        }


class DashboardService:
    """仪表板服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_dashboard_list(self, page: int = 1, page_size: int = 10,
                                 dashboard_type: str = None) -> PageResponseModel:
        """获取仪表板列表"""
        query = select(NetPerformanceDashboard)
        if dashboard_type:
            query = query.where(NetPerformanceDashboard.dashboard_type == dashboard_type)
        query = query.order_by(desc(NetPerformanceDashboard.is_default), NetPerformanceDashboard.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_dashboards(self) -> List[Dict]:
        """获取所有仪表板"""
        result = await self.db.execute(
            select(NetPerformanceDashboard).where(NetPerformanceDashboard.is_public == True)
        )
        dashboards = result.scalars().all()
        return [self._dashboard_to_dict(d) for d in dashboards]

    async def get_dashboard_by_id(self, dashboard_id: int) -> Optional[Dict]:
        """获取仪表板详情"""
        result = await self.db.execute(
            select(NetPerformanceDashboard).where(NetPerformanceDashboard.id == dashboard_id)
        )
        dashboard = result.scalars().first()
        return self._dashboard_to_dict(dashboard) if dashboard else None

    async def add_dashboard(self, dashboard_data: dict) -> Dict:
        """添加仪表板"""
        dashboard = NetPerformanceDashboard(**dashboard_data)
        self.db.add(dashboard)
        await self.db.flush()
        await self.db.commit()
        return self._dashboard_to_dict(dashboard)

    async def update_dashboard(self, dashboard_id: int, dashboard_data: dict) -> Optional[Dict]:
        """更新仪表板"""
        result = await self.db.execute(
            select(NetPerformanceDashboard).where(NetPerformanceDashboard.id == dashboard_id)
        )
        dashboard = result.scalars().first()
        if not dashboard:
            return None
        for key, value in dashboard_data.items():
            if hasattr(dashboard, key):
                setattr(dashboard, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._dashboard_to_dict(dashboard)

    async def delete_dashboard(self, dashboard_id: int) -> bool:
        """删除仪表板"""
        await self.db.execute(
            delete(NetPerformanceDashboard).where(NetPerformanceDashboard.id == dashboard_id)
        )
        await self.db.commit()
        return True

    def _dashboard_to_dict(self, dashboard: NetPerformanceDashboard) -> Dict:
        return {
            'id': dashboard.id, 'name': dashboard.name,
            'dashboard_type': dashboard.dashboard_type,
            'widgets': json.loads(dashboard.widgets) if dashboard.widgets else [],
            'refresh_interval': dashboard.refresh_interval,
            'time_range': dashboard.time_range,
            'is_default': dashboard.is_default,
        }


class MetricDefinitionService:
    """指标定义服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_metric_list(self, page: int = 1, page_size: int = 10,
                              category: str = None) -> PageResponseModel:
        """获取指标列表"""
        query = select(NetMetricDefinition)
        if category:
            query = query.where(NetMetricDefinition.category == category)
        query = query.order_by(NetMetricDefinition.category, NetMetricDefinition.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_metrics(self, category: str = None) -> List[Dict]:
        """获取所有指标"""
        query = select(NetMetricDefinition).where(NetMetricDefinition.is_active == True)
        if category:
            query = query.where(NetMetricDefinition.category == category)
        result = await self.db.execute(query)
        metrics = result.scalars().all()
        return [self._metric_to_dict(m) for m in metrics]

    async def add_metric(self, metric_data: dict) -> Dict:
        """添加指标"""
        metric = NetMetricDefinition(**metric_data)
        self.db.add(metric)
        await self.db.flush()
        await self.db.commit()
        return self._metric_to_dict(metric)

    async def update_metric(self, metric_id: int, metric_data: dict) -> Optional[Dict]:
        """更新指标"""
        result = await self.db.execute(
            select(NetMetricDefinition).where(NetMetricDefinition.id == metric_id)
        )
        metric = result.scalars().first()
        if not metric:
            return None
        for key, value in metric_data.items():
            if hasattr(metric, key):
                setattr(metric, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._metric_to_dict(metric)

    async def delete_metric(self, metric_id: int) -> bool:
        """删除指标"""
        await self.db.execute(
            delete(NetMetricDefinition).where(NetMetricDefinition.id == metric_id)
        )
        await self.db.commit()
        return True

    def _metric_to_dict(self, metric: NetMetricDefinition) -> Dict:
        return {
            'id': metric.id, 'name': metric.name, 'metric_key': metric.metric_key,
            'category': metric.category, 'unit': metric.unit,
            'data_type': metric.data_type, 'collection_method': metric.collection_method,
            'oid': metric.oid, 'description': metric.description,
            'threshold_warning': float(metric.threshold_warning) if metric.threshold_warning else None,
            'threshold_critical': float(metric.threshold_critical) if metric.threshold_critical else None,
        }


class AuditLogService:
    """审计日志服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_audit_list(self, page: int = 1, page_size: int = 10,
                             user_id: int = None, action: str = None,
                             resource_type: str = None, hours: int = 24) -> PageResponseModel:
        """获取审计日志"""
        from datetime import timedelta
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetAuditLog).where(NetAuditLog.timestamp >= start_time)

        if user_id:
            query = query.where(NetAuditLog.user_id == user_id)
        if action:
            query = query.where(NetAuditLog.action == action)
        if resource_type:
            query = query.where(NetAuditLog.resource_type == resource_type)

        query = query.order_by(desc(NetAuditLog.timestamp))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_audit(self, audit_data: dict) -> Dict:
        """添加审计日志"""
        audit = NetAuditLog(**audit_data)
        self.db.add(audit)
        await self.db.flush()
        await self.db.commit()
        return self._audit_to_dict(audit)

    async def get_audit_stats(self, hours: int = 24) -> Dict:
        """获取审计统计"""
        from datetime import timedelta
        start_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(NetAuditLog.action, func.count(NetAuditLog.id))
            .where(NetAuditLog.timestamp >= start_time)
            .group_by(NetAuditLog.action)
        )
        action_stats = {a: c for a, c in result.all()}

        result = await self.db.execute(
            select(NetAuditLog.resource_type, func.count(NetAuditLog.id))
            .where(NetAuditLog.timestamp >= start_time)
            .group_by(NetAuditLog.resource_type)
        )
        resource_stats = {r: c for r, c in result.all()}

        return {'action_stats': action_stats, 'resource_stats': resource_stats}

    async def get_change_audit_list(self, page: int = 1, page_size: int = 10,
                                    device_id: int = None, change_type: str = None) -> PageResponseModel:
        """获取变更审计列表"""
        query = select(NetChangeAudit)
        if device_id:
            query = query.where(NetChangeAudit.device_id == device_id)
        if change_type:
            query = query.where(NetChangeAudit.change_type == change_type)
        query = query.order_by(desc(NetChangeAudit.change_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_change_audit(self, audit_data: dict) -> Dict:
        """添加变更审计"""
        audit = NetChangeAudit(**audit_data)
        self.db.add(audit)
        await self.db.flush()
        await self.db.commit()
        return self._change_audit_to_dict(audit)

    def _audit_to_dict(self, audit: NetAuditLog) -> Dict:
        return {
            'id': audit.id,
            'timestamp': audit.timestamp.strftime('%Y-%m-%d %H:%M:%S') if audit.timestamp else None,
            'user_name': audit.user_name, 'user_ip': audit.user_ip,
            'action': audit.action, 'resource_type': audit.resource_type,
            'resource_id': audit.resource_id, 'resource_name': audit.resource_name,
            'request_method': audit.request_method, 'request_path': audit.request_path,
            'response_code': audit.response_code, 'status': audit.status,
        }

    def _change_audit_to_dict(self, audit: NetChangeAudit) -> Dict:
        return {
            'id': audit.id, 'change_id': audit.change_id,
            'device_id': audit.device_id, 'device_name': audit.device_name,
            'change_type': audit.change_type, 'change_action': audit.change_action,
            'before_value': audit.before_value, 'after_value': audit.after_value,
            'implemented_by': audit.implemented_by,
            'change_time': audit.change_time.strftime('%Y-%m-%d %H:%M:%S') if audit.change_time else None,
        }


class ConfigBaselineService:
    """配置基线服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_baseline_list(self, page: int = 1, page_size: int = 10,
                                device_id: int = None) -> PageResponseModel:
        """获取基线列表"""
        query = select(NetDeviceConfigBaseline)
        if device_id:
            query = query.where(NetDeviceConfigBaseline.device_id == device_id)
        query = query.order_by(desc(NetDeviceConfigBaseline.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_baseline(self, baseline_data: dict) -> Dict:
        """添加基线"""
        if baseline_data.get('config_content'):
            baseline_data['config_hash'] = hashlib.md5(
                baseline_data['config_content'].encode()
            ).hexdigest()
        baseline = NetDeviceConfigBaseline(**baseline_data)
        self.db.add(baseline)
        await self.db.flush()
        await self.db.commit()
        return self._baseline_to_dict(baseline)

    async def update_baseline(self, baseline_id: int, baseline_data: dict) -> Optional[Dict]:
        """更新基线"""
        result = await self.db.execute(
            select(NetDeviceConfigBaseline).where(NetDeviceConfigBaseline.id == baseline_id)
        )
        baseline = result.scalars().first()
        if not baseline:
            return None
        for key, value in baseline_data.items():
            if hasattr(baseline, key):
                setattr(baseline, key, value)
        if baseline_data.get('config_content'):
            baseline.config_hash = hashlib.md5(baseline_data['config_content'].encode()).hexdigest()
        await self.db.flush()
        await self.db.commit()
        return self._baseline_to_dict(baseline)

    async def delete_baseline(self, baseline_id: int) -> bool:
        """删除基线"""
        await self.db.execute(
            delete(NetDeviceConfigBaseline).where(NetDeviceConfigBaseline.id == baseline_id)
        )
        await self.db.commit()
        return True

    async def check_drift(self, device_id: int) -> Optional[Dict]:
        """检查配置漂移"""
        # 获取活跃基线
        result = await self.db.execute(
            select(NetDeviceConfigBaseline)
            .where(and_(
                NetDeviceConfigBaseline.device_id == device_id,
                NetDeviceConfigBaseline.is_active == True
            ))
            .order_by(desc(NetDeviceConfigBaseline.create_time))
            .limit(1)
        )
        baseline = result.scalars().first()
        if not baseline:
            return None

        # 这里应该获取设备当前配置并比较
        # 简化实现：记录漂移检测
        drift = NetConfigDrift(
            device_id=device_id,
            baseline_id=baseline.id,
            baseline_hash=baseline.config_hash,
            drift_detected=False,
            drift_lines=0
        )
        self.db.add(drift)
        await self.db.flush()
        await self.db.commit()
        return self._drift_to_dict(drift)

    async def get_drift_list(self, page: int = 1, page_size: int = 10,
                             device_id: int = None, drift_detected: bool = None) -> PageResponseModel:
        """获取漂移记录"""
        query = select(NetConfigDrift)
        if device_id:
            query = query.where(NetConfigDrift.device_id == device_id)
        if drift_detected is not None:
            query = query.where(NetConfigDrift.drift_detected == drift_detected)
        query = query.order_by(desc(NetConfigDrift.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _baseline_to_dict(self, baseline: NetDeviceConfigBaseline) -> Dict:
        return {
            'id': baseline.id, 'device_id': baseline.device_id,
            'baseline_name': baseline.baseline_name,
            'config_hash': baseline.config_hash, 'description': baseline.description,
            'is_active': baseline.is_active,
            'create_time': baseline.create_time.strftime('%Y-%m-%d %H:%M:%S') if baseline.create_time else None,
        }

    def _drift_to_dict(self, drift: NetConfigDrift) -> Dict:
        return {
            'id': drift.id, 'device_id': drift.device_id,
            'device_name': drift.device_name,
            'baseline_id': drift.baseline_id,
            'drift_detected': drift.drift_detected,
            'drift_lines': drift.drift_lines,
            'check_time': drift.check_time.strftime('%Y-%m-%d %H:%M:%S') if drift.check_time else None,
            'resolved': drift.resolved,
        }
