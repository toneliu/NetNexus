from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.health_audit_integration_entities import (
    NetHealthScore, NetPredictiveMaintenance, NetAutoRemediation, NetRemediationLog,
    NetAuditTrail, NetIntegration, NetIntegrationLog, NetBenchmark
)
from utils.page_util import PageUtil, PageResponseModel


class HealthScoreService:
    """网络健康评分服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_score_list(self, page: int = 1, page_size: int = 10,
                             device_id: int = None, risk_level: str = None) -> PageResponseModel:
        """获取评分列表"""
        query = select(NetHealthScore)
        if device_id:
            query = query.where(NetHealthScore.device_id == device_id)
        if risk_level:
            query = query.where(NetHealthScore.risk_level == risk_level)
        query = query.order_by(desc(NetHealthScore.evaluate_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_latest_score(self, device_id: int) -> Optional[Dict]:
        """获取设备最新评分"""
        result = await self.db.execute(
            select(NetHealthScore)
            .where(NetHealthScore.device_id == device_id)
            .order_by(desc(NetHealthScore.evaluate_time))
            .limit(1)
        )
        score = result.scalars().first()
        return self._score_to_dict(score) if score else None

    async def add_score(self, score_data: dict) -> Dict:
        """添加评分"""
        score = NetHealthScore(**score_data)
        self.db.add(score)
        await self.db.flush()
        await self.db.commit()
        return self._score_to_dict(score)

    async def get_health_overview(self) -> Dict:
        """获取健康概览"""
        # 平均健康分
        result = await self.db.execute(select(func.avg(NetHealthScore.score)))
        avg_score = result.scalar() or 0

        # 按风险等级统计
        result = await self.db.execute(
            select(NetHealthScore.risk_level, func.count(NetHealthScore.id))
            .group_by(NetHealthScore.risk_level)
        )
        risk_stats = {r: c for r, c in result.all()}

        # 最近评分
        result = await self.db.execute(
            select(NetHealthScore).order_by(desc(NetHealthScore.evaluate_time)).limit(10)
        )
        recent_scores = result.scalars().all()

        return {
            'avg_score': round(float(avg_score), 2),
            'risk_stats': risk_stats,
            'recent_scores': [self._score_to_dict(s) for s in recent_scores]
        }

    def _score_to_dict(self, score: NetHealthScore) -> Dict:
        return {
            'id': score.id, 'device_id': score.device_id, 'device_name': score.device_name,
            'score': float(score.score) if score.score else None,
            'availability_score': float(score.availability_score) if score.availability_score else None,
            'performance_score': float(score.performance_score) if score.performance_score else None,
            'security_score': float(score.security_score) if score.security_score else None,
            'config_score': float(score.config_score) if score.config_score else None,
            'risk_level': score.risk_level,
            'issues': json.loads(score.issues) if score.issues else [],
            'recommendations': json.loads(score.recommendations) if score.recommendations else [],
            'evaluate_time': score.evaluate_time.strftime('%Y-%m-%d %H:%M:%S') if score.evaluate_time else None,
        }


class PredictiveMaintenanceService:
    """预测性维护服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_prediction_list(self, page: int = 1, page_size: int = 10,
                                  device_id: int = None, component_type: str = None,
                                  status: str = None) -> PageResponseModel:
        """获取预测列表"""
        query = select(NetPredictiveMaintenance)
        if device_id:
            query = query.where(NetPredictiveMaintenance.device_id == device_id)
        if component_type:
            query = query.where(NetPredictiveMaintenance.component_type == component_type)
        if status:
            query = query.where(NetPredictiveMaintenance.status == status)
        query = query.order_by(desc(NetPredictiveMaintenance.failure_probability))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_prediction(self, prediction_data: dict) -> Dict:
        """添加预测"""
        prediction = NetPredictiveMaintenance(**prediction_data)
        self.db.add(prediction)
        await self.db.flush()
        await self.db.commit()
        return self._prediction_to_dict(prediction)

    async def get_maintenance_alerts(self, threshold: float = 50.0) -> List[Dict]:
        """获取维护告警"""
        result = await self.db.execute(
            select(NetPredictiveMaintenance)
            .where(NetPredictiveMaintenance.failure_probability >= threshold)
            .order_by(desc(NetPredictiveMaintenance.failure_probability))
        )
        predictions = result.scalars().all()
        return [self._prediction_to_dict(p) for p in predictions]

    async def get_prediction_stats(self) -> Dict:
        """获取预测统计"""
        result = await self.db.execute(
            select(NetPredictiveMaintenance.status, func.count(NetPredictiveMaintenance.id))
            .group_by(NetPredictiveMaintenance.status)
        )
        status_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetPredictiveMaintenance.component_type, func.count(NetPredictiveMaintenance.id))
            .group_by(NetPredictiveMaintenance.component_type)
        )
        component_stats = {c: n for c, n in result.all()}

        return {'status_stats': status_stats, 'component_stats': component_stats}

    def _prediction_to_dict(self, prediction: NetPredictiveMaintenance) -> Dict:
        return {
            'id': prediction.id, 'device_id': prediction.device_id,
            'device_name': prediction.device_name,
            'component_type': prediction.component_type,
            'component_name': prediction.component_name,
            'current_value': float(prediction.current_value) if prediction.current_value else None,
            'threshold_value': float(prediction.threshold_value) if prediction.threshold_value else None,
            'trend': prediction.trend,
            'failure_probability': float(prediction.failure_probability) if prediction.failure_probability else None,
            'predicted_failure_date': prediction.predicted_failure_date.strftime('%Y-%m-%d') if prediction.predicted_failure_date else None,
            'confidence': float(prediction.confidence) if prediction.confidence else None,
            'status': prediction.status,
            'recommendation': prediction.recommendation,
        }


class AutoRemediationService:
    """自动修复服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            trigger_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取规则列表"""
        query = select(NetAutoRemediation)
        if trigger_type:
            query = query.where(NetAutoRemediation.trigger_type == trigger_type)
        if is_active is not None:
            query = query.where(NetAutoRemediation.is_active == is_active)
        query = query.order_by(NetAutoRemediation.priority)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        result = await self.db.execute(
            select(NetAutoRemediation).where(NetAutoRemediation.is_active == True)
            .order_by(NetAutoRemediation.priority)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetAutoRemediation(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetAutoRemediation).where(NetAutoRemediation.id == rule_id))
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
        await self.db.execute(delete(NetAutoRemediation).where(NetAutoRemediation.id == rule_id))
        await self.db.commit()
        return True

    async def add_log(self, log_data: dict) -> Dict:
        """添加执行日志"""
        log = NetRemediationLog(**log_data)
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()
        return self._log_to_dict(log)

    async def get_log_list(self, page: int = 1, page_size: int = 10,
                           rule_id: int = None, result: str = None) -> PageResponseModel:
        """获取执行日志"""
        query = select(NetRemediationLog)
        if rule_id:
            query = query.where(NetRemediationLog.rule_id == rule_id)
        if result:
            query = query.where(NetRemediationLog.result == result)
        query = query.order_by(desc(NetRemediationLog.execute_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_remediation_stats(self) -> Dict:
        """获取修复统计"""
        result = await self.db.execute(
            select(NetRemediationLog.result, func.count(NetRemediationLog.id))
            .group_by(NetRemediationLog.result)
        )
        result_stats = {r: c for r, c in result.all()}

        result = await self.db.execute(select(func.count(NetRemediationLog.id)))
        total = result.scalar()

        return {'total': total, 'result_stats': result_stats}

    def _rule_to_dict(self, rule: NetAutoRemediation) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'trigger_type': rule.trigger_type,
            'trigger_condition': json.loads(rule.trigger_condition) if rule.trigger_condition else None,
            'action_type': rule.action_type,
            'action_config': json.loads(rule.action_config) if rule.action_config else None,
            'priority': rule.priority, 'is_active': rule.is_active,
            'max_retries': rule.max_retries, 'cooldown_seconds': rule.cooldown_seconds,
            'execute_count': rule.execute_count, 'success_count': rule.success_count,
            'last_execute_time': rule.last_execute_time.strftime('%Y-%m-%d %H:%M:%S') if rule.last_execute_time else None,
        }

    def _log_to_dict(self, log: NetRemediationLog) -> Dict:
        return {
            'id': log.id, 'rule_id': log.rule_id, 'rule_name': log.rule_name,
            'device_id': log.device_id, 'device_name': log.device_name,
            'trigger_event': log.trigger_event, 'action_taken': log.action_taken,
            'result': log.result, 'output': log.output, 'error_msg': log.error_msg,
            'duration': log.duration,
            'execute_time': log.execute_time.strftime('%Y-%m-%d %H:%M:%S') if log.execute_time else None,
        }


class AuditTrailService:
    """审计追踪服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_audit_list(self, page: int = 1, page_size: int = 10,
                             user_id: int = None, action_type: str = None,
                             resource_type: str = None, hours: int = 24) -> PageResponseModel:
        """获取审计列表"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetAuditTrail).where(NetAuditTrail.create_time >= start_time)
        if user_id:
            query = query.where(NetAuditTrail.user_id == user_id)
        if action_type:
            query = query.where(NetAuditTrail.action_type == action_type)
        if resource_type:
            query = query.where(NetAuditTrail.resource_type == resource_type)
        query = query.order_by(desc(NetAuditTrail.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_audit(self, audit_data: dict) -> Dict:
        """添加审计记录"""
        audit = NetAuditTrail(**audit_data)
        self.db.add(audit)
        await self.db.flush()
        await self.db.commit()
        return self._audit_to_dict(audit)

    async def get_audit_stats(self, hours: int = 24) -> Dict:
        """获取审计统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(func.count(NetAuditTrail.id)).where(NetAuditTrail.create_time >= start_time)
        )
        total = result.scalar()

        result = await self.db.execute(
            select(NetAuditTrail.action_type, func.count(NetAuditTrail.id))
            .where(NetAuditTrail.create_time >= start_time)
            .group_by(NetAuditTrail.action_type)
        )
        action_stats = {a: c for a, c in result.all()}

        result = await self.db.execute(
            select(NetAuditTrail.user_name, func.count(NetAuditTrail.id))
            .where(NetAuditTrail.create_time >= start_time)
            .group_by(NetAuditTrail.user_name)
            .order_by(desc(func.count(NetAuditTrail.id)))
            .limit(10)
        )
        user_stats = {u: c for u, c in result.all()}

        return {'total': total, 'action_stats': action_stats, 'user_stats': user_stats}

    def _audit_to_dict(self, audit: NetAuditTrail) -> Dict:
        return {
            'id': audit.id, 'user_id': audit.user_id, 'user_name': audit.user_name,
            'user_ip': audit.user_ip, 'action_type': audit.action_type,
            'resource_type': audit.resource_type, 'resource_id': audit.resource_id,
            'resource_name': audit.resource_name, 'action_detail': audit.action_detail,
            'result': audit.result, 'error_msg': audit.error_msg,
            'create_time': audit.create_time.strftime('%Y-%m-%d %H:%M:%S') if audit.create_time else None,
        }


class IntegrationService:
    """集成服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_integration_list(self, page: int = 1, page_size: int = 10,
                                   integration_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取集成列表"""
        query = select(NetIntegration)
        if integration_type:
            query = query.where(NetIntegration.integration_type == integration_type)
        if is_active is not None:
            query = query.where(NetIntegration.is_active == is_active)
        query = query.order_by(desc(NetIntegration.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_integrations(self) -> List[Dict]:
        """获取所有集成"""
        result = await self.db.execute(
            select(NetIntegration).where(NetIntegration.is_active == True)
        )
        integrations = result.scalars().all()
        return [self._integration_to_dict(i) for i in integrations]

    async def add_integration(self, integration_data: dict) -> Dict:
        """添加集成"""
        integration = NetIntegration(**integration_data)
        self.db.add(integration)
        await self.db.flush()
        await self.db.commit()
        return self._integration_to_dict(integration)

    async def update_integration(self, integration_id: int, integration_data: dict) -> Optional[Dict]:
        """更新集成"""
        result = await self.db.execute(select(NetIntegration).where(NetIntegration.id == integration_id))
        integration = result.scalars().first()
        if not integration:
            return None
        for key, value in integration_data.items():
            if hasattr(integration, key):
                setattr(integration, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._integration_to_dict(integration)

    async def delete_integration(self, integration_id: int) -> bool:
        """删除集成"""
        await self.db.execute(delete(NetIntegrationLog).where(NetIntegrationLog.integration_id == integration_id))
        await self.db.execute(delete(NetIntegration).where(NetIntegration.id == integration_id))
        await self.db.commit()
        return True

    async def add_log(self, log_data: dict) -> Dict:
        """添加同步日志"""
        log = NetIntegrationLog(**log_data)
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()
        return self._log_to_dict(log)

    async def get_log_list(self, integration_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取同步日志"""
        query = select(NetIntegrationLog)
        if integration_id:
            query = query.where(NetIntegrationLog.integration_id == integration_id)
        query = query.order_by(desc(NetIntegrationLog.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _integration_to_dict(self, integration: NetIntegration) -> Dict:
        return {
            'id': integration.id, 'name': integration.name,
            'integration_type': integration.integration_type,
            'vendor': integration.vendor,
            'config': json.loads(integration.config) if integration.config else None,
            'auth_type': integration.auth_type,
            'sync_direction': integration.sync_direction,
            'sync_interval': integration.sync_interval,
            'last_sync_time': integration.last_sync_time.strftime('%Y-%m-%d %H:%M:%S') if integration.last_sync_time else None,
            'sync_status': integration.sync_status,
            'is_active': integration.is_active,
            'description': integration.description,
        }

    def _log_to_dict(self, log: NetIntegrationLog) -> Dict:
        return {
            'id': log.id, 'integration_id': log.integration_id,
            'sync_direction': log.sync_direction, 'operation': log.operation,
            'resource_type': log.resource_type, 'resource_id': log.resource_id,
            'status': log.status, 'error_msg': log.error_msg,
            'duration': log.duration,
            'create_time': log.create_time.strftime('%Y-%m-%d %H:%M:%S') if log.create_time else None,
        }


class BenchmarkService:
    """基准测试服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_benchmark_list(self, page: int = 1, page_size: int = 10,
                                 device_id: int = None, test_type: str = None) -> PageResponseModel:
        """获取基准测试列表"""
        query = select(NetBenchmark)
        if device_id:
            query = query.where(NetBenchmark.device_id == device_id)
        if test_type:
            query = query.where(NetBenchmark.test_type == test_type)
        query = query.order_by(desc(NetBenchmark.test_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_benchmark(self, benchmark_data: dict) -> Dict:
        """添加基准测试"""
        benchmark = NetBenchmark(**benchmark_data)
        self.db.add(benchmark)
        await self.db.flush()
        await self.db.commit()
        return self._benchmark_to_dict(benchmark)

    async def get_benchmark_stats(self, device_id: int = None) -> Dict:
        """获取基准测试统计"""
        query = select(NetBenchmark)
        if device_id:
            query = query.where(NetBenchmark.device_id == device_id)

        result = await self.db.execute(
            select(NetBenchmark.test_type, func.count(NetBenchmark.id))
            .group_by(NetBenchmark.test_type)
        )
        type_stats = {t: c for t, c in result.all()}

        return {'type_stats': type_stats}

    def _benchmark_to_dict(self, benchmark: NetBenchmark) -> Dict:
        return {
            'id': benchmark.id, 'name': benchmark.name, 'test_type': benchmark.test_type,
            'device_id': benchmark.device_id, 'interface_name': benchmark.interface_name,
            'result_value': float(benchmark.result_value) if benchmark.result_value else None,
            'result_unit': benchmark.result_unit,
            'baseline_value': float(benchmark.baseline_value) if benchmark.baseline_value else None,
            'deviation': float(benchmark.deviation) if benchmark.deviation else None,
            'status': benchmark.status,
            'test_time': benchmark.test_time.strftime('%Y-%m-%d %H:%M:%S') if benchmark.test_time else None,
        }
