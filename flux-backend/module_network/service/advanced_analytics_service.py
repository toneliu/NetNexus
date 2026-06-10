from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.advanced_analytics_entities import (
    NetAutomationScript, NetScriptExecution, NetCapacityPlan,
    NetSecurityScan, NetVulnerability, NetBehaviorAnalysis,
    NetApiEndpoint, NetApiLog
)
from utils.page_util import PageUtil, PageResponseModel


class AutomationScriptService:
    """自动化脚本服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_script_list(self, page: int = 1, page_size: int = 10,
                              script_type: str = None, is_public: bool = None) -> PageResponseModel:
        """获取脚本列表"""
        query = select(NetAutomationScript)
        if script_type:
            query = query.where(NetAutomationScript.script_type == script_type)
        if is_public is not None:
            query = query.where(NetAutomationScript.is_public == is_public)
        query = query.order_by(desc(NetAutomationScript.use_count), desc(NetAutomationScript.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_scripts(self, script_type: str = None) -> List[Dict]:
        """获取所有脚本"""
        query = select(NetAutomationScript).where(NetAutomationScript.is_public == True)
        if script_type:
            query = query.where(NetAutomationScript.script_type == script_type)
        result = await self.db.execute(query)
        scripts = result.scalars().all()
        return [self._script_to_dict(s) for s in scripts]

    async def get_script_by_id(self, script_id: int) -> Optional[Dict]:
        """获取脚本详情"""
        result = await self.db.execute(select(NetAutomationScript).where(NetAutomationScript.id == script_id))
        script = result.scalars().first()
        return self._script_to_dict(script) if script else None

    async def add_script(self, script_data: dict) -> Dict:
        """添加脚本"""
        script = NetAutomationScript(**script_data)
        self.db.add(script)
        await self.db.flush()
        await self.db.commit()
        return self._script_to_dict(script)

    async def update_script(self, script_id: int, script_data: dict) -> Optional[Dict]:
        """更新脚本"""
        result = await self.db.execute(select(NetAutomationScript).where(NetAutomationScript.id == script_id))
        script = result.scalars().first()
        if not script:
            return None
        for key, value in script_data.items():
            if hasattr(script, key):
                setattr(script, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._script_to_dict(script)

    async def delete_script(self, script_id: int) -> bool:
        """删除脚本"""
        await self.db.execute(delete(NetAutomationScript).where(NetAutomationScript.id == script_id))
        await self.db.commit()
        return True

    async def add_execution(self, execution_data: dict) -> Dict:
        """添加执行记录"""
        execution = NetScriptExecution(**execution_data)
        self.db.add(execution)
        await self.db.flush()
        await self.db.commit()
        return self._execution_to_dict(execution)

    async def get_execution_list(self, script_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetScriptExecution)
        if script_id:
            query = query.where(NetScriptExecution.script_id == script_id)
        query = query.order_by(desc(NetScriptExecution.start_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _script_to_dict(self, script: NetAutomationScript) -> Dict:
        return {
            'id': script.id, 'name': script.name, 'script_type': script.script_type,
            'content': script.content, 'description': script.description,
            'parameters': json.loads(script.parameters) if script.parameters else [],
            'is_public': script.is_public, 'use_count': script.use_count,
            'create_by': script.create_by,
            'create_time': script.create_time.strftime('%Y-%m-%d %H:%M:%S') if script.create_time else None,
        }

    def _execution_to_dict(self, execution: NetScriptExecution) -> Dict:
        return {
            'id': execution.id, 'script_id': execution.script_id,
            'device_id': execution.device_id, 'device_name': execution.device_name,
            'status': execution.status, 'duration': execution.duration,
            'output': execution.output[:500] if execution.output else None,
            'error_msg': execution.error_msg,
            'execute_by': execution.execute_by,
            'start_time': execution.start_time.strftime('%Y-%m-%d %H:%M:%S') if execution.start_time else None,
            'end_time': execution.end_time.strftime('%Y-%m-%d %H:%M:%S') if execution.end_time else None,
        }


class CapacityPlanService:
    """容量规划服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_plan_list(self, page: int = 1, page_size: int = 10,
                            resource_type: str = None, device_id: int = None) -> PageResponseModel:
        """获取容量规划列表"""
        query = select(NetCapacityPlan)
        if resource_type:
            query = query.where(NetCapacityPlan.resource_type == resource_type)
        if device_id:
            query = query.where(NetCapacityPlan.device_id == device_id)
        query = query.order_by(desc(NetCapacityPlan.usage_rate))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_plan(self, plan_data: dict) -> Dict:
        """添加容量规划"""
        plan = NetCapacityPlan(**plan_data)
        self.db.add(plan)
        await self.db.flush()
        await self.db.commit()
        return self._plan_to_dict(plan)

    async def update_plan(self, plan_id: int, plan_data: dict) -> Optional[Dict]:
        """更新容量规划"""
        result = await self.db.execute(select(NetCapacityPlan).where(NetCapacityPlan.id == plan_id))
        plan = result.scalars().first()
        if not plan:
            return None
        for key, value in plan_data.items():
            if hasattr(plan, key):
                setattr(plan, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._plan_to_dict(plan)

    async def get_capacity_alerts(self, threshold: float = 80.0) -> List[Dict]:
        """获取容量告警"""
        result = await self.db.execute(
            select(NetCapacityPlan)
            .where(NetCapacityPlan.usage_rate >= threshold)
            .order_by(desc(NetCapacityPlan.usage_rate))
        )
        plans = result.scalars().all()
        return [self._plan_to_dict(p) for p in plans]

    def _plan_to_dict(self, plan: NetCapacityPlan) -> Dict:
        return {
            'id': plan.id, 'name': plan.name, 'resource_type': plan.resource_type,
            'current_value': float(plan.current_value) if plan.current_value else None,
            'max_value': float(plan.max_value) if plan.max_value else None,
            'usage_rate': float(plan.usage_rate) if plan.usage_rate else None,
            'forecast_date': plan.forecast_date.strftime('%Y-%m-%d') if plan.forecast_date else None,
            'trend': plan.trend, 'device_id': plan.device_id,
            'interface_name': plan.interface_name,
            'recommendation': plan.recommendation,
        }


class SecurityScanService:
    """安全扫描服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_scan_list(self, page: int = 1, page_size: int = 10,
                            scan_type: str = None, status: str = None) -> PageResponseModel:
        """获取扫描列表"""
        query = select(NetSecurityScan)
        if scan_type:
            query = query.where(NetSecurityScan.scan_type == scan_type)
        if status:
            query = query.where(NetSecurityScan.status == status)
        query = query.order_by(desc(NetSecurityScan.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_scan(self, scan_data: dict) -> Dict:
        """添加扫描任务"""
        scan = NetSecurityScan(**scan_data)
        self.db.add(scan)
        await self.db.flush()
        await self.db.commit()
        return self._scan_to_dict(scan)

    async def get_scan_by_id(self, scan_id: int) -> Optional[Dict]:
        """获取扫描详情"""
        result = await self.db.execute(select(NetSecurityScan).where(NetSecurityScan.id == scan_id))
        scan = result.scalars().first()
        if not scan:
            return None
        scan_dict = self._scan_to_dict(scan)

        # 获取漏洞列表
        result = await self.db.execute(
            select(NetVulnerability).where(NetVulnerability.scan_id == scan_id)
            .order_by(desc(NetVulnerability.severity))
        )
        vulns = result.scalars().all()
        scan_dict['vulnerabilities'] = [self._vuln_to_dict(v) for v in vulns]

        return scan_dict

    async def add_vulnerability(self, vuln_data: dict) -> Dict:
        """添加漏洞"""
        vuln = NetVulnerability(**vuln_data)
        self.db.add(vuln)
        await self.db.flush()
        await self.db.commit()
        return self._vuln_to_dict(vuln)

    async def get_vulnerability_list(self, page: int = 1, page_size: int = 10,
                                     device_id: int = None, severity: str = None,
                                     status: str = None) -> PageResponseModel:
        """获取漏洞列表"""
        query = select(NetVulnerability)
        if device_id:
            query = query.where(NetVulnerability.device_id == device_id)
        if severity:
            query = query.where(NetVulnerability.severity == severity)
        if status:
            query = query.where(NetVulnerability.status == status)
        query = query.order_by(desc(NetVulnerability.found_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_vulnerability_stats(self) -> Dict:
        """获取漏洞统计"""
        result = await self.db.execute(
            select(NetVulnerability.severity, func.count(NetVulnerability.id))
            .where(NetVulnerability.status == 'open')
            .group_by(NetVulnerability.severity)
        )
        severity_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(func.count(NetVulnerability.id)).where(NetVulnerability.status == 'open')
        )
        total_open = result.scalar()

        return {'total_open': total_open, 'severity_stats': severity_stats}

    def _scan_to_dict(self, scan: NetSecurityScan) -> Dict:
        return {
            'id': scan.id, 'scan_name': scan.scan_name, 'scan_type': scan.scan_type,
            'target_type': scan.target_type, 'target_value': scan.target_value,
            'status': scan.status, 'total_items': scan.total_items,
            'vulnerability_count': scan.vulnerability_count, 'risk_level': scan.risk_level,
            'start_time': scan.start_time.strftime('%Y-%m-%d %H:%M:%S') if scan.start_time else None,
            'end_time': scan.end_time.strftime('%Y-%m-%d %H:%M:%S') if scan.end_time else None,
            'duration': scan.duration,
        }

    def _vuln_to_dict(self, vuln: NetVulnerability) -> Dict:
        return {
            'id': vuln.id, 'scan_id': vuln.scan_id, 'device_id': vuln.device_id,
            'device_name': vuln.device_name, 'device_ip': vuln.device_ip,
            'vuln_type': vuln.vuln_type, 'vuln_name': vuln.vuln_name,
            'severity': vuln.severity, 'description': vuln.description,
            'solution': vuln.solution, 'cve_id': vuln.cve_id,
            'status': vuln.status,
            'found_time': vuln.found_time.strftime('%Y-%m-%d %H:%M:%S') if vuln.found_time else None,
            'fix_time': vuln.fix_time.strftime('%Y-%m-%d %H:%M:%S') if vuln.fix_time else None,
        }


class BehaviorAnalysisService:
    """行为分析服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_analysis(self, analysis_data: dict):
        """添加分析数据"""
        analysis = NetBehaviorAnalysis(**analysis_data)
        self.db.add(analysis)
        await self.db.flush()

    async def batch_add_analysis(self, analysis_list: List[dict]):
        """批量添加分析数据"""
        for data in analysis_list:
            await self.add_analysis(data)
        await self.db.commit()

    async def get_anomalies(self, device_id: int = None, hours: int = 24) -> List[Dict]:
        """获取异常数据"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetBehaviorAnalysis).where(
            and_(NetBehaviorAnalysis.is_anomaly == True, NetBehaviorAnalysis.analysis_time >= start_time)
        )
        if device_id:
            query = query.where(NetBehaviorAnalysis.device_id == device_id)
        query = query.order_by(desc(NetBehaviorAnalysis.anomaly_score))
        result = await self.db.execute(query)
        anomalies = result.scalars().all()
        return [self._analysis_to_dict(a) for a in anomalies]

    async def get_analysis_stats(self, device_id: int = None, hours: int = 24) -> Dict:
        """获取分析统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(func.count(NetBehaviorAnalysis.id)).where(NetBehaviorAnalysis.analysis_time >= start_time)
        if device_id:
            query = query.where(NetBehaviorAnalysis.device_id == device_id)
        result = await self.db.execute(query)
        total = result.scalar()

        query = select(func.count(NetBehaviorAnalysis.id)).where(
            and_(NetBehaviorAnalysis.is_anomaly == True, NetBehaviorAnalysis.analysis_time >= start_time)
        )
        if device_id:
            query = query.where(NetBehaviorAnalysis.device_id == device_id)
        result = await self.db.execute(query)
        anomaly_count = result.scalar()

        return {'total': total, 'anomaly_count': anomaly_count}

    def _analysis_to_dict(self, analysis: NetBehaviorAnalysis) -> Dict:
        return {
            'id': analysis.id, 'device_id': analysis.device_id,
            'interface_name': analysis.interface_name,
            'analysis_type': analysis.analysis_type,
            'metric_name': analysis.metric_name,
            'metric_value': float(analysis.metric_value) if analysis.metric_value else None,
            'baseline_value': float(analysis.baseline_value) if analysis.baseline_value else None,
            'deviation_rate': float(analysis.deviation_rate) if analysis.deviation_rate else None,
            'is_anomaly': analysis.is_anomaly,
            'anomaly_score': float(analysis.anomaly_score) if analysis.anomaly_score else None,
            'analysis_time': analysis.analysis_time.strftime('%Y-%m-%d %H:%M:%S') if analysis.analysis_time else None,
        }


class ApiService:
    """API管理服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_endpoint_list(self, page: int = 1, page_size: int = 10,
                                is_active: bool = None) -> PageResponseModel:
        """获取API端点列表"""
        query = select(NetApiEndpoint)
        if is_active is not None:
            query = query.where(NetApiEndpoint.is_active == is_active)
        query = query.order_by(NetApiEndpoint.path)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_endpoints(self) -> List[Dict]:
        """获取所有API端点"""
        result = await self.db.execute(
            select(NetApiEndpoint).where(NetApiEndpoint.is_active == True).order_by(NetApiEndpoint.path)
        )
        endpoints = result.scalars().all()
        return [self._endpoint_to_dict(e) for e in endpoints]

    async def add_endpoint(self, endpoint_data: dict) -> Dict:
        """添加API端点"""
        endpoint = NetApiEndpoint(**endpoint_data)
        self.db.add(endpoint)
        await self.db.flush()
        await self.db.commit()
        return self._endpoint_to_dict(endpoint)

    async def update_endpoint(self, endpoint_id: int, endpoint_data: dict) -> Optional[Dict]:
        """更新API端点"""
        result = await self.db.execute(select(NetApiEndpoint).where(NetApiEndpoint.id == endpoint_id))
        endpoint = result.scalars().first()
        if not endpoint:
            return None
        for key, value in endpoint_data.items():
            if hasattr(endpoint, key):
                setattr(endpoint, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._endpoint_to_dict(endpoint)

    async def add_log(self, log_data: dict):
        """添加API日志"""
        log = NetApiLog(**log_data)
        self.db.add(log)
        await self.db.flush()
        await self.db.commit()

    async def get_log_list(self, page: int = 1, page_size: int = 10,
                           api_id: int = None, hours: int = 24) -> PageResponseModel:
        """获取API日志"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = select(NetApiLog).where(NetApiLog.create_time >= start_time)
        if api_id:
            query = query.where(NetApiLog.api_id == api_id)
        query = query.order_by(desc(NetApiLog.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_api_stats(self, hours: int = 24) -> Dict:
        """获取API统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(func.count(NetApiLog.id)).where(NetApiLog.create_time >= start_time)
        )
        total_calls = result.scalar()

        result = await self.db.execute(
            select(func.avg(NetApiLog.response_time)).where(NetApiLog.create_time >= start_time)
        )
        avg_response_time = result.scalar() or 0

        result = await self.db.execute(
            select(NetApiLog.response_code, func.count(NetApiLog.id))
            .where(NetApiLog.create_time >= start_time)
            .group_by(NetApiLog.response_code)
        )
        code_stats = {str(c): n for c, n in result.all()}

        return {
            'total_calls': total_calls,
            'avg_response_time': round(float(avg_response_time), 2),
            'code_stats': code_stats
        }

    def _endpoint_to_dict(self, endpoint: NetApiEndpoint) -> Dict:
        return {
            'id': endpoint.id, 'name': endpoint.name, 'path': endpoint.path,
            'method': endpoint.method, 'description': endpoint.description,
            'request_params': json.loads(endpoint.request_params) if endpoint.request_params else None,
            'response_example': endpoint.response_example,
            'auth_type': endpoint.auth_type, 'rate_limit': endpoint.rate_limit,
            'is_active': endpoint.is_active,
        }
