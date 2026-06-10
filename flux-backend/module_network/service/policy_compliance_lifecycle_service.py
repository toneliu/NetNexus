from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.policy_compliance_lifecycle_entities import (
    NetSecurityPolicy, NetPolicyGroup, NetPolicyGroupRel, NetCompliancePolicy,
    NetComplianceTask, NetComplianceResult, NetIpLifecycle, NetIpHistory,
    NetOrchestration, NetOrchestrationRun, NetOrchestrationStepRun
)
from utils.page_util import PageUtil, PageResponseModel


class SecurityPolicyService:
    """安全策略服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              policy_type: str = None, status: str = None) -> PageResponseModel:
        """获取策略列表"""
        query = select(NetSecurityPolicy)
        if policy_type:
            query = query.where(NetSecurityPolicy.policy_type == policy_type)
        if status:
            query = query.where(NetSecurityPolicy.status == status)
        query = query.order_by(NetSecurityPolicy.priority)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self) -> List[Dict]:
        """获取所有策略"""
        result = await self.db.execute(
            select(NetSecurityPolicy).where(NetSecurityPolicy.status == 'active')
            .order_by(NetSecurityPolicy.priority)
        )
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加策略"""
        policy = NetSecurityPolicy(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetSecurityPolicy).where(NetSecurityPolicy.id == policy_id))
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
        await self.db.execute(delete(NetPolicyGroupRel).where(NetPolicyGroupRel.policy_id == policy_id))
        await self.db.execute(delete(NetSecurityPolicy).where(NetSecurityPolicy.id == policy_id))
        await self.db.commit()
        return True

    async def get_policy_stats(self) -> Dict:
        """获取策略统计"""
        result = await self.db.execute(
            select(NetSecurityPolicy.policy_type, func.count(NetSecurityPolicy.id))
            .where(NetSecurityPolicy.status == 'active')
            .group_by(NetSecurityPolicy.policy_type)
        )
        type_stats = {t: c for t, c in result.all()}

        result = await self.db.execute(
            select(NetSecurityPolicy.action, func.count(NetSecurityPolicy.id))
            .where(NetSecurityPolicy.status == 'active')
            .group_by(NetSecurityPolicy.action)
        )
        action_stats = {a: c for a, c in result.all()}

        return {'type_stats': type_stats, 'action_stats': action_stats}

    def _policy_to_dict(self, policy: NetSecurityPolicy) -> Dict:
        return {
            'id': policy.id, 'name': policy.name, 'policy_type': policy.policy_type,
            'priority': policy.priority, 'source_zone': policy.source_zone,
            'dest_zone': policy.dest_zone,
            'source_address': json.loads(policy.source_address) if policy.source_address else [],
            'dest_address': json.loads(policy.dest_address) if policy.dest_address else [],
            'service': json.loads(policy.service) if policy.service else [],
            'action': policy.action, 'logging': policy.logging,
            'description': policy.description, 'status': policy.status,
            'hit_count': policy.hit_count,
        }


class CompliancePolicyService:
    """合规策略服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              category: str = None, is_active: bool = None) -> PageResponseModel:
        """获取合规规则列表"""
        query = select(NetCompliancePolicy)
        if category:
            query = query.where(NetCompliancePolicy.category == category)
        if is_active is not None:
            query = query.where(NetCompliancePolicy.is_active == is_active)
        query = query.order_by(NetCompliancePolicy.category, NetCompliancePolicy.name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self, category: str = None) -> List[Dict]:
        """获取所有合规规则"""
        query = select(NetCompliancePolicy).where(NetCompliancePolicy.is_active == True)
        if category:
            query = query.where(NetCompliancePolicy.category == category)
        result = await self.db.execute(query)
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加合规规则"""
        policy = NetCompliancePolicy(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新合规规则"""
        result = await self.db.execute(select(NetCompliancePolicy).where(NetCompliancePolicy.id == policy_id))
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
        """删除合规规则"""
        await self.db.execute(delete(NetCompliancePolicy).where(NetCompliancePolicy.id == policy_id))
        await self.db.commit()
        return True

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            status: str = None) -> PageResponseModel:
        """获取检查任务列表"""
        query = select(NetComplianceTask)
        if status:
            query = query.where(NetComplianceTask.status == status)
        query = query.order_by(desc(NetComplianceTask.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_task(self, task_data: dict) -> Dict:
        """添加检查任务"""
        task = NetComplianceTask(**task_data)
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def get_result_list(self, task_id: int = None, device_id: int = None,
                              page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取检查结果列表"""
        query = select(NetComplianceResult)
        if task_id:
            query = query.where(NetComplianceResult.task_id == task_id)
        if device_id:
            query = query.where(NetComplianceResult.device_id == device_id)
        query = query.order_by(desc(NetComplianceResult.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_compliance_stats(self) -> Dict:
        """获取合规统计"""
        result = await self.db.execute(
            select(NetCompliancePolicy.category, func.count(NetCompliancePolicy.id))
            .where(NetCompliancePolicy.is_active == True)
            .group_by(NetCompliancePolicy.category)
        )
        category_stats = {c: n for c, n in result.all()}

        return {'category_stats': category_stats}

    def _policy_to_dict(self, policy: NetCompliancePolicy) -> Dict:
        return {
            'id': policy.id, 'name': policy.name, 'category': policy.category,
            'severity': policy.severity, 'check_type': policy.check_type,
            'check_command': policy.check_command, 'expected_result': policy.expected_result,
            'remediation': policy.remediation, 'auto_remediate': policy.auto_remediate,
            'is_active': policy.is_active,
        }

    def _task_to_dict(self, task: NetComplianceTask) -> Dict:
        return {
            'id': task.id, 'name': task.name, 'task_type': task.task_type,
            'status': task.status, 'total_checks': task.total_checks,
            'passed_count': task.passed_count, 'failed_count': task.failed_count,
            'duration': task.duration,
            'start_time': task.start_time.strftime('%Y-%m-%d %H:%M:%S') if task.start_time else None,
        }


class IpLifecycleService:
    """IP生命周期服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_lifecycle_list(self, page: int = 1, page_size: int = 10,
                                 lifecycle_stage: str = None, keyword: str = None) -> PageResponseModel:
        """获取IP生命周期列表"""
        query = select(NetIpLifecycle)
        if lifecycle_stage:
            query = query.where(NetIpLifecycle.lifecycle_stage == lifecycle_stage)
        if keyword:
            query = query.where(or_(
                NetIpLifecycle.ip_address.like(f"%{keyword}%"),
                NetIpLifecycle.hostname.like(f"%{keyword}%"),
                NetIpLifecycle.mac_address.like(f"%{keyword}%")
            ))
        query = query.order_by(NetIpLifecycle.ip_address)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_lifecycle_by_ip(self, ip_address: str) -> Optional[Dict]:
        """根据IP获取生命周期"""
        result = await self.db.execute(
            select(NetIpLifecycle).where(NetIpLifecycle.ip_address == ip_address)
        )
        lifecycle = result.scalars().first()
        return self._lifecycle_to_dict(lifecycle) if lifecycle else None

    async def add_lifecycle(self, lifecycle_data: dict) -> Dict:
        """添加IP生命周期"""
        lifecycle = NetIpLifecycle(**lifecycle_data)
        self.db.add(lifecycle)
        await self.db.flush()
        await self.db.commit()
        return self._lifecycle_to_dict(lifecycle)

    async def update_lifecycle(self, ip_address: str, lifecycle_data: dict) -> Optional[Dict]:
        """更新IP生命周期"""
        result = await self.db.execute(
            select(NetIpLifecycle).where(NetIpLifecycle.ip_address == ip_address)
        )
        lifecycle = result.scalars().first()
        if not lifecycle:
            return None
        for key, value in lifecycle_data.items():
            if hasattr(lifecycle, key):
                setattr(lifecycle, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._lifecycle_to_dict(lifecycle)

    async def get_lifecycle_stats(self) -> Dict:
        """获取生命周期统计"""
        result = await self.db.execute(
            select(NetIpLifecycle.lifecycle_stage, func.count(NetIpLifecycle.id))
            .group_by(NetIpLifecycle.lifecycle_stage)
        )
        stage_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(select(func.count(NetIpLifecycle.id)))
        total = result.scalar()

        return {'total': total, 'stage_stats': stage_stats}

    def _lifecycle_to_dict(self, lifecycle: NetIpLifecycle) -> Dict:
        return {
            'id': lifecycle.id, 'ip_address': lifecycle.ip_address,
            'mac_address': lifecycle.mac_address, 'hostname': lifecycle.hostname,
            'lifecycle_stage': lifecycle.lifecycle_stage,
            'assignment_type': lifecycle.assignment_type,
            'assigned_to': lifecycle.assigned_to, 'department': lifecycle.department,
            'first_seen': lifecycle.first_seen.strftime('%Y-%m-%d %H:%M:%S') if lifecycle.first_seen else None,
            'last_seen': lifecycle.last_seen.strftime('%Y-%m-%d %H:%M:%S') if lifecycle.last_seen else None,
        }


class OrchestrationService:
    """自动化编排服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_orchestration_list(self, page: int = 1, page_size: int = 10,
                                     category: str = None, is_active: bool = None) -> PageResponseModel:
        """获取编排列表"""
        query = select(NetOrchestration)
        if category:
            query = query.where(NetOrchestration.category == category)
        if is_active is not None:
            query = query.where(NetOrchestration.is_active == is_active)
        query = query.order_by(desc(NetOrchestration.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_orchestrations(self) -> List[Dict]:
        """获取所有编排"""
        result = await self.db.execute(
            select(NetOrchestration).where(NetOrchestration.is_active == True)
        )
        orchestrations = result.scalars().all()
        return [self._orchestration_to_dict(o) for o in orchestrations]

    async def get_orchestration_by_id(self, orchestration_id: int) -> Optional[Dict]:
        """获取编排详情"""
        result = await self.db.execute(
            select(NetOrchestration).where(NetOrchestration.id == orchestration_id)
        )
        orchestration = result.scalars().first()
        return self._orchestration_to_dict(orchestration) if orchestration else None

    async def add_orchestration(self, orchestration_data: dict) -> Dict:
        """添加编排"""
        orchestration = NetOrchestration(**orchestration_data)
        self.db.add(orchestration)
        await self.db.flush()
        await self.db.commit()
        return self._orchestration_to_dict(orchestration)

    async def update_orchestration(self, orchestration_id: int, orchestration_data: dict) -> Optional[Dict]:
        """更新编排"""
        result = await self.db.execute(
            select(NetOrchestration).where(NetOrchestration.id == orchestration_id)
        )
        orchestration = result.scalars().first()
        if not orchestration:
            return None
        for key, value in orchestration_data.items():
            if hasattr(orchestration, key):
                setattr(orchestration, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._orchestration_to_dict(orchestration)

    async def delete_orchestration(self, orchestration_id: int) -> bool:
        """删除编排"""
        await self.db.execute(delete(NetOrchestrationRun).where(NetOrchestrationRun.orchestration_id == orchestration_id))
        await self.db.execute(delete(NetOrchestration).where(NetOrchestration.id == orchestration_id))
        await self.db.commit()
        return True

    async def start_run(self, orchestration_id: int, input_data: dict = None, execute_by: str = None) -> Dict:
        """开始执行编排"""
        result = await self.db.execute(
            select(NetOrchestration).where(NetOrchestration.id == orchestration_id)
        )
        orchestration = result.scalars().first()
        if not orchestration:
            raise ValueError("编排不存在")

        steps = json.loads(orchestration.workflow_steps) if orchestration.workflow_steps else []

        run = NetOrchestrationRun(
            orchestration_id=orchestration_id,
            input_data=json.dumps(input_data) if input_data else None,
            status='running',
            total_steps=len(steps),
            start_time=datetime.utcnow(),
            execute_by=execute_by
        )
        self.db.add(run)
        await self.db.flush()

        # 创建步骤记录
        for i, step in enumerate(steps):
            step_run = NetOrchestrationStepRun(
                run_id=run.id,
                step_index=i,
                step_name=step.get('name'),
                step_type=step.get('type'),
                status='pending'
            )
            self.db.add(step_run)

        await self.db.commit()
        return self._run_to_dict(run)

    async def get_run_list(self, orchestration_id: int = None, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetOrchestrationRun)
        if orchestration_id:
            query = query.where(NetOrchestrationRun.orchestration_id == orchestration_id)
        query = query.order_by(desc(NetOrchestrationRun.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_run_details(self, run_id: int) -> Dict:
        """获取执行详情"""
        result = await self.db.execute(select(NetOrchestrationRun).where(NetOrchestrationRun.id == run_id))
        run = result.scalars().first()
        if not run:
            raise ValueError("执行记录不存在")

        result = await self.db.execute(
            select(NetOrchestrationStepRun).where(NetOrchestrationStepRun.run_id == run_id)
            .order_by(NetOrchestrationStepRun.step_index)
        )
        steps = result.scalars().all()

        return {
            'run': self._run_to_dict(run),
            'steps': [self._step_to_dict(s) for s in steps]
        }

    def _orchestration_to_dict(self, orchestration: NetOrchestration) -> Dict:
        return {
            'id': orchestration.id, 'name': orchestration.name,
            'description': orchestration.description, 'category': orchestration.category,
            'workflow_steps': json.loads(orchestration.workflow_steps) if orchestration.workflow_steps else [],
            'input_schema': json.loads(orchestration.input_schema) if orchestration.input_schema else None,
            'timeout_seconds': orchestration.timeout_seconds,
            'is_active': orchestration.is_active, 'version': orchestration.version,
        }

    def _run_to_dict(self, run: NetOrchestrationRun) -> Dict:
        return {
            'id': run.id, 'orchestration_id': run.orchestration_id,
            'run_name': run.run_name,
            'input_data': json.loads(run.input_data) if run.input_data else None,
            'output_data': json.loads(run.output_data) if run.output_data else None,
            'status': run.status, 'current_step': run.current_step,
            'total_steps': run.total_steps,
            'start_time': run.start_time.strftime('%Y-%m-%d %H:%M:%S') if run.start_time else None,
            'end_time': run.end_time.strftime('%Y-%m-%d %H:%M:%S') if run.end_time else None,
            'duration': run.duration, 'error_msg': run.error_msg,
            'execute_by': run.execute_by,
        }

    def _step_to_dict(self, step: NetOrchestrationStepRun) -> Dict:
        return {
            'id': step.id, 'step_index': step.step_index,
            'step_name': step.step_name, 'step_type': step.step_type,
            'status': step.status, 'output_data': step.output_data,
            'error_msg': step.error_msg, 'duration': step.duration,
        }
