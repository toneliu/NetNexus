from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.policy_compliance_batch_service import (
    PolicyComplianceService, BatchConfigService, BenchmarkService,
    TopologyNodeService, DeviceHealthCheckService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class PolicyComplianceCreate(BaseModel):
    policy_name: str
    policy_type: str
    check_category: str
    severity: Optional[str] = 'medium'
    check_command: Optional[str] = None
    expected_pattern: Optional[str] = None
    remediation_command: Optional[str] = None
    compliance_standard: Optional[str] = None
    is_active: Optional[bool] = True

class BatchConfigTaskCreate(BaseModel):
    task_name: str
    config_type: str
    config_content: str
    device_ids: list
    execution_strategy: Optional[str] = 'sequential'
    rollback_on_failure: Optional[bool] = True
    pre_check: Optional[bool] = True
    post_check: Optional[bool] = True

class BenchmarkCreate(BaseModel):
    test_name: str
    test_type: str
    target_type: str
    target_id: Optional[int] = None
    target_name: Optional[str] = None
    test_config: Optional[dict] = None
    baseline_value: Optional[float] = None
    current_value: Optional[float] = None
    unit: Optional[str] = None

class TopologyNodeCreate(BaseModel):
    topology_id: Optional[int] = None
    device_id: Optional[int] = None
    node_type: str
    node_name: Optional[str] = None
    node_icon: Optional[str] = None
    position_x: Optional[float] = None
    position_y: Optional[float] = None
    width: Optional[float] = 120
    height: Optional[float] = 80
    style_config: Optional[dict] = None

class TopologyEdgeCreate(BaseModel):
    topology_id: Optional[int] = None
    source_node_id: int
    target_node_id: int
    edge_type: Optional[str] = 'physical'
    edge_label: Optional[str] = None
    bandwidth: Optional[int] = None
    utilization: Optional[float] = None

class DeviceHealthCheckCreate(BaseModel):
    device_id: int
    device_name: Optional[str] = None
    check_type: str
    check_items: Optional[dict] = None
    overall_score: Optional[float] = None
    availability_score: Optional[float] = None
    performance_score: Optional[float] = None
    security_score: Optional[float] = None
    configuration_score: Optional[float] = None
    issues_found: Optional[int] = 0
    recommendations: Optional[list] = None

# ==================== 策略合规管理 ====================

policyComplianceController = APIRouter(prefix="/network/policy-compliance", tags=["网络管理-策略合规"])

@policyComplianceController.get("/policies")
async def get_policies(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    policy_type: Optional[str] = Query(None), compliance_standard: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = PolicyComplianceService(db)
        result = await service.get_policy_list(page, page_size, policy_type, compliance_standard)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@policyComplianceController.get("/policies/all")
async def get_all_policies(policy_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = PolicyComplianceService(db)
        policies = await service.get_all_policies(policy_type)
        return ResponseUtil.success(data=policies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@policyComplianceController.get("/stats")
async def get_compliance_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = PolicyComplianceService(db)
        stats = await service.get_compliance_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@policyComplianceController.post("/policies")
@Log(title="策略合规", business_type=BusinessType.INSERT)
async def add_policy(policy: PolicyComplianceCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PolicyComplianceService(db)
        policy_data = policy.model_dump()
        policy_data['create_by'] = '管理员'
        result = await service.add_policy(policy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@policyComplianceController.put("/policies/{policy_id}")
@Log(title="策略合规", business_type=BusinessType.UPDATE)
async def update_policy(policy_id: int, policy: PolicyComplianceCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PolicyComplianceService(db)
        result = await service.update_policy(policy_id, policy.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@policyComplianceController.delete("/policies/{policy_id}")
@Log(title="策略合规", business_type=BusinessType.DELETE)
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PolicyComplianceService(db)
        await service.delete_policy(policy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@policyComplianceController.get("/executions")
async def get_executions(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PolicyComplianceService(db)
        result = await service.get_execution_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@policyComplianceController.get("/executions/{execution_id}/results")
async def get_execution_results(
    execution_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    check_result: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PolicyComplianceService(db)
        result = await service.get_result_list(execution_id, page, page_size, check_result)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 批量配置管理 ====================

batchConfigController = APIRouter(prefix="/network/batch-config", tags=["网络管理-批量配置"])

@batchConfigController.get("/list")
async def get_batch_config_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = BatchConfigService(db)
        result = await service.get_task_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchConfigController.get("/{task_id}")
async def get_batch_config(task_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigService(db)
        task = await service.get_task_by_id(task_id)
        if not task:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(data=task)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@batchConfigController.post("")
@Log(title="批量配置", business_type=BusinessType.INSERT)
async def add_batch_config(task: BatchConfigTaskCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigService(db)
        task_data = task.model_dump()
        task_data['device_ids'] = json.dumps(task_data['device_ids'])
        task_data['device_count'] = len(task.device_ids)
        task_data['create_by'] = '管理员'
        result = await service.add_task(task_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@batchConfigController.delete("/{task_id}")
@Log(title="批量配置", business_type=BusinessType.DELETE)
async def delete_batch_config(task_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BatchConfigService(db)
        await service.delete_task(task_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 基准测试管理 ====================

benchmarkController = APIRouter(prefix="/network/benchmark-test", tags=["网络管理-基准测试"])

@benchmarkController.get("/list")
async def get_benchmark_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    test_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = BenchmarkService(db)
        result = await service.get_benchmark_list(page, page_size, test_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@benchmarkController.get("/all")
async def get_all_benchmarks(db: AsyncSession = Depends(get_db)):
    try:
        service = BenchmarkService(db)
        benchmarks = await service.get_all_benchmarks()
        return ResponseUtil.success(data=benchmarks)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@benchmarkController.get("/stats")
async def get_benchmark_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = BenchmarkService(db)
        stats = await service.get_benchmark_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@benchmarkController.post("")
@Log(title="基准测试", business_type=BusinessType.INSERT)
async def add_benchmark(benchmark: BenchmarkCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BenchmarkService(db)
        benchmark_data = benchmark.model_dump()
        if benchmark_data.get('test_config'):
            benchmark_data['test_config'] = json.dumps(benchmark_data['test_config'])
        benchmark_data['create_by'] = '管理员'
        result = await service.add_benchmark(benchmark_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@benchmarkController.put("/{benchmark_id}")
@Log(title="基准测试", business_type=BusinessType.UPDATE)
async def update_benchmark(benchmark_id: int, benchmark: BenchmarkCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BenchmarkService(db)
        benchmark_data = benchmark.model_dump(exclude_unset=True)
        if benchmark_data.get('test_config'):
            benchmark_data['test_config'] = json.dumps(benchmark_data['test_config'])
        result = await service.update_benchmark(benchmark_id, benchmark_data)
        if not result:
            return ResponseUtil.error(msg="测试不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@benchmarkController.delete("/{benchmark_id}")
@Log(title="基准测试", business_type=BusinessType.DELETE)
async def delete_benchmark(benchmark_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BenchmarkService(db)
        await service.delete_benchmark(benchmark_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@benchmarkController.get("/{benchmark_id}/history")
async def get_benchmark_history(
    benchmark_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BenchmarkService(db)
        result = await service.get_history_list(benchmark_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 拓扑节点管理 ====================

topologyNodeController = APIRouter(prefix="/network/topology-node", tags=["网络管理-拓扑节点"])

@topologyNodeController.get("/nodes")
async def get_nodes(topology_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        nodes = await service.get_node_list(topology_id)
        return ResponseUtil.success(data=nodes)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyNodeController.post("/nodes")
@Log(title="拓扑节点", business_type=BusinessType.INSERT)
async def add_node(node: TopologyNodeCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        node_data = node.model_dump()
        if node_data.get('style_config'):
            node_data['style_config'] = json.dumps(node_data['style_config'])
        result = await service.add_node(node_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@topologyNodeController.put("/nodes/{node_id}")
@Log(title="拓扑节点", business_type=BusinessType.UPDATE)
async def update_node(node_id: int, node: TopologyNodeCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        node_data = node.model_dump(exclude_unset=True)
        if node_data.get('style_config'):
            node_data['style_config'] = json.dumps(node_data['style_config'])
        result = await service.update_node(node_id, node_data)
        if not result:
            return ResponseUtil.error(msg="节点不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@topologyNodeController.delete("/nodes/{node_id}")
@Log(title="拓扑节点", business_type=BusinessType.DELETE)
async def delete_node(node_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        await service.delete_node(node_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@topologyNodeController.get("/edges")
async def get_edges(topology_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        edges = await service.get_edge_list(topology_id)
        return ResponseUtil.success(data=edges)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@topologyNodeController.post("/edges")
@Log(title="拓扑边", business_type=BusinessType.INSERT)
async def add_edge(edge: TopologyEdgeCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        result = await service.add_edge(edge.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@topologyNodeController.delete("/edges/{edge_id}")
@Log(title="拓扑边", business_type=BusinessType.DELETE)
async def delete_edge(edge_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        await service.delete_edge(edge_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@topologyNodeController.get("/topology/{topology_id}")
async def get_topology_data(topology_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TopologyNodeService(db)
        data = await service.get_topology_data(topology_id)
        return ResponseUtil.success(data=data)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 设备健康检查 ====================

deviceHealthCheckController = APIRouter(prefix="/network/device-health", tags=["网络管理-设备健康"])

@deviceHealthCheckController.get("/list")
async def get_health_check_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DeviceHealthCheckService(db)
        result = await service.get_check_list(page, page_size, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceHealthCheckController.get("/device/{device_id}/latest")
async def get_latest_health_check(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceHealthCheckService(db)
        check = await service.get_latest_check(device_id)
        return ResponseUtil.success(data=check)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@deviceHealthCheckController.post("")
@Log(title="设备健康", business_type=BusinessType.INSERT)
async def add_health_check(check: DeviceHealthCheckCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DeviceHealthCheckService(db)
        check_data = check.model_dump()
        if check_data.get('check_items'):
            check_data['check_items'] = json.dumps(check_data['check_items'])
        if check_data.get('recommendations'):
            check_data['recommendations'] = json.dumps(check_data['recommendations'])
        check_data['check_by'] = '管理员'
        result = await service.add_check(check_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")
