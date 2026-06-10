from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.enhanced_monitoring_entities import (
    NetPortStatus, NetPortTrafficHistory, NetAlertRuleEngine, NetAlertHistory,
    NetBackupStrategy, NetPerformanceReportEnhanced, NetReportGeneration,
    NetConfigTemplateEnhanced
)
from utils.page_util import PageUtil, PageResponseModel


class PortStatusService:
    """端口状态服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_port_list(self, device_id: int, oper_status: str = None) -> List[Dict]:
        """获取端口列表"""
        query = select(NetPortStatus).where(NetPortStatus.device_id == device_id)
        if oper_status:
            query = query.where(NetPortStatus.oper_status == oper_status)
        query = query.order_by(NetPortStatus.port_name)
        result = await self.db.execute(query)
        ports = result.scalars().all()
        return [self._port_to_dict(p) for p in ports]

    async def get_port_stats(self, device_id: int) -> Dict:
        """获取端口统计"""
        result = await self.db.execute(
            select(func.count(NetPortStatus.id)).where(NetPortStatus.device_id == device_id)
        )
        total = result.scalar()

        result = await self.db.execute(
            select(func.count(NetPortStatus.id))
            .where(and_(NetPortStatus.device_id == device_id, NetPortStatus.oper_status == 'up'))
        )
        up_count = result.scalar()

        result = await self.db.execute(
            select(func.count(NetPortStatus.id))
            .where(and_(NetPortStatus.device_id == device_id, NetPortStatus.in_errors > 0))
        )
        error_count = result.scalar()

        return {
            'total': total,
            'up': up_count,
            'down': total - up_count,
            'with_errors': error_count
        }

    async def update_port(self, port_id: int, port_data: dict) -> Optional[Dict]:
        """更新端口"""
        result = await self.db.execute(select(NetPortStatus).where(NetPortStatus.id == port_id))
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
                select(NetPortStatus).where(
                    and_(NetPortStatus.device_id == device_id, NetPortStatus.port_name == port_name)
                )
            )
            port = result.scalars().first()
            if port:
                for key, value in port_data.items():
                    if hasattr(port, key):
                        setattr(port, key, value)
            else:
                port_data['device_id'] = device_id
                port = NetPortStatus(**port_data)
                self.db.add(port)
            count += 1
        await self.db.commit()
        return count

    async def get_traffic_history(self, device_id: int, port_name: str = None,
                                  hours: int = 24) -> List[Dict]:
        """获取流量历史"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetPortTrafficHistory).where(
            and_(NetPortTrafficHistory.device_id == device_id, NetPortTrafficHistory.collect_time >= start_time)
        )
        if port_name:
            query = query.where(NetPortTrafficHistory.port_name == port_name)
        query = query.order_by(desc(NetPortTrafficHistory.collect_time))
        result = await self.db.execute(query)
        history = result.scalars().all()
        return [self._traffic_to_dict(h) for h in history]

    def _port_to_dict(self, port: NetPortStatus) -> Dict:
        return {
            'id': port.id, 'device_id': port.device_id, 'port_name': port.port_name,
            'port_type': port.port_type, 'speed': port.speed, 'duplex': port.duplex,
            'admin_status': port.admin_status, 'oper_status': port.oper_status,
            'description': port.description, 'vlan_id': port.vlan_id,
            'mac_address': port.mac_address, 'ip_address': port.ip_address,
            'connected_device': port.connected_device, 'connected_port': port.connected_port,
            'in_octets': port.in_octets, 'out_octets': port.out_octets,
            'in_errors': port.in_errors, 'out_errors': port.out_errors,
        }

    def _traffic_to_dict(self, traffic: NetPortTrafficHistory) -> Dict:
        return {
            'id': traffic.id, 'device_id': traffic.device_id,
            'port_name': traffic.port_name,
            'in_speed': float(traffic.in_speed) if traffic.in_speed else None,
            'out_speed': float(traffic.out_speed) if traffic.out_speed else None,
            'bandwidth_usage': float(traffic.bandwidth_usage) if traffic.bandwidth_usage else None,
            'collect_time': traffic.collect_time.strftime('%Y-%m-%d %H:%M:%S') if traffic.collect_time else None,
        }


class AlertRuleEngineService:
    """告警规则引擎服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            rule_type: str = None, category: str = None) -> PageResponseModel:
        """获取规则列表"""
        query = select(NetAlertRuleEngine)
        if rule_type:
            query = query.where(NetAlertRuleEngine.rule_type == rule_type)
        if category:
            query = query.where(NetAlertRuleEngine.category == category)
        query = query.order_by(desc(NetAlertRuleEngine.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self) -> List[Dict]:
        """获取所有规则"""
        result = await self.db.execute(
            select(NetAlertRuleEngine).where(NetAlertRuleEngine.is_active == True)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetAlertRuleEngine(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetAlertRuleEngine).where(NetAlertRuleEngine.id == rule_id))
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
        await self.db.execute(delete(NetAlertRuleEngine).where(NetAlertRuleEngine.id == rule_id))
        await self.db.commit()
        return True

    async def get_alert_history(self, page: int = 1, page_size: int = 10,
                                device_id: int = None, severity: str = None,
                                is_resolved: bool = None) -> PageResponseModel:
        """获取告警历史"""
        query = select(NetAlertHistory)
        if device_id:
            query = query.where(NetAlertHistory.device_id == device_id)
        if severity:
            query = query.where(NetAlertHistory.severity == severity)
        if is_resolved is not None:
            query = query.where(NetAlertHistory.is_resolved == is_resolved)
        query = query.order_by(desc(NetAlertHistory.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_alert(self, alert_data: dict) -> Dict:
        """添加告警"""
        alert = NetAlertHistory(**alert_data)
        self.db.add(alert)
        await self.db.flush()
        await self.db.commit()
        return self._alert_to_dict(alert)

    async def resolve_alert(self, alert_id: int, resolved_by: str = None) -> bool:
        """解决告警"""
        result = await self.db.execute(select(NetAlertHistory).where(NetAlertHistory.id == alert_id))
        alert = result.scalars().first()
        if not alert:
            return False
        alert.is_resolved = True
        alert.resolved_time = datetime.utcnow()
        alert.resolved_by = resolved_by
        await self.db.commit()
        return True

    async def get_alert_stats(self) -> Dict:
        """获取告警统计"""
        result = await self.db.execute(
            select(NetAlertHistory.severity, func.count(NetAlertHistory.id))
            .where(NetAlertHistory.is_resolved == False)
            .group_by(NetAlertHistory.severity)
        )
        severity_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetAlertHistory.id)).where(NetAlertHistory.is_resolved == False)
        )
        total_unresolved = result.scalar()

        return {'severity_stats': severity_stats, 'total_unresolved': total_unresolved}

    def _rule_to_dict(self, rule: NetAlertRuleEngine) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'description': rule.description,
            'rule_type': rule.rule_type, 'category': rule.category,
            'severity': rule.severity,
            'conditions': json.loads(rule.conditions) if rule.conditions else {},
            'actions': json.loads(rule.actions) if rule.actions else {},
            'is_active': rule.is_active, 'match_count': rule.match_count,
            'alert_count': rule.alert_count,
        }

    def _alert_to_dict(self, alert: NetAlertHistory) -> Dict:
        return {
            'id': alert.id, 'rule_id': alert.rule_id, 'rule_name': alert.rule_name,
            'alert_type': alert.alert_type, 'severity': alert.severity,
            'device_id': alert.device_id, 'device_name': alert.device_name,
            'device_ip': alert.device_ip, 'title': alert.title,
            'content': alert.content, 'is_read': alert.is_read,
            'is_resolved': alert.is_resolved,
            'create_time': alert.create_time.strftime('%Y-%m-%d %H:%M:%S') if alert.create_time else None,
        }


class BackupStrategyService:
    """备份策略服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_strategy_list(self, page: int = 1, page_size: int = 10,
                                strategy_type: str = None) -> PageResponseModel:
        """获取策略列表"""
        query = select(NetBackupStrategy)
        if strategy_type:
            query = query.where(NetBackupStrategy.strategy_type == strategy_type)
        query = query.order_by(NetBackupStrategy.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_strategies(self) -> List[Dict]:
        """获取所有策略"""
        result = await self.db.execute(
            select(NetBackupStrategy).where(NetBackupStrategy.is_active == True)
        )
        strategies = result.scalars().all()
        return [self._strategy_to_dict(s) for s in strategies]

    async def add_strategy(self, strategy_data: dict) -> Dict:
        """添加策略"""
        strategy = NetBackupStrategy(**strategy_data)
        self.db.add(strategy)
        await self.db.flush()
        await self.db.commit()
        return self._strategy_to_dict(strategy)

    async def update_strategy(self, strategy_id: int, strategy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetBackupStrategy).where(NetBackupStrategy.id == strategy_id))
        strategy = result.scalars().first()
        if not strategy:
            return None
        for key, value in strategy_data.items():
            if hasattr(strategy, key):
                setattr(strategy, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._strategy_to_dict(strategy)

    async def delete_strategy(self, strategy_id: int) -> bool:
        """删除策略"""
        await self.db.execute(delete(NetBackupStrategy).where(NetBackupStrategy.id == strategy_id))
        await self.db.commit()
        return True

    def _strategy_to_dict(self, strategy: NetBackupStrategy) -> Dict:
        return {
            'id': strategy.id, 'name': strategy.name,
            'strategy_type': strategy.strategy_type,
            'backup_content': strategy.backup_content,
            'schedule_cron': strategy.schedule_cron,
            'retention_count': strategy.retention_count,
            'retention_days': strategy.retention_days,
            'compress': strategy.compress,
            'compress_algorithm': strategy.compress_algorithm,
            'is_active': strategy.is_active,
            'last_run_time': strategy.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if strategy.last_run_time else None,
        }


class PerformanceReportService:
    """性能报告服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_report_list(self, page: int = 1, page_size: int = 10,
                              report_type: str = None) -> PageResponseModel:
        """获取报告列表"""
        query = select(NetPerformanceReportEnhanced)
        if report_type:
            query = query.where(NetPerformanceReportEnhanced.report_type == report_type)
        query = query.order_by(desc(NetPerformanceReportEnhanced.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_reports(self) -> List[Dict]:
        """获取所有报告"""
        result = await self.db.execute(
            select(NetPerformanceReportEnhanced).where(NetPerformanceReportEnhanced.is_active == True)
        )
        reports = result.scalars().all()
        return [self._report_to_dict(r) for r in reports]

    async def add_report(self, report_data: dict) -> Dict:
        """添加报告"""
        report = NetPerformanceReportEnhanced(**report_data)
        self.db.add(report)
        await self.db.flush()
        await self.db.commit()
        return self._report_to_dict(report)

    async def update_report(self, report_id: int, report_data: dict) -> Optional[Dict]:
        """更新报告"""
        result = await self.db.execute(
            select(NetPerformanceReportEnhanced).where(NetPerformanceReportEnhanced.id == report_id)
        )
        report = result.scalars().first()
        if not report:
            return None
        for key, value in report_data.items():
            if hasattr(report, key):
                setattr(report, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._report_to_dict(report)

    async def delete_report(self, report_id: int) -> bool:
        """删除报告"""
        await self.db.execute(
            delete(NetPerformanceReportEnhanced).where(NetPerformanceReportEnhanced.id == report_id)
        )
        await self.db.commit()
        return True

    async def generate_report(self, report_id: int, generate_by: str = None) -> Dict:
        """生成报告"""
        result = await self.db.execute(
            select(NetPerformanceReportEnhanced).where(NetPerformanceReportEnhanced.id == report_id)
        )
        report = result.scalars().first()
        if not report:
            raise ValueError("报告不存在")

        generation = NetReportGeneration(
            report_id=report_id,
            report_name=report.name,
            report_type=report.report_type,
            output_format=report.output_format,
            status='generated',
            generate_by=generate_by
        )
        self.db.add(generation)

        # 更新最后生成时间
        report.last_generate_time = datetime.utcnow()

        await self.db.flush()
        await self.db.commit()
        return self._generation_to_dict(generation)

    async def get_generation_list(self, report_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取生成记录"""
        query = select(NetReportGeneration)
        if report_id:
            query = query.where(NetReportGeneration.report_id == report_id)
        query = query.order_by(desc(NetReportGeneration.generate_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _report_to_dict(self, report: NetPerformanceReportEnhanced) -> Dict:
        return {
            'id': report.id, 'name': report.name,
            'report_type': report.report_type,
            'data_sources': json.loads(report.data_sources) if report.data_sources else [],
            'metrics': json.loads(report.metrics) if report.metrics else [],
            'output_format': report.output_format,
            'is_active': report.is_active,
            'last_generate_time': report.last_generate_time.strftime('%Y-%m-%d %H:%M:%S') if report.last_generate_time else None,
        }

    def _generation_to_dict(self, generation: NetReportGeneration) -> Dict:
        return {
            'id': generation.id, 'report_id': generation.report_id,
            'report_name': generation.report_name, 'report_type': generation.report_type,
            'output_format': generation.output_format, 'status': generation.status,
            'generate_time': generation.generate_time.strftime('%Y-%m-%d %H:%M:%S') if generation.generate_time else None,
        }
