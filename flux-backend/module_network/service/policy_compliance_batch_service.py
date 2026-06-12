from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

from module_network.entity.policy_compliance_batch_entities import (
    NetPolicyCompliance, NetComplianceExecution, NetComplianceResultDetail,
    NetBatchConfigTask, NetPolicyBatchConfigDetail, NetPerformanceBenchmark,
    NetBenchmarkHistory, NetFirmwareComparison, NetTopologyNode, NetTopologyEdge,
    NetConfigSnapshotEnhanced, NetDeviceHealthCheck
)
from utils.page_util import PageUtil, PageResponseModel


class PolicyComplianceService:
    """策略合规服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_policy_list(self, page: int = 1, page_size: int = 10,
                              policy_type: str = None, compliance_standard: str = None) -> PageResponseModel:
        """获取策略列表"""
        query = select(NetPolicyCompliance)
        if policy_type:
            query = query.where(NetPolicyCompliance.policy_type == policy_type)
        if compliance_standard:
            query = query.where(NetPolicyCompliance.compliance_standard == compliance_standard)
        query = query.order_by(NetPolicyCompliance.check_category, NetPolicyCompliance.policy_name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_policies(self, policy_type: str = None) -> List[Dict]:
        """获取所有策略"""
        query = select(NetPolicyCompliance).where(NetPolicyCompliance.is_active == True)
        if policy_type:
            query = query.where(NetPolicyCompliance.policy_type == policy_type)
        result = await self.db.execute(query)
        policies = result.scalars().all()
        return [self._policy_to_dict(p) for p in policies]

    async def add_policy(self, policy_data: dict) -> Dict:
        """添加策略"""
        policy = NetPolicyCompliance(**policy_data)
        self.db.add(policy)
        await self.db.flush()
        await self.db.commit()
        return self._policy_to_dict(policy)

    async def update_policy(self, policy_id: int, policy_data: dict) -> Optional[Dict]:
        """更新策略"""
        result = await self.db.execute(select(NetPolicyCompliance).where(NetPolicyCompliance.id == policy_id))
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
        await self.db.execute(delete(NetPolicyCompliance).where(NetPolicyCompliance.id == policy_id))
        await self.db.commit()
        return True

    async def get_execution_list(self, page: int = 1, page_size: int = 10,
                                 status: str = None) -> PageResponseModel:
        """获取执行记录"""
        query = select(NetComplianceExecution)
        if status:
            query = query.where(NetComplianceExecution.status == status)
        query = query.order_by(desc(NetComplianceExecution.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_execution(self, execution_data: dict) -> Dict:
        """添加执行记录"""
        execution = NetComplianceExecution(**execution_data)
        self.db.add(execution)
        await self.db.flush()
        await self.db.commit()
        return self._execution_to_dict(execution)

    async def get_result_list(self, execution_id: int, page: int = 1, page_size: int = 10,
                              check_result: str = None) -> PageResponseModel:
        """获取结果列表"""
        query = select(NetComplianceResultDetail).where(NetComplianceResultDetail.execution_id == execution_id)
        if check_result:
            query = query.where(NetComplianceResultDetail.check_result == check_result)
        query = query.order_by(NetComplianceResultDetail.check_time)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_compliance_stats(self) -> Dict:
        """获取合规统计"""
        result = await self.db.execute(
            select(NetPolicyCompliance.compliance_standard, func.count(NetPolicyCompliance.id))
            .where(NetPolicyCompliance.is_active == True)
            .group_by(NetPolicyCompliance.compliance_standard)
        )
        standard_stats = {s: c for s, c in result.all()}

        result = await self.db.execute(
            select(NetPolicyCompliance.check_category, func.count(NetPolicyCompliance.id))
            .where(NetPolicyCompliance.is_active == True)
            .group_by(NetPolicyCompliance.check_category)
        )
        category_stats = {c: n for c, n in result.all()}

        return {'standard_stats': standard_stats, 'category_stats': category_stats}

    def _policy_to_dict(self, policy: NetPolicyCompliance) -> Dict:
        return {
            'id': policy.id, 'policy_name': policy.policy_name,
            'policy_type': policy.policy_type, 'check_category': policy.check_category,
            'severity': policy.severity, 'check_command': policy.check_command,
            'expected_pattern': policy.expected_pattern,
            'remediation_command': policy.remediation_command,
            'compliance_standard': policy.compliance_standard,
            'is_active': policy.is_active,
        }

    def _execution_to_dict(self, execution: NetComplianceExecution) -> Dict:
        return {
            'id': execution.id, 'execution_name': execution.execution_name,
            'compliance_standard': execution.compliance_standard,
            'total_checks': execution.total_checks, 'passed_checks': execution.passed_checks,
            'failed_checks': execution.failed_checks,
            'compliance_score': float(execution.compliance_score) if execution.compliance_score else None,
            'status': execution.status,
            'start_time': execution.start_time.strftime('%Y-%m-%d %H:%M:%S') if execution.start_time else None,
            'end_time': execution.end_time.strftime('%Y-%m-%d %H:%M:%S') if execution.end_time else None,
        }


class BatchConfigService:
    """批量配置服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_task_list(self, page: int = 1, page_size: int = 10,
                            status: str = None) -> PageResponseModel:
        """获取任务列表"""
        query = select(NetBatchConfigTask)
        if status:
            query = query.where(NetBatchConfigTask.status == status)
        query = query.order_by(desc(NetBatchConfigTask.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_task_by_id(self, task_id: int) -> Optional[Dict]:
        """获取任务详情"""
        result = await self.db.execute(select(NetBatchConfigTask).where(NetBatchConfigTask.id == task_id))
        task = result.scalars().first()
        if not task:
            return None

        task_dict = self._task_to_dict(task)

        # 获取详情
        result = await self.db.execute(
            select(NetPolicyBatchConfigDetail).where(NetPolicyBatchConfigDetail.task_id == task_id)
        )
        details = result.scalars().all()
        task_dict['details'] = [self._detail_to_dict(d) for d in details]

        return task_dict

    async def add_task(self, task_data: dict) -> Dict:
        """添加任务"""
        task = NetBatchConfigTask(**task_data)
        self.db.add(task)
        await self.db.flush()
        await self.db.commit()
        return self._task_to_dict(task)

    async def update_task(self, task_id: int, task_data: dict) -> Optional[Dict]:
        """更新任务"""
        result = await self.db.execute(select(NetBatchConfigTask).where(NetBatchConfigTask.id == task_id))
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
        await self.db.execute(delete(NetPolicyBatchConfigDetail).where(NetPolicyBatchConfigDetail.task_id == task_id))
        await self.db.execute(delete(NetBatchConfigTask).where(NetBatchConfigTask.id == task_id))
        await self.db.commit()
        return True

    def _task_to_dict(self, task: NetBatchConfigTask) -> Dict:
        return {
            'id': task.id, 'task_name': task.task_name, 'config_type': task.config_type,
            'config_content': task.config_content, 'device_count': task.device_count,
            'execution_strategy': task.execution_strategy,
            'rollback_on_failure': task.rollback_on_failure,
            'status': task.status, 'success_count': task.success_count,
            'failed_count': task.failed_count,
            'start_time': task.start_time.strftime('%Y-%m-%d %H:%M:%S') if task.start_time else None,
            'end_time': task.end_time.strftime('%Y-%m-%d %H:%M:%S') if task.end_time else None,
        }

    def _detail_to_dict(self, detail: NetPolicyBatchConfigDetail) -> Dict:
        return {
            'id': detail.id, 'task_id': detail.task_id, 'device_id': detail.device_id,
            'device_name': detail.device_name, 'device_ip': detail.device_ip,
            'status': detail.status, 'output': detail.output, 'error_msg': detail.error_msg,
        }


class BenchmarkService:
    """基准测试服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_benchmark_list(self, page: int = 1, page_size: int = 10,
                                 test_type: str = None) -> PageResponseModel:
        """获取基准测试列表"""
        query = select(NetPerformanceBenchmark)
        if test_type:
            query = query.where(NetPerformanceBenchmark.test_type == test_type)
        query = query.order_by(NetPerformanceBenchmark.test_name)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_benchmarks(self) -> List[Dict]:
        """获取所有基准测试"""
        result = await self.db.execute(select(NetPerformanceBenchmark))
        benchmarks = result.scalars().all()
        return [self._benchmark_to_dict(b) for b in benchmarks]

    async def add_benchmark(self, benchmark_data: dict) -> Dict:
        """添加基准测试"""
        benchmark = NetPerformanceBenchmark(**benchmark_data)
        self.db.add(benchmark)
        await self.db.flush()
        await self.db.commit()
        return self._benchmark_to_dict(benchmark)

    async def update_benchmark(self, benchmark_id: int, benchmark_data: dict) -> Optional[Dict]:
        """更新基准测试"""
        result = await self.db.execute(select(NetPerformanceBenchmark).where(NetPerformanceBenchmark.id == benchmark_id))
        benchmark = result.scalars().first()
        if not benchmark:
            return None
        for key, value in benchmark_data.items():
            if hasattr(benchmark, key):
                setattr(benchmark, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._benchmark_to_dict(benchmark)

    async def delete_benchmark(self, benchmark_id: int) -> bool:
        """删除基准测试"""
        await self.db.execute(delete(NetBenchmarkHistory).where(NetBenchmarkHistory.benchmark_id == benchmark_id))
        await self.db.execute(delete(NetPerformanceBenchmark).where(NetPerformanceBenchmark.id == benchmark_id))
        await self.db.commit()
        return True

    async def add_history(self, history_data: dict) -> Dict:
        """添加历史记录"""
        history = NetBenchmarkHistory(**history_data)
        self.db.add(history)
        await self.db.flush()
        await self.db.commit()
        return self._history_to_dict(history)

    async def get_history_list(self, benchmark_id: int, page: int = 1, page_size: int = 10) -> PageResponseModel:
        """获取历史记录"""
        query = select(NetBenchmarkHistory).where(NetBenchmarkHistory.benchmark_id == benchmark_id)
        query = query.order_by(desc(NetBenchmarkHistory.test_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_benchmark_stats(self) -> Dict:
        """获取基准测试统计"""
        result = await self.db.execute(
            select(NetPerformanceBenchmark.test_type, func.count(NetPerformanceBenchmark.id))
            .group_by(NetPerformanceBenchmark.test_type)
        )
        type_stats = {t: c for t, c in result.all()}
        return {'type_stats': type_stats}

    def _benchmark_to_dict(self, benchmark: NetPerformanceBenchmark) -> Dict:
        return {
            'id': benchmark.id, 'test_name': benchmark.test_name,
            'test_type': benchmark.test_type, 'target_type': benchmark.target_type,
            'target_name': benchmark.target_name,
            'baseline_value': float(benchmark.baseline_value) if benchmark.baseline_value else None,
            'current_value': float(benchmark.current_value) if benchmark.current_value else None,
            'unit': benchmark.unit,
            'deviation': float(benchmark.deviation) if benchmark.deviation else None,
        }

    def _history_to_dict(self, history: NetBenchmarkHistory) -> Dict:
        return {
            'id': history.id, 'benchmark_id': history.benchmark_id,
            'test_value': float(history.test_value) if history.test_value else None,
            'deviation': float(history.deviation) if history.deviation else None,
            'is_anomaly': history.is_anomaly,
            'test_time': history.test_time.strftime('%Y-%m-%d %H:%M:%S') if history.test_time else None,
        }


class TopologyNodeService:
    """拓扑节点服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_node_list(self, topology_id: int = None) -> List[Dict]:
        """获取节点列表"""
        query = select(NetTopologyNode)
        if topology_id:
            query = query.where(NetTopologyNode.topology_id == topology_id)
        query = query.order_by(NetTopologyNode.node_name)
        result = await self.db.execute(query)
        nodes = result.scalars().all()
        return [self._node_to_dict(n) for n in nodes]

    async def add_node(self, node_data: dict) -> Dict:
        """添加节点"""
        node = NetTopologyNode(**node_data)
        self.db.add(node)
        await self.db.flush()
        await self.db.commit()
        return self._node_to_dict(node)

    async def update_node(self, node_id: int, node_data: dict) -> Optional[Dict]:
        """更新节点"""
        result = await self.db.execute(select(NetTopologyNode).where(NetTopologyNode.id == node_id))
        node = result.scalars().first()
        if not node:
            return None
        for key, value in node_data.items():
            if hasattr(node, key):
                setattr(node, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._node_to_dict(node)

    async def delete_node(self, node_id: int) -> bool:
        """删除节点"""
        await self.db.execute(delete(NetTopologyEdge).where(
            or_(NetTopologyEdge.source_node_id == node_id, NetTopologyEdge.target_node_id == node_id)
        ))
        await self.db.execute(delete(NetTopologyNode).where(NetTopologyNode.id == node_id))
        await self.db.commit()
        return True

    async def get_edge_list(self, topology_id: int = None) -> List[Dict]:
        """获取边列表"""
        query = select(NetTopologyEdge)
        if topology_id:
            query = query.where(NetTopologyEdge.topology_id == topology_id)
        result = await self.db.execute(query)
        edges = result.scalars().all()
        return [self._edge_to_dict(e) for e in edges]

    async def add_edge(self, edge_data: dict) -> Dict:
        """添加边"""
        edge = NetTopologyEdge(**edge_data)
        self.db.add(edge)
        await self.db.flush()
        await self.db.commit()
        return self._edge_to_dict(edge)

    async def delete_edge(self, edge_id: int) -> bool:
        """删除边"""
        await self.db.execute(delete(NetTopologyEdge).where(NetTopologyEdge.id == edge_id))
        await self.db.commit()
        return True

    async def get_topology_data(self, topology_id: int) -> Dict:
        """获取拓扑数据"""
        nodes = await self.get_node_list(topology_id)
        edges = await self.get_edge_list(topology_id)
        return {'nodes': nodes, 'edges': edges}

    def _node_to_dict(self, node: NetTopologyNode) -> Dict:
        return {
            'id': node.id, 'topology_id': node.topology_id,
            'device_id': node.device_id, 'node_type': node.node_type,
            'node_name': node.node_name, 'node_icon': node.node_icon,
            'position_x': float(node.position_x) if node.position_x else None,
            'position_y': float(node.position_y) if node.position_y else None,
            'width': float(node.width) if node.width else 120,
            'height': float(node.height) if node.height else 80,
            'status': node.status,
        }

    def _edge_to_dict(self, edge: NetTopologyEdge) -> Dict:
        return {
            'id': edge.id, 'topology_id': edge.topology_id,
            'source_node_id': edge.source_node_id,
            'target_node_id': edge.target_node_id,
            'edge_type': edge.edge_type, 'edge_label': edge.edge_label,
            'bandwidth': edge.bandwidth,
            'utilization': float(edge.utilization) if edge.utilization else None,
            'status': edge.status,
        }


class DeviceHealthCheckService:
    """设备健康检查服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_check_list(self, page: int = 1, page_size: int = 10,
                             device_id: int = None) -> PageResponseModel:
        """获取检查记录"""
        query = select(NetDeviceHealthCheck)
        if device_id:
            query = query.where(NetDeviceHealthCheck.device_id == device_id)
        query = query.order_by(desc(NetDeviceHealthCheck.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_check(self, check_data: dict) -> Dict:
        """添加检查记录"""
        check = NetDeviceHealthCheck(**check_data)
        self.db.add(check)
        await self.db.flush()
        await self.db.commit()
        return self._check_to_dict(check)

    async def get_latest_check(self, device_id: int) -> Optional[Dict]:
        """获取最新检查"""
        result = await self.db.execute(
            select(NetDeviceHealthCheck)
            .where(NetDeviceHealthCheck.device_id == device_id)
            .order_by(desc(NetDeviceHealthCheck.check_time))
            .limit(1)
        )
        check = result.scalars().first()
        return self._check_to_dict(check) if check else None

    def _check_to_dict(self, check: NetDeviceHealthCheck) -> Dict:
        return {
            'id': check.id, 'device_id': check.device_id,
            'device_name': check.device_name, 'check_type': check.check_type,
            'overall_score': float(check.overall_score) if check.overall_score else None,
            'availability_score': float(check.availability_score) if check.availability_score else None,
            'performance_score': float(check.performance_score) if check.performance_score else None,
            'security_score': float(check.security_score) if check.security_score else None,
            'configuration_score': float(check.configuration_score) if check.configuration_score else None,
            'issues_found': check.issues_found,
            'check_time': check.check_time.strftime('%Y-%m-%d %H:%M:%S') if check.check_time else None,
        }
