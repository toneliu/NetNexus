from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.netflow_rack_visual_entities import (
    NetFlowCollector, NetFlowRecord, NetFlowSummary,
    NetDeviceEnvironment, NetRackUnit, NetServiceDependency,
    NetConfigRollbackEnhanced, NetTopologyDiscovery,
    NetBackupPolicy, NetEventCorrelationRule, NetCapacityForecast
)
from utils.page_util import PageUtil, PageResponseModel


class FlowCollectorService:
    """NetFlow采集器服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_collector_list(self, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取采集器列表"""
        query = select(NetFlowCollector).order_by(NetFlowCollector.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_collectors(self) -> List[Dict]:
        """获取所有采集器"""
        result = await self.db.execute(
            select(NetFlowCollector).where(NetFlowCollector.is_active == True)
        )
        collectors = result.scalars().all()
        return [self._collector_to_dict(c) for c in collectors]

    async def add_collector(self, collector_data: dict) -> Dict:
        """添加采集器"""
        collector = NetFlowCollector(**collector_data)
        self.db.add(collector)
        await self.db.flush()
        await self.db.commit()
        return self._collector_to_dict(collector)

    async def update_collector(self, collector_id: int, collector_data: dict) -> Optional[Dict]:
        """更新采集器"""
        result = await self.db.execute(select(NetFlowCollector).where(NetFlowCollector.id == collector_id))
        collector = result.scalars().first()
        if not collector:
            return None
        for key, value in collector_data.items():
            if hasattr(collector, key):
                setattr(collector, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._collector_to_dict(collector)

    async def delete_collector(self, collector_id: int) -> bool:
        """删除采集器"""
        await self.db.execute(delete(NetFlowCollector).where(NetFlowCollector.id == collector_id))
        await self.db.commit()
        return True

    async def get_flow_stats(self, device_id: int = None, hours: int = 24) -> Dict:
        """获取流量统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetFlowRecord).where(NetFlowRecord.collect_time >= start_time)
        if device_id:
            query = query.where(NetFlowRecord.device_id == device_id)

        result = await self.db.execute(select(func.count(NetFlowRecord.id)))
        total_flows = result.scalar()

        result = await self.db.execute(
            select(func.sum(NetFlowRecord.bytes)).where(NetFlowRecord.collect_time >= start_time)
        )
        total_bytes = result.scalar() or 0

        return {
            'total_flows': total_flows,
            'total_bytes': int(total_bytes),
            'total_gb': round(total_bytes / (1024**3), 2)
        }

    def _collector_to_dict(self, collector: NetFlowCollector) -> Dict:
        return {
            'id': collector.id, 'name': collector.name,
            'collector_type': collector.collector_type,
            'listen_port': collector.listen_port, 'protocol': collector.protocol,
            'is_active': collector.is_active,
            'packet_count': collector.packet_count, 'flow_count': collector.flow_count,
        }


class DeviceEnvironmentService:
    """设备环境监控服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_environment_list(self, device_id: int, sensor_type: str = None) -> List[Dict]:
        """获取设备环境数据"""
        query = select(NetDeviceEnvironment).where(NetDeviceEnvironment.device_id == device_id)
        if sensor_type:
            query = query.where(NetDeviceEnvironment.sensor_type == sensor_type)
        query = query.order_by(NetDeviceEnvironment.sensor_type, NetDeviceEnvironment.sensor_name)
        result = await self.db.execute(query)
        envs = result.scalars().all()
        return [self._env_to_dict(e) for e in envs]

    async def get_latest_environment(self, device_id: int) -> Dict:
        """获取设备最新环境数据"""
        result = await self.db.execute(
            select(NetDeviceEnvironment)
            .where(NetDeviceEnvironment.device_id == device_id)
            .order_by(desc(NetDeviceEnvironment.collect_time))
            .limit(20)
        )
        envs = result.scalars().all()

        data = {}
        for env in envs:
            if env.sensor_type not in data:
                data[env.sensor_type] = []
            data[env.sensor_type].append(self._env_to_dict(env))

        return data

    async def add_environment_data(self, env_data: dict) -> Dict:
        """添加环境数据"""
        env = NetDeviceEnvironment(**env_data)
        self.db.add(env)
        await self.db.flush()
        await self.db.commit()
        return self._env_to_dict(env)

    async def batch_add_environment(self, env_list: List[dict]) -> int:
        """批量添加环境数据"""
        count = 0
        for data in env_list:
            env = NetDeviceEnvironment(**data)
            self.db.add(env)
            count += 1
        await self.db.commit()
        return count

    async def get_environment_stats(self, device_id: int) -> Dict:
        """获取环境统计"""
        result = await self.db.execute(
            select(NetDeviceEnvironment.sensor_type, func.count(NetDeviceEnvironment.id))
            .where(NetDeviceEnvironment.device_id == device_id)
            .group_by(NetDeviceEnvironment.sensor_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetDeviceEnvironment.id))
            .where(and_(
                NetDeviceEnvironment.device_id == device_id,
                NetDeviceEnvironment.status == 'warning'
            ))
        )
        warning_count = result.scalar()

        result = await self.db.execute(
            select(func.count(NetDeviceEnvironment.id))
            .where(and_(
                NetDeviceEnvironment.device_id == device_id,
                NetDeviceEnvironment.status == 'critical'
            ))
        )
        critical_count = result.scalar()

        return {
            'type_stats': type_stats,
            'warning_count': warning_count,
            'critical_count': critical_count
        }

    def _env_to_dict(self, env: NetDeviceEnvironment) -> Dict:
        return {
            'id': env.id, 'device_id': env.device_id,
            'sensor_type': env.sensor_type, 'sensor_name': env.sensor_name,
            'current_value': float(env.current_value) if env.current_value else None,
            'unit': env.unit, 'status': env.status,
            'threshold_warning': float(env.threshold_warning) if env.threshold_warning else None,
            'threshold_critical': float(env.threshold_critical) if env.threshold_critical else None,
            'collect_time': env.collect_time.strftime('%Y-%m-%d %H:%M:%S') if env.collect_time else None,
        }


class RackUnitService:
    """机柜U位服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rack_units(self, cabinet_id: int) -> List[Dict]:
        """获取机柜U位"""
        result = await self.db.execute(
            select(NetRackUnit).where(NetRackUnit.cabinet_id == cabinet_id)
            .order_by(NetRackUnit.unit_number)
        )
        units = result.scalars().all()
        return [self._unit_to_dict(u) for u in units]

    async def update_rack_unit(self, cabinet_id: int, unit_number: int, unit_data: dict) -> Dict:
        """更新U位"""
        result = await self.db.execute(
            select(NetRackUnit).where(
                and_(NetRackUnit.cabinet_id == cabinet_id, NetRackUnit.unit_number == unit_number)
            )
        )
        unit = result.scalars().first()

        if unit:
            for key, value in unit_data.items():
                if hasattr(unit, key):
                    setattr(unit, key, value)
        else:
            unit_data['cabinet_id'] = cabinet_id
            unit_data['unit_number'] = unit_number
            unit = NetRackUnit(**unit_data)
            self.db.add(unit)

        await self.db.flush()
        await self.db.commit()
        return self._unit_to_dict(unit)

    async def get_rack_stats(self, cabinet_id: int) -> Dict:
        """获取机柜统计"""
        result = await self.db.execute(
            select(func.count(NetRackUnit.id)).where(NetRackUnit.cabinet_id == cabinet_id)
        )
        total_units = result.scalar()

        result = await self.db.execute(
            select(func.count(NetRackUnit.id))
            .where(and_(NetRackUnit.cabinet_id == cabinet_id, NetRackUnit.status == 'occupied'))
        )
        occupied_units = result.scalar()

        result = await self.db.execute(
            select(func.sum(NetRackUnit.power_consumption))
            .where(NetRackUnit.cabinet_id == cabinet_id)
        )
        total_power = result.scalar() or 0

        return {
            'total_units': total_units,
            'occupied_units': occupied_units,
            'empty_units': total_units - occupied_units,
            'usage_rate': round(occupied_units / total_units * 100, 2) if total_units > 0 else 0,
            'total_power': float(total_power)
        }

    def _unit_to_dict(self, unit: NetRackUnit) -> Dict:
        return {
            'id': unit.id, 'cabinet_id': unit.cabinet_id,
            'unit_number': unit.unit_number,
            'device_ledger_id': unit.device_ledger_id,
            'device_name': unit.device_name, 'device_type': unit.device_type,
            'height_units': unit.height_units,
            'power_consumption': float(unit.power_consumption) if unit.power_consumption else None,
            'front_panel_color': unit.front_panel_color,
            'status': unit.status, 'label': unit.label,
        }


class BackupPolicyService:
    """备份策略服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              policy_type: str = None) -> PageResponseModel:
        """获取策略列表"""
        query = select(NetBackupPolicy)
        if policy_type:
            query = query.where(NetBackupPolicy.policy_type == policy_type)
        query = query.order_by(NetBackupPolicy.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self) -> List[Dict]:
        """获取所有策略"""
        result = await self.db.execute(
            select(NetBackupPolicy).where(NetBackupPolicy.is_active == True)
        )
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加策略"""
        policy = NetBackupPolicy(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetBackupPolicy).where(NetBackupPolicy.id == policy_id))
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
        await self.db.execute(delete(NetBackupPolicy).where(NetBackupPolicy.id == policy_id))
        await self.db.commit()
        return True

    def _policy_to_dict(self, policy: NetBackupPolicy) -> Dict:
        return {
            'id': policy.id, 'name': policy.name, 'policy_type': policy.policy_type,
            'backup_content': policy.backup_content, 'schedule_cron': policy.schedule_cron,
            'retention_count': policy.retention_count, 'retention_days': policy.retention_days,
            'compress': policy.compress, 'is_active': policy.is_active,
            'last_run_time': policy.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if policy.last_run_time else None,
        }


class EventCorrelationService:
    """事件关联服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            rule_type: str = None) -> PageResponseModel:
        """获取规则列表"""
        query = select(NetEventCorrelationRule)
        if rule_type:
            query = query.where(NetEventCorrelationRule.rule_type == rule_type)
        query = query.order_by(desc(NetEventCorrelationRule.priority))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        result = await self.db.execute(
            select(NetEventCorrelationRule).where(NetEventCorrelationRule.is_active == True)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetEventCorrelationRule(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetEventCorrelationRule).where(NetEventCorrelationRule.id == rule_id))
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
        await self.db.execute(delete(NetEventCorrelationRule).where(NetEventCorrelationRule.id == rule_id))
        await self.db.commit()
        return True

    def _rule_to_dict(self, rule: NetEventCorrelationRule) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'rule_type': rule.rule_type,
            'conditions': json.loads(rule.conditions) if rule.conditions else [],
            'actions': json.loads(rule.actions) if rule.actions else [],
            'time_window': rule.time_window, 'priority': rule.priority,
            'is_active': rule.is_active, 'match_count': rule.match_count,
        }


class CapacityForecastService:
    """容量预测服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_forecast_list(self, page: int = 1, page_size: int = 10,
                                resource_type: str = None) -> PageResponseModel:
        """获取预测列表"""
        query = select(NetCapacityForecast)
        if resource_type:
            query = query.where(NetCapacityForecast.resource_type == resource_type)
        query = query.order_by(desc(NetCapacityForecast.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_forecasts(self, resource_type: str = None) -> List[Dict]:
        """获取所有预测"""
        query = select(NetCapacityForecast)
        if resource_type:
            query = query.where(NetCapacityForecast.resource_type == resource_type)
        result = await self.db.execute(query)
        forecasts = result.scalars().all()
        return [self._forecast_to_dict(f) for f in forecasts]

    async def add_forecast(self, forecast_data: dict) -> Dict:
        """添加预测"""
        forecast = NetCapacityForecast(**forecast_data)
        self.db.add(forecast)
        await self.db.flush()
        await self.db.commit()
        return self._forecast_to_dict(forecast)

    async def get_capacity_alerts(self, threshold: float = 80.0) -> List[Dict]:
        """获取容量告警"""
        result = await self.db.execute(
            select(NetCapacityForecast)
            .where(NetCapacityForecast.usage_rate >= threshold)
            .order_by(desc(NetCapacityForecast.usage_rate))
        )
        forecasts = result.scalars().all()
        return [self._forecast_to_dict(f) for f in forecasts]

    def _forecast_to_dict(self, forecast: NetCapacityForecast) -> Dict:
        return {
            'id': forecast.id, 'resource_type': forecast.resource_type,
            'resource_id': forecast.resource_id, 'resource_name': forecast.resource_name,
            'current_usage': float(forecast.current_usage) if forecast.current_usage else None,
            'current_capacity': float(forecast.current_capacity) if forecast.current_capacity else None,
            'usage_rate': float(forecast.usage_rate) if forecast.usage_rate else None,
            'growth_rate': float(forecast.growth_rate) if forecast.growth_rate else None,
            'forecast_date': forecast.forecast_date.strftime('%Y-%m-%d') if forecast.forecast_date else None,
            'forecast_usage': float(forecast.forecast_usage) if forecast.forecast_usage else None,
            'forecast_full_date': forecast.forecast_full_date.strftime('%Y-%m-%d') if forecast.forecast_full_date else None,
            'confidence': float(forecast.confidence) if forecast.confidence else None,
            'algorithm': forecast.algorithm,
        }
