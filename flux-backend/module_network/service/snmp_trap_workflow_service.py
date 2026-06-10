from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import json

from module_network.entity.snmp_trap_workflow_entities import (
    SnmpTrap, ConfigTemplate, Workflow, WorkflowRun, WorkflowStepRun,
    PerformanceData, EventLog
)
from utils.page_util import PageUtil, PageResponseModel


class SnmpTrapService:
    """SNMP Trap服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_trap_list(self, page: int = 1, page_size: int = 10,
                            source_ip: str = None, trap_type: str = None,
                            severity: str = None, hours: int = 24) -> PageResponseModel:
        """获取Trap列表"""
        query = select(SnmpTrap)
        start_time = datetime.utcnow() - timedelta(hours=hours)
        query = query.where(SnmpTrap.timestamp >= start_time)

        if source_ip:
            query = query.where(SnmpTrap.source_ip == source_ip)
        if trap_type:
            query = query.where(SnmpTrap.trap_type == trap_type)
        if severity:
            query = query.where(SnmpTrap.severity == severity)

        query = query.order_by(desc(SnmpTrap.timestamp))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_trap(self, trap_data: dict) -> Dict:
        """添加Trap记录"""
        trap = SnmpTrap(**trap_data)
        self.db.add(trap)
        await self.db.flush()
        await self.db.commit()
        return self._trap_to_dict(trap)

    async def get_trap_stats(self, hours: int = 24) -> Dict:
        """获取Trap统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)

        # 总数
        result = await self.db.execute(
            select(func.count(SnmpTrap.id)).where(SnmpTrap.timestamp >= start_time)
        )
        total = result.scalar()

        # 按类型统计
        result = await self.db.execute(
            select(SnmpTrap.trap_type, func.count(SnmpTrap.id))
            .where(SnmpTrap.timestamp >= start_time)
            .group_by(SnmpTrap.trap_type)
        )
        type_stats = {t: c for t, c in result.all()}

        # 按严重程度统计
        result = await self.db.execute(
            select(SnmpTrap.severity, func.count(SnmpTrap.id))
            .where(SnmpTrap.timestamp >= start_time)
            .group_by(SnmpTrap.severity)
        )
        severity_stats = {s: c for s, c in result.all()}

        return {
            'total': total,
            'type_stats': type_stats,
            'severity_stats': severity_stats
        }

    def _trap_to_dict(self, trap: SnmpTrap) -> Dict:
        return {
            'id': trap.id,
            'source_ip': trap.source_ip,
            'trap_oid': trap.trap_oid,
            'trap_type': trap.trap_type,
            'severity': trap.severity,
            'timestamp': trap.timestamp.strftime('%Y-%m-%d %H:%M:%S') if trap.timestamp else None,
            'parsed_data': json.loads(trap.parsed_data) if trap.parsed_data else None,
            'device_id': trap.device_id,
            'is_processed': trap.is_processed,
        }


class ConfigTemplateService:
    """配置模板服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_template_list(self, page: int = 1, page_size: int = 10,
                                template_type: str = None, device_type: str = None) -> PageResponseModel:
        """获取模板列表"""
        query = select(ConfigTemplate)
        if template_type:
            query = query.where(ConfigTemplate.template_type == template_type)
        if device_type:
            query = query.where(ConfigTemplate.device_type == device_type)
        query = query.order_by(desc(ConfigTemplate.use_count), desc(ConfigTemplate.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_templates(self, template_type: str = None) -> List[Dict]:
        """获取所有模板"""
        query = select(ConfigTemplate).where(ConfigTemplate.is_public == True)
        if template_type:
            query = query.where(ConfigTemplate.template_type == template_type)
        query = query.order_by(ConfigTemplate.name)
        result = await self.db.execute(query)
        templates = result.scalars().all()
        return [self._template_to_dict(t) for t in templates]

    async def get_template_by_id(self, template_id: int) -> Optional[Dict]:
        """获取模板详情"""
        result = await self.db.execute(
            select(ConfigTemplate).where(ConfigTemplate.id == template_id)
        )
        template = result.scalars().first()
        if template:
            return self._template_to_dict(template)
        return None

    async def add_template(self, template_data: dict) -> Dict:
        """添加模板"""
        template = ConfigTemplate(**template_data)
        self.db.add(template)
        await self.db.flush()
        await self.db.commit()
        return self._template_to_dict(template)

    async def update_template(self, template_id: int, template_data: dict) -> Optional[Dict]:
        """更新模板"""
        result = await self.db.execute(
            select(ConfigTemplate).where(ConfigTemplate.id == template_id)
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
            delete(ConfigTemplate).where(ConfigTemplate.id == template_id)
        )
        await self.db.commit()
        return True

    async def render_template(self, template_id: int, variables: dict) -> str:
        """渲染模板"""
        template = await self.get_template_by_id(template_id)
        if not template:
            raise ValueError("模板不存在")

        content = template['content']
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))

        # 更新使用次数
        await self.db.execute(
            update(ConfigTemplate).where(ConfigTemplate.id == template_id)
            .values(use_count=ConfigTemplate.use_count + 1)
        )
        await self.db.commit()

        return content

    def _template_to_dict(self, template: ConfigTemplate) -> Dict:
        return {
            'id': template.id,
            'name': template.name,
            'template_type': template.template_type,
            'device_type': template.device_type,
            'plugin_id': template.plugin_id,
            'content': template.content,
            'variables': json.loads(template.variables) if template.variables else [],
            'description': template.description,
            'is_public': template.is_public,
            'use_count': template.use_count,
            'create_by': template.create_by,
            'create_time': template.create_time.strftime('%Y-%m-%d %H:%M:%S') if template.create_time else None,
        }


class WorkflowService:
    """工作流服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_workflow_list(self, page: int = 1, page_size: int = 10,
                                trigger_type: str = None, is_active: bool = None) -> PageResponseModel:
        """获取工作流列表"""
        query = select(Workflow)
        if trigger_type:
            query = query.where(Workflow.trigger_type == trigger_type)
        if is_active is not None:
            query = query.where(Workflow.is_active == is_active)
        query = query.order_by(desc(Workflow.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_workflows(self) -> List[Dict]:
        """获取所有工作流"""
        result = await self.db.execute(
            select(Workflow).where(Workflow.is_active == True).order_by(Workflow.name)
        )
        workflows = result.scalars().all()
        return [self._workflow_to_dict(w) for w in workflows]

    async def get_workflow_by_id(self, workflow_id: int) -> Optional[Dict]:
        """获取工作流详情"""
        result = await self.db.execute(
            select(Workflow).where(Workflow.id == workflow_id)
        )
        workflow = result.scalars().first()
        if workflow:
            return self._workflow_to_dict(workflow)
        return None

    async def add_workflow(self, workflow_data: dict) -> Dict:
        """添加工作流"""
        workflow = Workflow(**workflow_data)
        self.db.add(workflow)
        await self.db.flush()
        await self.db.commit()
        return self._workflow_to_dict(workflow)

    async def update_workflow(self, workflow_id: int, workflow_data: dict) -> Optional[Dict]:
        """更新工作流"""
        result = await self.db.execute(
            select(Workflow).where(Workflow.id == workflow_id)
        )
        workflow = result.scalars().first()
        if not workflow:
            return None

        for key, value in workflow_data.items():
            if hasattr(workflow, key):
                setattr(workflow, key, value)

        await self.db.flush()
        await self.db.commit()
        return self._workflow_to_dict(workflow)

    async def delete_workflow(self, workflow_id: int) -> bool:
        """删除工作流"""
        await self.db.execute(
            delete(Workflow).where(Workflow.id == workflow_id)
        )
        await self.db.commit()
        return True

    async def start_workflow_run(self, workflow_id: int, trigger_by: str = None) -> Dict:
        """启动工作流执行"""
        workflow = await self.get_workflow_by_id(workflow_id)
        if not workflow:
            raise ValueError("工作流不存在")

        # 创建执行记录
        run = WorkflowRun(
            workflow_id=workflow_id,
            status='running',
            trigger_type='manual',
            trigger_by=trigger_by
        )
        self.db.add(run)
        await self.db.flush()

        # 创建步骤记录
        steps = workflow['steps']
        for i, step in enumerate(steps):
            step_run = WorkflowStepRun(
                run_id=run.id,
                step_index=i,
                step_name=step.get('name'),
                step_type=step.get('type'),
                status='pending'
            )
            self.db.add(step_run)

        await self.db.commit()

        # 更新工作流执行次数
        await self.db.execute(
            update(Workflow).where(Workflow.id == workflow_id)
            .values(
                run_count=Workflow.run_count + 1,
                last_run_time=datetime.utcnow()
            )
        )
        await self.db.commit()

        return self._run_to_dict(run)

    async def get_run_list(self, workflow_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行记录列表"""
        query = select(WorkflowRun)
        if workflow_id:
            query = query.where(WorkflowRun.workflow_id == workflow_id)
        query = query.order_by(desc(WorkflowRun.start_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_run_details(self, run_id: int) -> Dict:
        """获取执行详情"""
        # 获取执行记录
        result = await self.db.execute(
            select(WorkflowRun).where(WorkflowRun.id == run_id)
        )
        run = result.scalars().first()
        if not run:
            raise ValueError("执行记录不存在")

        # 获取步骤详情
        result = await self.db.execute(
            select(WorkflowStepRun).where(WorkflowStepRun.run_id == run_id)
            .order_by(WorkflowStepRun.step_index)
        )
        steps = result.scalars().all()

        return {
            'run': self._run_to_dict(run),
            'steps': [self._step_to_dict(s) for s in steps]
        }

    def _workflow_to_dict(self, workflow: Workflow) -> Dict:
        return {
            'id': workflow.id,
            'name': workflow.name,
            'description': workflow.description,
            'trigger_type': workflow.trigger_type,
            'trigger_config': json.loads(workflow.trigger_config) if workflow.trigger_config else None,
            'steps': json.loads(workflow.steps) if workflow.steps else [],
            'is_active': workflow.is_active,
            'last_run_time': workflow.last_run_time.strftime('%Y-%m-%d %H:%M:%S') if workflow.last_run_time else None,
            'run_count': workflow.run_count,
            'create_time': workflow.create_time.strftime('%Y-%m-%d %H:%M:%S') if workflow.create_time else None,
        }

    def _run_to_dict(self, run: WorkflowRun) -> Dict:
        return {
            'id': run.id,
            'workflow_id': run.workflow_id,
            'status': run.status,
            'start_time': run.start_time.strftime('%Y-%m-%d %H:%M:%S') if run.start_time else None,
            'end_time': run.end_time.strftime('%Y-%m-%d %H:%M:%S') if run.end_time else None,
            'duration': run.duration,
            'trigger_type': run.trigger_type,
            'trigger_by': run.trigger_by,
            'error_msg': run.error_msg,
        }

    def _step_to_dict(self, step: WorkflowStepRun) -> Dict:
        return {
            'id': step.id,
            'step_index': step.step_index,
            'step_name': step.step_name,
            'step_type': step.step_type,
            'status': step.status,
            'output_data': step.output_data,
            'error_msg': step.error_msg,
            'duration': step.duration,
        }


class PerformanceService:
    """性能监控服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def add_performance_data(self, data: dict):
        """添加性能数据"""
        perf = PerformanceData(**data)
        self.db.add(perf)
        await self.db.flush()

    async def batch_add_performance(self, data_list: List[dict]):
        """批量添加性能数据"""
        for data in data_list:
            await self.add_performance_data(data)
        await self.db.commit()

    async def get_performance_data(self, device_id: int, metric_type: str,
                                   hours: int = 24) -> List[Dict]:
        """获取性能数据"""
        start_time = datetime.utcnow() - timedelta(hours=hours)
        result = await self.db.execute(
            select(PerformanceData)
            .where(and_(
                PerformanceData.device_id == device_id,
                PerformanceData.metric_type == metric_type,
                PerformanceData.collect_time >= start_time
            ))
            .order_by(PerformanceData.collect_time)
        )
        data = result.scalars().all()
        return [self._perf_to_dict(d) for d in data]

    async def get_latest_performance(self, device_id: int) -> Dict:
        """获取设备最新性能数据"""
        metrics = ['cpu', 'memory', 'bandwidth', 'latency']
        result = {}
        for metric in metrics:
            res = await self.db.execute(
                select(PerformanceData)
                .where(and_(
                    PerformanceData.device_id == device_id,
                    PerformanceData.metric_type == metric
                ))
                .order_by(desc(PerformanceData.collect_time))
                .limit(1)
            )
            perf = res.scalars().first()
            if perf:
                result[metric] = self._perf_to_dict(perf)
        return result

    def _perf_to_dict(self, perf: PerformanceData) -> Dict:
        return {
            'id': perf.id,
            'device_id': perf.device_id,
            'metric_type': perf.metric_type,
            'metric_value': float(perf.metric_value) if perf.metric_value else None,
            'metric_unit': perf.metric_unit,
            'collect_time': perf.collect_time.strftime('%Y-%m-%d %H:%M:%S') if perf.collect_time else None,
        }


class EventLogService:
    """事件日志服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_event_list(self, page: int = 1, page_size: int = 10,
                             event_type: str = None, severity: str = None,
                             device_id: int = None) -> PageResponseModel:
        """获取事件列表"""
        query = select(EventLog)
        if event_type:
            query = query.where(EventLog.event_type == event_type)
        if severity:
            query = query.where(EventLog.severity == severity)
        if device_id:
            query = query.where(EventLog.device_id == device_id)
        query = query.order_by(desc(EventLog.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_event(self, event_data: dict) -> Dict:
        """添加事件"""
        event = EventLog(**event_data)
        self.db.add(event)
        await self.db.flush()
        await self.db.commit()
        return self._event_to_dict(event)

    async def get_event_stats(self, hours: int = 24) -> Dict:
        """获取事件统计"""
        start_time = datetime.utcnow() - timedelta(hours=hours)

        result = await self.db.execute(
            select(func.count(EventLog.id)).where(EventLog.create_time >= start_time)
        )
        total = result.scalar()

        result = await self.db.execute(
            select(EventLog.severity, func.count(EventLog.id))
            .where(EventLog.create_time >= start_time)
            .group_by(EventLog.severity)
        )
        severity_stats = {s: c for s, c in result.all()}

        return {
            'total': total,
            'severity_stats': severity_stats
        }

    def _event_to_dict(self, event: EventLog) -> Dict:
        return {
            'id': event.id,
            'event_type': event.event_type,
            'event_source': event.event_source,
            'device_id': event.device_id,
            'device_ip': event.device_ip,
            'title': event.title,
            'content': event.content,
            'severity': event.severity,
            'is_read': event.is_read,
            'create_time': event.create_time.strftime('%Y-%m-%d %H:%M:%S') if event.create_time else None,
        }
