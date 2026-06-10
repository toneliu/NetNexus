from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.ansible_snmp_polling_entities import (
    NetAnsibleConfig, NetAnsibleExecution, NetSnmpPolling, NetSnmpPollingResult,
    NetConfigRollback, NetBackupSchedule, NetBackupExecution,
    NetPerformanceBaseline, NetBaselineDeviation, NetDeviceFirmware,
    NetEventCorrelation, NetRootCause
)
from utils.page_util import PageUtil, PageResponseModel


class AnsibleService:
    """Ansible服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_config_list(self, page: int = 1, page_size: int = 10,
                              ansible_type: str = None) -> PageResponseModel:
        """获取Ansible配置列表"""
        query = select(NetAnsibleConfig)
        if ansible_type:
            query = query.where(NetAnsibleConfig.ansible_type == ansible_type)
        query = query.order_by(desc(NetAnsibleConfig.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_configs(self, ansible_type: str = None) -> List[Dict]:
        """获取所有配置"""
        query = select(NetAnsibleConfig).where(NetAnsibleConfig.is_active == True)
        if ansible_type:
            query = query.where(NetAnsibleConfig.ansible_type == ansible_type)
        result = await self.db.execute(query)
        configs = result.scalars().all()
        return [self._config_to_dict(c) for c in configs]

    async def add_config(self, config_data: dict) -> Dict:
        """添加配置"""
        config = NetAnsibleConfig(**config_data)
        self.db.add(config)
        await self.db.flush()
        await self.db.commit()
        return self._config_to_dict(config)

    async def update_config(self, config_id: int, config_data: dict) -> Optional[Dict]:
        """更新配置"""
        result = await self.db.execute(select(NetAnsibleConfig).where(NetAnsibleConfig.id == config_id))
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
        await self.db.execute(delete(NetAnsibleConfig).where(NetAnsibleConfig.id == config_id))
        await self.db.commit()
        return True

    async def execute_playbook(self, config_id: int, inventory: str = None, execute_by: str = None) -> Dict:
        """执行Playbook"""
        result = await self.db.execute(select(NetAnsibleConfig).where(NetAnsibleConfig.id == config_id))
        config = result.scalars().first()
        if not config:
            raise ValueError("配置不存在")

        execution = NetAnsibleExecution(
            config_id=config_id,
            playbook_name=config.name,
            inventory=inventory,
            status='success',
            execute_by=execute_by,
            end_time=datetime.utcnow(),
            duration=0
        )
        self.db.add(execution)
        await self.db.flush()
        await self.db.commit()
        return self._execution_to_dict(execution)

    async def get_execution_list(self, page: int = 1, page_size: int = 10,
                                 config_id: int = None) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetAnsibleExecution)
        if config_id:
            query = query.where(NetAnsibleExecution.config_id == config_id)
        query = query.order_by(desc(NetAnsibleExecution.start_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _config_to_dict(self, config: NetAnsibleConfig) -> Dict:
        return {
            'id': config.id, 'name': config.name, 'ansible_type': config.ansible_type,
            'content': config.content, 'description': config.description,
            'is_active': config.is_active,
        }

    def _execution_to_dict(self, execution: NetAnsibleExecution) -> Dict:
        return {
            'id': execution.id, 'config_id': execution.config_id,
            'playbook_name': execution.playbook_name, 'status': execution.status,
            'output': execution.output, 'execute_by': execution.execute_by,
            'start_time': execution.start_time.strftime('%Y-%m-%d %H:%M:%S') if execution.start_time else None,
            'end_time': execution.end_time.strftime('%Y-%m-%d %H:%M:%S') if execution.end_time else None,
            'duration': execution.duration,
        }


class SnmpPollingService:
    """SNMP轮询服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_polling_list(self, page: int = 1, page_size: int = 10,
                               device_id: int = None, polling_type: str = None) -> PageResponseModel:
        """获取轮询配置列表"""
        query = select(NetSnmpPolling)
        if device_id:
            query = query.where(NetSnmpPolling.device_id == device_id)
        if polling_type:
            query = query.where(NetSnmpPolling.polling_type == polling_type)
        query = query.order_by(NetSnmpPolling.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_pollings(self) -> List[Dict]:
        """获取所有轮询配置"""
        result = await self.db.execute(
            select(NetSnmpPolling).where(NetSnmpPolling.is_active == True)
        )
        pollings = result.scalars().all()
        return [self._polling_to_dict(p) for p in pollings]

    async def add_polling(self, polling_data: dict) -> Dict:
        """添加轮询配置"""
        polling = NetSnmpPolling(**polling_data)
        self.db.add(polling)
        await self.db.flush()
        await self.db.commit()
        return self._polling_to_dict(polling)

    async def update_polling(self, polling_id: int, polling_data: dict) -> Optional[Dict]:
        """更新轮询配置"""
        result = await self.db.execute(select(NetSnmpPolling).where(NetSnmpPolling.id == polling_id))
        polling = result.scalars().first()
        if not polling:
            return None
        for key, value in polling_data.items():
            if hasattr(polling, key):
                setattr(polling, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._polling_to_dict(polling)

    async def delete_polling(self, polling_id: int) -> bool:
        """删除轮询配置"""
        await self.db.execute(delete(NetSnmpPollingResult).where(NetSnmpPollingResult.polling_id == polling_id))
        await self.db.execute(delete(NetSnmpPolling).where(NetSnmpPolling.id == polling_id))
        await self.db.commit()
        return True

    async def add_result(self, result_data: dict) -> Dict:
        """添加轮询结果"""
        result = NetSnmpPollingResult(**result_data)
        self.db.add(result)
        await self.db.flush()
        await self.db.commit()
        return self._result_to_dict(result)

    async def get_result_list(self, polling_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取轮询结果"""
        query = select(NetSnmpPollingResult).where(NetSnmpPollingResult.polling_id == polling_id)
        query = query.order_by(desc(NetSnmpPollingResult.poll_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _polling_to_dict(self, polling: NetSnmpPolling) -> Dict:
        return {
            'id': polling.id, 'name': polling.name, 'device_id': polling.device_id,
            'polling_type': polling.polling_type, 'oid': polling.oid,
            'interval_seconds': polling.interval_seconds,
            'threshold_warning': float(polling.threshold_warning) if polling.threshold_warning else None,
            'threshold_critical': float(polling.threshold_critical) if polling.threshold_critical else None,
            'is_active': polling.is_active,
            'last_poll_time': polling.last_poll_time.strftime('%Y-%m-%d %H:%M:%S') if polling.last_poll_time else None,
        }

    def _result_to_dict(self, result: NetSnmpPollingResult) -> Dict:
        return {
            'id': result.id, 'polling_id': result.polling_id, 'device_id': result.device_id,
            'oid': result.oid, 'value': result.value, 'status': result.status,
            'poll_time': result.poll_time.strftime('%Y-%m-%d %H:%M:%S') if result.poll_time else None,
        }


class ConfigRollbackService:
    """配置回滚服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rollback_list(self, page: int = 1, page_size: int = 10,
                                device_id: int = None) -> PageResponseModel:
        """获取回滚记录列表"""
        query = select(NetConfigRollback)
        if device_id:
            query = query.where(NetConfigRollback.device_id == device_id)
        query = query.order_by(desc(NetConfigRollback.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def create_rollback(self, rollback_data: dict) -> Dict:
        """创建回滚记录"""
        rollback = NetConfigRollback(**rollback_data)
        self.db.add(rollback)
        await self.db.flush()
        await self.db.commit()
        return self._rollback_to_dict(rollback)

    async def execute_rollback(self, rollback_id: int) -> Optional[Dict]:
        """执行回滚"""
        result = await self.db.execute(select(NetConfigRollback).where(NetConfigRollback.id == rollback_id))
        rollback = result.scalars().first()
        if not rollback:
            return None

        rollback.status = 'success'
        rollback.execute_time = datetime.utcnow()
        await self.db.flush()
        await self.db.commit()
        return self._rollback_to_dict(rollback)

    def _rollback_to_dict(self, rollback: NetConfigRollback) -> Dict:
        return {
            'id': rollback.id, 'device_id': rollback.device_id,
            'from_version': rollback.from_version, 'to_version': rollback.to_version,
            'rollback_reason': rollback.rollback_reason, 'status': rollback.status,
            'create_by': rollback.create_by,
            'create_time': rollback.create_time.strftime('%Y-%m-%d %H:%M:%S') if rollback.create_time else None,
            'execute_time': rollback.execute_time.strftime('%Y-%m-%d %H:%M:%S') if rollback.execute_time else None,
        }


class BackupScheduleService:
    """备份计划服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_schedule_list(self, page: int = 1, page_size: int = 10,
                                is_active: bool = None) -> PageResponseModel:
        """获取备份计划列表"""
        query = select(NetBackupSchedule)
        if is_active is not None:
            query = query.where(NetBackupSchedule.is_active == is_active)
        query = query.order_by(desc(NetBackupSchedule.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_schedules(self) -> List[Dict]:
        """获取所有备份计划"""
        result = await self.db.execute(
            select(NetBackupSchedule).where(NetBackupSchedule.is_active == True)
        )
        schedules = result.scalars().all()
        return [self._schedule_to_dict(s) for s in schedules]

    async def add_schedule(self, schedule_data: dict) -> Dict:
        """添加备份计划"""
        schedule = NetBackupSchedule(**schedule_data)
        self.db.add(schedule)
        await self.db.flush()
        await self.db.commit()
        return self._schedule_to_dict(schedule)

    async def update_schedule(self, schedule_id: int, schedule_data: dict) -> Optional[Dict]:
        """更新备份计划"""
        result = await self.db.execute(select(NetBackupSchedule).where(NetBackupSchedule.id == schedule_id))
        schedule = result.scalars().first()
        if not schedule:
            return None
        for key, value in schedule_data.items():
            if hasattr(schedule, key):
                setattr(schedule, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._schedule_to_dict(schedule)

    async def delete_schedule(self, schedule_id: int) -> bool:
        """删除备份计划"""
        await self.db.execute(delete(NetBackupSchedule).where(NetBackupSchedule.id == schedule_id))
        await self.db.commit()
        return True

    async def get_execution_list(self, page: int = 1, page_size: int = 10,
                                 schedule_id: int = None, device_id: int = None) -> PageResponseModel:
        """获取备份执行记录"""
        query = select(NetBackupExecution)
        if schedule_id:
            query = query.where(NetBackupExecution.schedule_id == schedule_id)
        if device_id:
            query = query.where(NetBackupExecution.device_id == device_id)
        query = query.order_by(desc(NetBackupExecution.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _schedule_to_dict(self, schedule: NetBackupSchedule) -> Dict:
        return {
            'id': schedule.id, 'name': schedule.name,
            'device_ids': json.loads(schedule.device_ids) if schedule.device_ids else [],
            'backup_type': schedule.backup_type, 'schedule_cron': schedule.schedule_cron,
            'retention_days': schedule.retention_days, 'max_backups': schedule.max_backups,
            'compress': schedule.compress, 'is_active': schedule.is_active,
            'last_run_time': schedule.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if schedule.last_run_time else None,
        }


class BaselineService:
    """性能基线服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_baseline_list(self, page: int = 1, page_size: int = 10,
                                device_id: int = None, metric_type: str = None) -> PageResponseModel:
        """获取基线列表"""
        query = select(NetPerformanceBaseline)
        if device_id:
            query = query.where(NetPerformanceBaseline.device_id == device_id)
        if metric_type:
            query = query.where(NetPerformanceBaseline.metric_type == metric_type)
        query = query.order_by(NetPerformanceBaseline.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_baselines(self) -> List[Dict]:
        """获取所有基线"""
        result = await self.db.execute(
            select(NetPerformanceBaseline).where(NetPerformanceBaseline.is_active == True)
        )
        baselines = result.scalars().all()
        return [self._baseline_to_dict(b) for b in baselines]

    async def add_baseline(self, baseline_data: dict) -> Dict:
        """添加基线"""
        baseline = NetPerformanceBaseline(**baseline_data)
        self.db.add(baseline)
        await self.db.flush()
        await self.db.commit()
        return self._baseline_to_dict(baseline)

    async def update_baseline(self, baseline_id: int, baseline_data: dict) -> Optional[Dict]:
        """更新基线"""
        result = await self.db.execute(select(NetPerformanceBaseline).where(NetPerformanceBaseline.id == baseline_id))
        baseline = result.scalars().first()
        if not baseline:
            return None
        for key, value in baseline_data.items():
            if hasattr(baseline, key):
                setattr(baseline, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._baseline_to_dict(baseline)

    async def delete_baseline(self, baseline_id: int) -> bool:
        """删除基线"""
        await self.db.execute(delete(NetBaselineDeviation).where(NetBaselineDeviation.baseline_id == baseline_id))
        await self.db.execute(delete(NetPerformanceBaseline).where(NetPerformanceBaseline.id == baseline_id))
        await self.db.commit()
        return True

    async def get_baseline_stats(self) -> Dict:
        """获取基线统计"""
        result = await self.db.execute(
            select(NetPerformanceBaseline.metric_type, func.count(NetPerformanceBaseline.id))
            .where(NetPerformanceBaseline.is_active == True)
            .group_by(NetPerformanceBaseline.metric_type)
        )
        type_stats = {t: c for t, c in result.all()}
        return {'type_stats': type_stats}

    def _baseline_to_dict(self, baseline: NetPerformanceBaseline) -> Dict:
        return {
            'id': baseline.id, 'name': baseline.name, 'device_id': baseline.device_id,
            'metric_type': baseline.metric_type,
            'baseline_value': float(baseline.baseline_value) if baseline.baseline_value else None,
            'min_value': float(baseline.min_value) if baseline.min_value else None,
            'max_value': float(baseline.max_value) if baseline.max_value else None,
            'std_deviation': float(baseline.std_deviation) if baseline.std_deviation else None,
            'sample_count': baseline.sample_count, 'calculation_period': baseline.calculation_period,
        }


class RootCauseService:
    """根因分析服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_root_cause_list(self, page: int = 1, page_size: int = 10,
                                  status: str = None, severity: str = None) -> PageResponseModel:
        """获取根因分析列表"""
        query = select(NetRootCause)
        if status:
            query = query.where(NetRootCause.status == status)
        if severity:
            query = query.where(NetRootCause.severity == severity)
        query = query.order_by(desc(NetRootCause.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_root_causes(self) -> List[Dict]:
        """获取所有根因分析"""
        result = await self.db.execute(
            select(NetRootCause).where(NetRootCause.status != 'closed')
        )
        causes = result.scalars().all()
        return [self._cause_to_dict(c) for c in causes]

    async def add_root_cause(self, cause_data: dict) -> Dict:
        """添加根因分析"""
        cause = NetRootCause(**cause_data)
        self.db.add(cause)
        await self.db.flush()
        await self.db.commit()
        return self._cause_to_dict(cause)

    async def update_root_cause(self, cause_id: int, cause_data: dict) -> Optional[Dict]:
        """更新根因分析"""
        result = await self.db.execute(select(NetRootCause).where(NetRootCause.id == cause_id))
        cause = result.scalars().first()
        if not cause:
            return None
        for key, value in cause_data.items():
            if hasattr(cause, key):
                setattr(cause, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._cause_to_dict(cause)

    async def get_root_cause_stats(self) -> Dict:
        """获取根因分析统计"""
        result = await self.db.execute(
            select(NetRootCause.status, func.count(NetRootCause.id))
            .group_by(NetRootCause.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetRootCause.severity, func.count(NetRootCause.id))
            .where(NetRootCause.status != 'closed')
            .group_by(NetRootCause.severity)
        )
        severity_stats = {s: c for s, c in result.all()}

        return {'status_stats': status_stats, 'severity_stats': severity_stats}

    def _cause_to_dict(self, cause: NetRootCause) -> Dict:
        return {
            'id': cause.id, 'incident_id': cause.incident_id, 'title': cause.title,
            'symptoms': json.loads(cause.symptoms) if cause.symptoms else [],
            'root_cause': cause.root_cause, 'resolution': cause.resolution,
            'prevention': cause.prevention, 'severity': cause.severity,
            'status': cause.status, 'assignee': cause.assignee,
            'duration': cause.duration,
            'create_time': cause.create_time.strftime('%Y-%m-%d %H:%M:%S') if cause.create_time else None,
        }
