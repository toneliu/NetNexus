from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.automation_engine_entities import (
    NetAutomationEngine, NetAutomationTask, NetAutomationExecution,
    NetDeviceConfigTemplate, NetConfigDeployment, NetConfigDeploymentDetail,
    NetPerformanceReportTemplate, NetPerformanceReport,
    NetFirmwareUpgradeTask, NetFirmwareUpgradeDetail,
    NetSecurityAuditRule, NetSecurityAuditTask, NetSecurityAuditResult,
    NetNetworkBaseline, NetBaselineCheck
)
from utils.page_util import PageUtil, PageResponseModel


class AutomationEngineService:
    """自动化引擎服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_engine_list(self, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取引擎列表"""
        query = select(NetAutomationEngine).order_by(NetAutomationEngine.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_engines(self) -> List[Dict]:
        """获取所有引擎"""
        result = await self.db.execute(
            select(NetAutomationEngine).where(NetAutomationEngine.is_active == True)
        )
        engines = result.scalars().all()
        return [self._engine_to_dict(e) for e in engines]

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            task_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取任务列表"""
        query = select(NetAutomationTask)
        if task_type:
            query = query.where(NetAutomationTask.task_type == task_type)
        if is_active is not None:
            query = query.where(NetAutomationTask.is_active == is_active)
        query = query.order_by(desc(NetAutomationTask.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_tasks(self) -> List[Dict]:
        """获取所有任务"""
        result = await self.db.execute(
            select(NetAutomationTask).where(NetAutomationTask.is_active == True)
        )
        tasks = result.scalars().all()
        return [self._task_to_dict(t) for t in tasks]

    async def get_task_by_id(self, task_id: int) -> Optional[Dict]:
        """获取任务详情"""
        result = await self.db.execute(select(NetAutomationTask).where(NetAutomationTask.id == task_id))
        task = result.scalars().first()
        return self._task_to_dict(task) if task else None

    async def add_task(self, task_data: dict) -> Dict:
        """添加任务"""
        task = NetAutomationTask(**task_data)
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def update_task(self, task_id: int, task_data: dict) -> Optional[Dict]:
        """更新任务"""
        result = await self.db.execute(select(NetAutomationTask).where(NetAutomationTask.id == task_id))
        task = result.scalars().first()
        if not task:
            return None
        for key, value in task_data.items():
            if hasattr(task, key):
                setattr(task, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def delete_task(self, task_id: int) -> bool:
        """删除任务"""
        await self.db.execute(delete(NetAutomationTask).where(NetAutomationTask.id == task_id))
        await self.db.commit()
        return True

    async def execute_task(self, task_id: int, device_id: int = None,
                          device_name: str = None, input_params: dict = None,
                          execute_by: str = None) -> Dict:
        """执行任务"""
        result = await self.db.execute(select(NetAutomationTask).where(NetAutomationTask.id == task_id))
        task = result.scalars().first()
        if not task:
            raise ValueError("任务不存在")

        execution = NetAutomationExecution(
            task_id=task_id,
            task_name=task.name,
            device_id=device_id,
            device_name=device_name,
            input_params=json.dumps(input_params) if input_params else None,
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
                                 task_id: int = None, device_id: int = None) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetAutomationExecution)
        if task_id:
            query = query.where(NetAutomationExecution.task_id == task_id)
        if device_id:
            query = query.where(NetAutomationExecution.device_id == device_id)
        query = query.order_by(desc(NetAutomationExecution.start_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    def _engine_to_dict(self, engine: NetAutomationEngine) -> Dict:
        return {
            'id': engine.id, 'name': engine.name, 'engine_type': engine.engine_type,
            'version': engine.version, 'is_active': engine.is_active,
        }

    def _task_to_dict(self, task: NetAutomationTask) -> Dict:
        return {
            'id': task.id, 'name': task.name, 'task_type': task.task_type,
            'engine_id': task.engine_id, 'script_content': task.script_content,
            'parameters': json.loads(task.parameters) if task.parameters else [],
            'schedule': task.schedule, 'timeout_seconds': task.timeout_seconds,
            'is_active': task.is_active,
        }

    def _execution_to_dict(self, execution: NetAutomationExecution) -> Dict:
        return {
            'id': execution.id, 'task_id': execution.task_id,
            'task_name': execution.task_name, 'device_id': execution.device_id,
            'device_name': execution.device_name, 'status': execution.status,
            'output': execution.output, 'error_msg': execution.error_msg,
            'duration': execution.duration, 'execute_by': execution.execute_by,
            'start_time': execution.start_time.strftime('%Y-%m-%d %H:%M:%S') if execution.start_time else None,
        }


class ConfigTemplateService:
    """配置模板服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                vendor: str = None, template_type: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(NetDeviceConfigTemplate)
        if vendor:
            query = query.where(NetDeviceConfigTemplate.vendor == vendor)
        if template_type:
            query = query.where(NetDeviceConfigTemplate.template_type == template_type)
        query = query.order_by(NetDeviceConfigTemplate.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self, vendor: str = None) -> List[Dict]:
        """获取所有模板"""
        query = select(NetDeviceConfigTemplate).where(NetDeviceConfigTemplate.is_active == True)
        if vendor:
            query = query.where(NetDeviceConfigTemplate.vendor == vendor)
        result = await self.db.execute(query)
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        """获取模板详情"""
        result = await self.db.execute(select(NetDeviceConfigTemplate).where(NetDeviceConfigTemplate.id == template_id))
        template = result.scalars().first()
        return self._template_to_dict(template) if template else None

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = NetDeviceConfigTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(select(NetDeviceConfigTemplate).where(NetDeviceConfigTemplate.id == template_id))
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
        await self.db.execute(delete(NetDeviceConfigTemplate).where(NetDeviceConfigTemplate.id == template_id))
        await self.db.commit()
        return True

    async def render_template(self, template_id: int, variables: dict) -> str:
        """渲染模板"""
        result = await self.db.execute(select(NetDeviceConfigTemplate).where(NetDeviceConfigTemplate.id == template_id))
        template = result.scalars().first()
        if not template:
            raise ValueError("模板不存在")

        content = template.config_content
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))

        return content

    def _template_to_dict(self, template: NetDeviceConfigTemplate) -> Dict:
        return {
            'id': template.id, 'name': template.name, 'vendor': template.vendor,
            'device_type': template.device_type, 'template_type': template.template_type,
            'config_content': template.config_content,
            'variables': json.loads(template.variables) if template.variables else [],
            'description': template.description, 'version': template.version,
        }


class SecurityAuditService:
    """安全审计服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            category: str = None, compliance_standard: str = None) -> PageResponseModel:
        """获取审计规则列表"""
        query = select(NetSecurityAuditRule)
        if category:
            query = query.where(NetSecurityAuditRule.category == category)
        if compliance_standard:
            query = query.where(NetSecurityAuditRule.compliance_standard == compliance_standard)
        query = query.order_by(NetSecurityAuditRule.category, NetSecurityAuditRule.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self, category: str = None) -> List[Dict]:
        """获取所有规则"""
        query = select(NetSecurityAuditRule).where(NetSecurityAuditRule.is_active == True)
        if category:
            query = query.where(NetSecurityAuditRule.category == category)
        result = await self.db.execute(query)
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetSecurityAuditRule(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def update_rule(self, rule_id: int, rule_data: dict) -> Optional[Dict]:
        """更新规则"""
        result = await self.db.execute(select(NetSecurityAuditRule).where(NetSecurityAuditRule.id == rule_id))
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
        await self.db.execute(delete(NetSecurityAuditRule).where(NetSecurityAuditRule.id == rule_id))
        await self.db.commit()
        return True

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            audit_type: str = None, status: str = None) -> PageResponseModel:
        """获取审计任务列表"""
        query = select(NetSecurityAuditTask)
        if audit_type:
            query = query.where(NetSecurityAuditTask.audit_type == audit_type)
        if status:
            query = query.where(NetSecurityAuditTask.status == status)
        query = query.order_by(desc(NetSecurityAuditTask.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_task(self, task_data: dict) -> Dict:
        """添加审计任务"""
        task = NetSecurityAuditTask(**task_data)
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def get_result_list(self, task_id: int, page: int = 1, page_size: int = 10,
                              check_result: str = None) -> PageResponseModel:
        """获取审计结果"""
        query = select(NetSecurityAuditResult).where(NetSecurityAuditResult.task_id == task_id)
        if check_result:
            query = query.where(NetSecurityAuditResult.check_result == check_result)
        query = query.order_by(NetSecurityAuditResult.check_time)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_audit_stats(self) -> Dict:
        """获取审计统计"""
        result = await self.db.execute(
            select(NetSecurityAuditRule.category, func.count(NetSecurityAuditRule.id))
            .where(NetSecurityAuditRule.is_active == True)
            .group_by(NetSecurityAuditRule.category)
        )
        category_stats = {c: n for c, n in result.all()}

        result = await self.db.execute(
            select(NetSecurityAuditRule.compliance_standard, func.count(NetSecurityAuditRule.id))
            .where(NetSecurityAuditRule.is_active == True)
            .group_by(NetSecurityAuditRule.compliance_standard)
        )
        standard_stats = {s: n for s, n in result.all()}

        return {'category_stats': category_stats, 'standard_stats': standard_stats}

    def _rule_to_dict(self, rule: NetSecurityAuditRule) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'category': rule.category,
            'severity': rule.severity, 'check_type': rule.check_type,
            'check_content': rule.check_content, 'expected_result': rule.expected_result,
            'remediation': rule.remediation, 'compliance_standard': rule.compliance_standard,
            'is_active': rule.is_active,
        }

    def _task_to_dict(self, task: NetSecurityAuditTask) -> Dict:
        return {
            'id': task.id, 'name': task.name, 'audit_type': task.audit_type,
            'compliance_standard': task.compliance_standard, 'status': task.status,
            'total_checks': task.total_checks, 'passed_count': task.passed_count,
            'failed_count': task.failed_count,
            'compliance_score': float(task.compliance_score) if task.compliance_score else None,
            'risk_level': task.risk_level,
        }


class BaselineService:
    """网络基线服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_baseline_list(self, page: int = 1, page_size: int = 10,
                                baseline_type: str = None, vendor: str = None) -> PageResponseModel:
        """获取基线列表"""
        query = select(NetNetworkBaseline)
        if baseline_type:
            query = query.where(NetNetworkBaseline.baseline_type == baseline_type)
        if vendor:
            query = query.where(NetNetworkBaseline.vendor == vendor)
        query = query.order_by(NetNetworkBaseline.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_baselines(self, baseline_type: str = None) -> List[Dict]:
        """获取所有基线"""
        query = select(NetNetworkBaseline).where(NetNetworkBaseline.is_active == True)
        if baseline_type:
            query = query.where(NetNetworkBaseline.baseline_type == baseline_type)
        result = await self.db.execute(query)
        baselines = result.scalars().all()
        return [self._baseline_to_dict(b) for b in baselines]

    async def get_baseline_by_id(self, baseline_id: int) -> Optional[Dict]:
        """获取基线详情"""
        result = await self.db.execute(select(NetNetworkBaseline).where(NetNetworkBaseline.id == baseline_id))
        baseline = result.scalars().first()
        return self._baseline_to_dict(baseline) if baseline else None

    async def add_baseline(self, baseline_data: dict) -> Dict:
        """添加基线"""
        baseline = NetNetworkBaseline(**baseline_data)
        self.db.add(baseline)
        await self.db.flush()
        await self.db.commit()
        return self._baseline_to_dict(baseline)

    async def update_baseline(self, baseline_id: int, baseline_data: dict) -> Optional[Dict]:
        """更新基线"""
        result = await self.db.execute(select(NetNetworkBaseline).where(NetNetworkBaseline.id == baseline_id))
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
        await self.db.execute(delete(NetNetworkBaseline).where(NetNetworkBaseline.id == baseline_id))
        await self.db.commit()
        return True

    async def get_check_list(self, baseline_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取检查记录"""
        query = select(NetBaselineCheck)
        if baseline_id:
            query = query.where(NetBaselineCheck.baseline_id == baseline_id)
        query = query.order_by(desc(NetBaselineCheck.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_check(self, check_data: dict) -> Dict:
        """添加检查记录"""
        check = NetBaselineCheck(**check_data)
        self.db.add(check)
        await self.db.flush()
        await self.db.commit()
        return self._check_to_dict(check)

    def _baseline_to_dict(self, baseline: NetNetworkBaseline) -> Dict:
        return {
            'id': baseline.id, 'name': baseline.name,
            'baseline_type': baseline.baseline_type, 'vendor': baseline.vendor,
            'device_type': baseline.device_type,
            'rules': json.loads(baseline.rules) if baseline.rules else [],
            'description': baseline.description, 'version': baseline.version,
        }

    def _check_to_dict(self, check: NetBaselineCheck) -> Dict:
        return {
            'id': check.id, 'baseline_id': check.baseline_id,
            'baseline_name': check.baseline_name, 'device_id': check.device_id,
            'device_name': check.device_name, 'total_rules': check.total_rules,
            'compliant_count': check.compliant_count,
            'non_compliant_count': check.non_compliant_count,
            'compliance_rate': float(check.compliance_rate) if check.compliance_rate else None,
            'check_time': check.check_time.strftime('%Y-%m-%d %H:%M:%S') if check.check_time else None,
        }
