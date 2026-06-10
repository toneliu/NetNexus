from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.device_lifecycle_compliance_entities import (
    NetDeviceLifecycle, NetLifecycleEvent, NetConfigCompliancePolicy, NetConfigComplianceResult,
    NetDeviceMonitorConfig, NetDeviceMonitorData, NetPerformanceRecommendation,
    NetVendorAdapter, NetChangeWindow, NetMaintenanceCalendar
)
from utils.page_util import PageUtil, PageResponseModel


class DeviceLifecycleService:
    """设备生命周期服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_lifecycle_list(self, page: int = 1, page_size: int = 10,
                                 lifecycle_stage: str = None, keyword: str = None) -> PageResponseModel:
        """获取生命周期列表"""
        query = select(NetDeviceLifecycle)
        if lifecycle_stage:
            query = query.where(NetDeviceLifecycle.lifecycle_stage == lifecycle_stage)
        if keyword:
            query = query.where(or_(
                NetDeviceLifecycle.device_name.like(f"%{keyword}%"),
                NetDeviceLifecycle.asset_code.like(f"%{keyword}%"),
                NetDeviceLifecycle.serial_number.like(f"%{keyword}%")
            ))
        query = query.order_by(desc(NetDeviceLifecycle.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_lifecycle_by_id(self, lifecycle_id: int) -> Optional[Dict]:
        """获取生命周期详情"""
        result = await self.db.execute(select(NetDeviceLifecycle).where(NetDeviceLifecycle.id == lifecycle_id))
        lifecycle = result.scalars().first()
        if not lifecycle:
            return None

        lifecycle_dict = self._lifecycle_to_dict(lifecycle)

        # 获取事件历史
        result = await self.db.execute(
            select(NetLifecycleEvent).where(NetLifecycleEvent.lifecycle_id == lifecycle_id)
            .order_by(desc(NetLifecycleEvent.event_time))
        )
        events = result.scalars().all()
        lifecycle_dict['events'] = [self._event_to_dict(e) for e in events]

        return lifecycle_dict

    async def add_lifecycle(self, lifecycle_data: dict) -> Dict:
        """添加生命周期"""
        lifecycle = NetDeviceLifecycle(**lifecycle_data)
        self.db.add(lifecycle)
        await self.db.flush()
        await self.db.commit()
        return self._lifecycle_to_dict(lifecycle)

    async def update_lifecycle(self, lifecycle_id: int, lifecycle_data: dict) -> Optional[Dict]:
        """更新生命周期"""
        result = await self.db.execute(select(NetDeviceLifecycle).where(NetDeviceLifecycle.id == lifecycle_id))
        lifecycle = result.scalars().first()
        if not lifecycle:
            return None

        # 记录变更事件
        for key, value in lifecycle_data.items():
            old_value = getattr(lifecycle, key, None)
            if old_value != value:
                event = NetLifecycleEvent(
                    lifecycle_id=lifecycle_id,
                    event_type=f'{key}_change',
                    old_value=str(old_value),
                    new_value=str(value),
                    operator='管理员'
                )
                self.db.add(event)
                setattr(lifecycle, key, value)

        await self.db.flush()
        await self.db.commit()
        return self._lifecycle_to_dict(lifecycle)

    async def delete_lifecycle(self, lifecycle_id: int) -> bool:
        """删除生命周期"""
        await self.db.execute(delete(NetLifecycleEvent).where(NetLifecycleEvent.lifecycle_id == lifecycle_id))
        await self.db.execute(delete(NetDeviceLifecycle).where(NetDeviceLifecycle.id == lifecycle_id))
        await self.db.commit()
        return True

    async def get_lifecycle_stats(self) -> Dict:
        """获取生命周期统计"""
        result = await self.db.execute(
            select(NetDeviceLifecycle.lifecycle_stage, func.count(NetDeviceLifecycle.id))
            .group_by(NetDeviceLifecycle.lifecycle_stage)
        )
        stage_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(select(func.sum(NetDeviceLifecycle.cost)))
        total_cost = result.scalar() or 0

        result = await self.db.execute(select(func.sum(NetDeviceLifecycle.current_value)))
        total_value = result.scalar() or 0

        return {
            'stage_stats': stage_stats,
            'total_cost': float(total_cost),
            'total_value': float(total_value)
        }

    def _lifecycle_to_dict(self, lifecycle: NetDeviceLifecycle) -> Dict:
        return {
            'id': lifecycle.id, 'device_id': lifecycle.device_id,
            'device_name': lifecycle.device_name, 'asset_code': lifecycle.asset_code,
            'serial_number': lifecycle.serial_number,
            'lifecycle_stage': lifecycle.lifecycle_stage,
            'purchase_date': lifecycle.purchase_date.strftime('%Y-%m-%d') if lifecycle.purchase_date else None,
            'deployment_date': lifecycle.deployment_date.strftime('%Y-%m-%d') if lifecycle.deployment_date else None,
            'warranty_end_date': lifecycle.warranty_end_date.strftime('%Y-%m-%d') if lifecycle.warranty_end_date else None,
            'vendor': lifecycle.vendor, 'model': lifecycle.model,
            'cost': float(lifecycle.cost) if lifecycle.cost else None,
            'current_value': float(lifecycle.current_value) if lifecycle.current_value else None,
            'depreciation_rate': float(lifecycle.depreciation_rate) if lifecycle.depreciation_rate else None,
        }

    def _event_to_dict(self, event: NetLifecycleEvent) -> Dict:
        return {
            'id': event.id, 'lifecycle_id': event.lifecycle_id,
            'event_type': event.event_type, 'old_value': event.old_value,
            'new_value': event.new_value, 'operator': event.operator,
            'event_time': event.event_time.strftime('%Y-%m-%d %H:%M:%S') if event.event_time else None,
        }


class ConfigComplianceService:
    """配置合规服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              vendor: str = None, config_section: str = None) -> PageResponseModel:
        """获取合规策略列表"""
        query = select(NetConfigCompliancePolicy)
        if vendor:
            query = query.where(NetConfigCompliancePolicy.vendor == vendor)
        if config_section:
            query = query.where(NetConfigCompliancePolicy.config_section == config_section)
        query = query.order_by(NetConfigCompliancePolicy.vendor, NetConfigCompliancePolicy.config_section)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self, vendor: str = None) -> List[Dict]:
        """获取所有策略"""
        query = select(NetConfigCompliancePolicy).where(NetConfigCompliancePolicy.is_active == True)
        if vendor:
            query = query.where(NetConfigCompliancePolicy.vendor == vendor)
        result = await self.db.execute(query)
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加策略"""
        policy = NetConfigCompliancePolicy(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetConfigCompliancePolicy).where(NetConfigCompliancePolicy.id == policy_id))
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
        await self.db.execute(delete(NetConfigCompliancePolicy).where(NetConfigCompliancePolicy.id == policy_id))
        await self.db.commit()
        return True

    async def get_result_list(self, page: int = 1, page_size: int = 10,
                              device_id: int = None, check_result: str = None) -> PageResponseModel:
        """获取检查结果列表"""
        query = select(NetConfigComplianceResult)
        if device_id:
            query = query.where(NetConfigComplianceResult.device_id == device_id)
        if check_result:
            query = query.where(NetConfigComplianceResult.check_result == check_result)
        query = query.order_by(desc(NetConfigComplianceResult.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_result(self, result_data: dict) -> Dict:
        """添加检查结果"""
        result = NetConfigComplianceResult(**result_data)
        self.db.add(result)
        await self.db.flush()
        await self.db.commit()
        return self._result_to_dict(result)

    async def get_compliance_stats(self) -> Dict:
        """获取合规统计"""
        result = await self.db.execute(
            select(NetConfigComplianceResult.check_result, func.count(NetConfigComplianceResult.id))
            .group_by(NetConfigComplianceResult.check_result)
        )
        result_stats = {r: c for r, c in result.all()}

        result = await self.db.execute(
            select(NetConfigCompliancePolicy.vendor, func.count(NetConfigCompliancePolicy.id))
            .where(NetConfigCompliancePolicy.is_active == True)
            .group_by(NetConfigCompliancePolicy.vendor)
        )
        vendor_stats = {v: c for v, c in result.all()}

        return {'result_stats': result_stats, 'vendor_stats': vendor_stats}

    def _policy_to_dict(self, policy: NetConfigCompliancePolicy) -> Dict:
        return {
            'id': policy.id, 'name': policy.name, 'vendor': policy.vendor,
            'device_type': policy.device_type, 'config_section': policy.config_section,
            'rule_name': policy.rule_name, 'rule_type': policy.rule_type,
            'match_pattern': policy.match_pattern, 'severity': policy.severity,
            'auto_fix': policy.auto_fix, 'is_active': policy.is_active,
        }

    def _result_to_dict(self, result: NetConfigComplianceResult) -> Dict:
        return {
            'id': result.id, 'device_id': result.device_id,
            'device_name': result.device_name, 'policy_id': result.policy_id,
            'policy_name': result.policy_name, 'check_result': result.check_result,
            'actual_value': result.actual_value, 'expected_value': result.expected_value,
            'auto_fixed': result.auto_fixed,
            'check_time': result.check_time.strftime('%Y-%m-%d %H:%M:%S') if result.check_time else None,
        }


class DeviceMonitorService:
    """设备监控服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_config_list(self, page: int = 1, page_size: int = 10,
                              device_id: int = None, monitor_type: str = None) -> PageResponseModel:
        """获取监控配置列表"""
        query = select(NetDeviceMonitorConfig)
        if device_id:
            query = query.where(NetDeviceMonitorConfig.device_id == device_id)
        if monitor_type:
            query = query.where(NetDeviceMonitorConfig.monitor_type == monitor_type)
        query = query.order_by(NetDeviceMonitorConfig.monitor_type)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_configs(self) -> List[Dict]:
        """获取所有配置"""
        result = await self.db.execute(
            select(NetDeviceMonitorConfig).where(NetDeviceMonitorConfig.is_active == True)
        )
        configs = result.scalars().all()
        return [self._config_to_dict(c) for c in configs]

    async def add_config(self, config_data: dict) -> Dict:
        """添加配置"""
        config = NetDeviceMonitorConfig(**config_data)
        self.db.add(config)
        await self.db.flush()
        await self.db.commit()
        return self._config_to_dict(config)

    async def update_config(self, config_id: int, config_data: dict) -> Optional[Dict]:
        """更新配置"""
        result = await self.db.execute(select(NetDeviceMonitorConfig).where(NetDeviceMonitorConfig.id == config_id))
        config = result.scalars().first()
        if not config:
            return None
        for key, value in config_data.items():
            if hasattr(config, key):
                setattr(config, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._config_to_dict(config)

    async def delete_config(self, config_id: int) -> bool:
        """删除配置"""
        await self.db.execute(delete(NetDeviceMonitorConfig).where(NetDeviceMonitorConfig.id == config_id))
        await self.db.commit()
        return True

    async def get_monitor_data(self, device_id: int, monitor_type: str = None,
                               hours: int = 24) -> List[Dict]:
        """获取监控数据"""
        from datetime import timedelta
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetDeviceMonitorData).where(
            and_(NetDeviceMonitorData.device_id == device_id, NetDeviceMonitorData.collect_time >= start_time)
        )
        if monitor_type:
            query = query.where(NetDeviceMonitorData.monitor_type == monitor_type)
        query = query.order_by(desc(NetDeviceMonitorData.collect_time))
        result = await self.db.execute(query)
        data = result.scalars().all()
        return [self._data_to_dict(d) for d in data]

    async def get_monitor_stats(self) -> Dict:
        """获取监控统计"""
        result = await self.db.execute(
            select(NetDeviceMonitorConfig.monitor_type, func.count(NetDeviceMonitorConfig.id))
            .where(NetDeviceMonitorConfig.is_active == True)
            .group_by(NetDeviceMonitorConfig.monitor_type)
        )
        type_stats = {t: c for t, c in result.all()}
        return {'type_stats': type_stats}

    def _config_to_dict(self, config: NetDeviceMonitorConfig) -> Dict:
        return {
            'id': config.id, 'device_id': config.device_id,
            'monitor_type': config.monitor_type, 'check_interval': config.check_interval,
            'warning_threshold': float(config.warning_threshold) if config.warning_threshold else None,
            'critical_threshold': float(config.critical_threshold) if config.critical_threshold else None,
            'consecutive_count': config.consecutive_count,
            'is_active': config.is_active,
        }

    def _data_to_dict(self, data: NetDeviceMonitorData) -> Dict:
        return {
            'id': data.id, 'device_id': data.device_id,
            'monitor_type': data.monitor_type, 'metric_name': data.metric_name,
            'metric_value': float(data.metric_value) if data.metric_value else None,
            'metric_unit': data.metric_unit, 'status': data.status,
            'collect_time': data.collect_time.strftime('%Y-%m-%d %H:%M:%S') if data.collect_time else None,
        }


class PerformanceRecommendationService:
    """性能优化建议服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_recommendation_list(self, page: int = 1, page_size: int = 10,
                                      device_id: int = None, category: str = None,
                                      status: str = None) -> PageResponseModel:
        """获取建议列表"""
        query = select(NetPerformanceRecommendation)
        if device_id:
            query = query.where(NetPerformanceRecommendation.device_id == device_id)
        if category:
            query = query.where(NetPerformanceRecommendation.category == category)
        if status:
            query = query.where(NetPerformanceRecommendation.status == status)
        query = query.order_by(NetPerformanceRecommendation.priority, desc(NetPerformanceRecommendation.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_recommendation(self, recommendation_data: dict) -> Dict:
        """添加建议"""
        recommendation = NetPerformanceRecommendation(**recommendation_data)
        self.db.add(recommendation)
        await self.db.flush()
        await self.db.commit()
        return self._recommendation_to_dict(recommendation)

    async def update_recommendation(self, recommendation_id: int, recommendation_data: dict) -> Optional[Dict]:
        """更新建议"""
        result = await self.db.execute(
            select(NetPerformanceRecommendation).where(NetPerformanceRecommendation.id == recommendation_id)
        )
        recommendation = result.scalars().first()
        if not recommendation:
            return None
        for key, value in recommendation_data.items():
            if hasattr(recommendation, key):
                setattr(recommendation, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._recommendation_to_dict(recommendation)

    async def get_recommendation_stats(self) -> Dict:
        """获取建议统计"""
        result = await self.db.execute(
            select(NetPerformanceRecommendation.category, func.count(NetPerformanceRecommendation.id))
            .where(NetPerformanceRecommendation.status == 'pending')
            .group_by(NetPerformanceRecommendation.category)
        )
        category_stats = {c: n for c, n in result.all()}

        return {'category_stats': category_stats}

    def _recommendation_to_dict(self, recommendation: NetPerformanceRecommendation) -> Dict:
        return {
            'id': recommendation.id, 'device_id': recommendation.device_id,
            'category': recommendation.category, 'priority': recommendation.priority,
            'title': recommendation.title, 'description': recommendation.description,
            'current_state': recommendation.current_state,
            'recommended_action': recommendation.recommended_action,
            'expected_improvement': recommendation.expected_improvement,
            'risk_level': recommendation.risk_level, 'status': recommendation.status,
        }


class VendorAdapterService:
    """厂商适配器服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_adapter_list(self, page: int = 1, page_size: int = 10,
                               vendor: str = None) -> PageResponseModel:
        """获取适配器列表"""
        query = select(NetVendorAdapter)
        if vendor:
            query = query.where(NetVendorAdapter.vendor == vendor)
        query = query.order_by(NetVendorAdapter.vendor, NetVendorAdapter.device_type)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_adapters(self, vendor: str = None) -> List[Dict]:
        """获取所有适配器"""
        query = select(NetVendorAdapter).where(NetVendorAdapter.is_active == True)
        if vendor:
            query = query.where(NetVendorAdapter.vendor == vendor)
        result = await self.db.execute(query)
        adapters = result.scalars().all()
        return [self._adapter_to_dict(a) for a in adapters]

    async def get_adapter_by_vendor(self, vendor: str, device_type: str) -> Optional[Dict]:
        """根据厂商和设备类型获取适配器"""
        result = await self.db.execute(
            select(NetVendorAdapter).where(
                and_(NetVendorAdapter.vendor == vendor, NetVendorAdapter.device_type == device_type)
            )
        )
        adapter = result.scalars().first()
        return self._adapter_to_dict(adapter) if adapter else None

    async def add_adapter(self, adapter_data: dict) -> Dict:
        """添加适配器"""
        adapter = NetVendorAdapter(**adapter_data)
        self.db.add(adapter)
        await self.db.flush()
        await self.db.commit()
        return self._adapter_to_dict(adapter)

    async def update_adapter(self, adapter_id: int, adapter_data: dict) -> Optional[Dict]:
        """更新适配器"""
        result = await self.db.execute(select(NetVendorAdapter).where(NetVendorAdapter.id == adapter_id))
        adapter = result.scalars().first()
        if not adapter:
            return None
        for key, value in adapter_data.items():
            if hasattr(adapter, key):
                setattr(adapter, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._adapter_to_dict(adapter)

    async def delete_adapter(self, adapter_id: int) -> bool:
        """删除适配器"""
        await self.db.execute(delete(NetVendorAdapter).where(NetVendorAdapter.id == adapter_id))
        await self.db.commit()
        return True

    def _adapter_to_dict(self, adapter: NetVendorAdapter) -> Dict:
        return {
            'id': adapter.id, 'vendor': adapter.vendor,
            'device_type': adapter.device_type, 'adapter_name': adapter.adapter_name,
            'connection_type': adapter.connection_type,
            'command_mapping': json.loads(adapter.command_mapping) if adapter.command_mapping else None,
            'prompt_pattern': adapter.prompt_pattern,
            'config_mode_command': adapter.config_mode_command,
            'save_command': adapter.save_command,
            'is_active': adapter.is_active,
        }


class ChangeWindowService:
    """变更窗口服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_window_list(self, page: int = 1, page_size: int = 10,
                              window_type: str = None) -> PageResponseModel:
        """获取变更窗口列表"""
        query = select(NetChangeWindow)
        if window_type:
            query = query.where(NetChangeWindow.window_type == window_type)
        query = query.order_by(NetChangeWindow.start_time)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_windows(self) -> List[Dict]:
        """获取所有变更窗口"""
        result = await self.db.execute(
            select(NetChangeWindow).where(NetChangeWindow.is_active == True)
        )
        windows = result.scalars().all()
        return [self._window_to_dict(w) for w in windows]

    async def add_window(self, window_data: dict) -> Dict:
        """添加变更窗口"""
        window = NetChangeWindow(**window_data)
        self.db.add(window)
        await self.db.flush()
        await self.db.commit()
        return self._window_to_dict(window)

    async def update_window(self, window_id: int, window_data: dict) -> Optional[Dict]:
        """更新变更窗口"""
        result = await self.db.execute(select(NetChangeWindow).where(NetChangeWindow.id == window_id))
        window = result.scalars().first()
        if not window:
            return None
        for key, value in window_data.items():
            if hasattr(window, key):
                setattr(window, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._window_to_dict(window)

    async def delete_window(self, window_id: int) -> bool:
        """删除变更窗口"""
        await self.db.execute(delete(NetChangeWindow).where(NetChangeWindow.id == window_id))
        await self.db.commit()
        return True

    def _window_to_dict(self, window: NetChangeWindow) -> Dict:
        return {
            'id': window.id, 'name': window.name, 'window_type': window.window_type,
            'day_of_week': window.day_of_week,
            'start_time': window.start_time.strftime('%H:%M') if window.start_time else None,
            'end_time': window.end_time.strftime('%H:%M') if window.end_time else None,
            'max_changes': window.max_changes, 'current_changes': window.current_changes,
            'approval_required': window.approval_required,
            'is_active': window.is_active, 'description': window.description,
        }


class MaintenanceCalendarService:
    """维护日历服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_calendar_list(self, page: int = 1, page_size: int = 10,
                                status: str = None, start_date: str = None,
                                end_date: str = None) -> PageResponseModel:
        """获取维护日历列表"""
        query = select(NetMaintenanceCalendar)
        if status:
            query = query.where(NetMaintenanceCalendar.status == status)
        if start_date:
            query = query.where(NetMaintenanceCalendar.start_time >= start_date)
        if end_date:
            query = query.where(NetMaintenanceCalendar.end_time <= end_date)
        query = query.order_by(NetMaintenanceCalendar.start_time)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_events(self) -> List[Dict]:
        """获取所有维护事件"""
        result = await self.db.execute(
            select(NetMaintenanceCalendar).where(NetMaintenanceCalendar.status != 'cancelled')
        )
        events = result.scalars().all()
        return [self._event_to_dict(e) for e in events]

    async def add_event(self, event_data: dict) -> Dict:
        """添加维护事件"""
        event = NetMaintenanceCalendar(**event_data)
        self.db.add(event)
        await self.db.flush()
        await self.db.commit()
        return self._event_to_dict(event)

    async def update_event(self, event_id: int, event_data: dict) -> Optional[Dict]:
        """更新维护事件"""
        result = await self.db.execute(select(NetMaintenanceCalendar).where(NetMaintenanceCalendar.id == event_id))
        event = result.scalars().first()
        if not event:
            return None
        for key, value in event_data.items():
            if hasattr(event, key):
                setattr(event, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._event_to_dict(event)

    async def delete_event(self, event_id: int) -> bool:
        """删除维护事件"""
        await self.db.execute(delete(NetMaintenanceCalendar).where(NetMaintenanceCalendar.id == event_id))
        await self.db.commit()
        return True

    def _event_to_dict(self, event: NetMaintenanceCalendar) -> Dict:
        return {
            'id': event.id, 'title': event.title,
            'maintenance_type': event.maintenance_type, 'description': event.description,
            'start_time': event.start_time.strftime('%Y-%m-%d %H:%M:%S') if event.start_time else None,
            'end_time': event.end_time.strftime('%Y-%m-%d %H:%M:%S') if event.end_time else None,
            'status': event.status, 'contact_person': event.contact_person,
        }
