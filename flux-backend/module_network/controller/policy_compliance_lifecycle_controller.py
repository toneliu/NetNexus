from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.policy_compliance_lifecycle_service import (
    SecurityPolicyService, CompliancePolicyService, IpLifecycleService, OrchestrationService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class SecurityPolicyCreate(BaseModel):
    name: str
    policy_type: str
    priority: Optional[int] = 0
    source_zone: Optional[str] = None
    dest_zone: Optional[str] = None
    source_address: Optional[list] = None
    dest_address: Optional[list] = None
    service: Optional[list] = None
    action: str
    schedule: Optional[str] = None
    logging: Optional[bool] = False
    description: Optional[str] = None
    status: Optional[str] = 'active'

class CompliancePolicyCreate(BaseModel):
    name: str
    category: str
    severity: Optional[str] = 'medium'
    check_type: str
    check_command: Optional[str] = None
    expected_result: Optional[str] = None
    match_pattern: Optional[str] = None
    remediation: Optional[str] = None
    auto_remediate: Optional[bool] = False
    remediation_command: Optional[str] = None
    is_active: Optional[bool] = True

class ComplianceTaskCreate(BaseModel):
    name: str
    task_type: str
    device_ids: list
    rule_ids: list
    schedule_cron: Optional[str] = None

class IpLifecycleCreate(BaseModel):
    ip_address: str
    mac_address: Optional[str] = None
    hostname: Optional[str] = None
    lifecycle_stage: str
    assignment_type: Optional[str] = None
    assigned_to: Optional[str] = None
    department: Optional[str] = None
    device_type: Optional[str] = None
    subnet_id: Optional[int] = None
    vlan_id: Optional[int] = None
    description: Optional[str] = None

class OrchestrationCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    workflow_steps: list
    input_schema: Optional[dict] = None
    timeout_seconds: Optional[int] = 3600
    is_active: Optional[bool] = True

# ==================== 安全策略管理 ====================

securityPolicyController = APIRouter(prefix="/network/security-policy", tags=["网络管理-安全策略"])

@securityPolicyController.get("/list")
async def get_policy_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    policy_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityPolicyService(db)
        result = await service.get_policy_list(page, page_size, policy_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityPolicyController.get("/all")
async def get_all_policies(db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityPolicyService(db)
        policies = await service.get_all_policies()
        return ResponseUtil.success(data=policies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityPolicyController.get("/stats")
async def get_policy_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityPolicyService(db)
        stats = await service.get_policy_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityPolicyController.post("")
@Log(title="安全策略", business_type=BusinessType.INSERT)
async def add_policy(policy: SecurityPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityPolicyService(db)
        policy_data = policy.model_dump()
        if policy_data.get('source_address'):
            policy_data['source_address'] = json.dumps(policy_data['source_address'])
        if policy_data.get('dest_address'):
            policy_data['dest_address'] = json.dumps(policy_data['dest_address'])
        if policy_data.get('service'):
            policy_data['service'] = json.dumps(policy_data['service'])
        policy_data['create_by'] = '管理员'
        result = await service.add_policy(policy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@securityPolicyController.put("/{policy_id}")
@Log(title="安全策略", business_type=BusinessType.UPDATE)
async def update_policy(policy_id: int, policy: SecurityPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityPolicyService(db)
        policy_data = policy.model_dump(exclude_unset=True)
        if policy_data.get('source_address'):
            policy_data['source_address'] = json.dumps(policy_data['source_address'])
        if policy_data.get('dest_address'):
            policy_data['dest_address'] = json.dumps(policy_data['dest_address'])
        if policy_data.get('service'):
            policy_data['service'] = json.dumps(policy_data['service'])
        result = await service.update_policy(policy_id, policy_data)
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@securityPolicyController.delete("/{policy_id}")
@Log(title="安全策略", business_type=BusinessType.DELETE)
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityPolicyService(db)
        await service.delete_policy(policy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 合规管理 ====================

compliancePolicyController = APIRouter(prefix="/network/compliance-policy", tags=["网络管理-合规管理"])

@compliancePolicyController.get("/rule/list")
async def get_compliance_rule_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = CompliancePolicyService(db)
        result = await service.get_policy_list(page, page_size, category, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@compliancePolicyController.get("/rule/all")
async def get_all_compliance_rules(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        rules = await service.get_all_policies(category)
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@compliancePolicyController.get("/stats")
async def get_compliance_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        stats = await service.get_compliance_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@compliancePolicyController.post("/rule")
@Log(title="合规管理", business_type=BusinessType.INSERT)
async def add_compliance_rule(rule: CompliancePolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        rule_data = rule.model_dump()
        rule_data['create_by'] = '管理员'
        result = await service.add_policy(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@compliancePolicyController.put("/rule/{rule_id}")
@Log(title="合规管理", business_type=BusinessType.UPDATE)
async def update_compliance_rule(rule_id: int, rule: CompliancePolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        result = await service.update_policy(rule_id, rule.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@compliancePolicyController.delete("/rule/{rule_id}")
@Log(title="合规管理", business_type=BusinessType.DELETE)
async def delete_compliance_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        await service.delete_policy(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@compliancePolicyController.get("/task/list")
async def get_compliance_task_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = CompliancePolicyService(db)
        result = await service.get_task_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@compliancePolicyController.post("/task")
@Log(title="合规管理", business_type=BusinessType.INSERT)
async def add_compliance_task(task: ComplianceTaskCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CompliancePolicyService(db)
        task_data = task.model_dump()
        task_data['device_ids'] = json.dumps(task_data['device_ids'])
        task_data['rule_ids'] = json.dumps(task_data['rule_ids'])
        task_data['create_by'] = '管理员'
        result = await service.add_task(task_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@compliancePolicyController.get("/result/list")
async def get_compliance_result_list(
    task_id: Optional[int] = Query(None), device_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = CompliancePolicyService(db)
        result = await service.get_result_list(task_id, device_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== IP生命周期管理 ====================

ipLifecycleController = APIRouter(prefix="/network/ip-lifecycle", tags=["网络管理-IP生命周期"])

@ipLifecycleController.get("/list")
async def get_lifecycle_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    lifecycle_stage: Optional[str] = Query(None), keyword: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IpLifecycleService(db)
        result = await service.get_lifecycle_list(page, page_size, lifecycle_stage, keyword)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipLifecycleController.get("/stats")
async def get_lifecycle_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = IpLifecycleService(db)
        stats = await service.get_lifecycle_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipLifecycleController.get("/{ip_address}")
async def get_lifecycle_by_ip(ip_address: str, db: AsyncSession = Depends(get_db)):
    try:
        service = IpLifecycleService(db)
        lifecycle = await service.get_lifecycle_by_ip(ip_address)
        if not lifecycle:
            return ResponseUtil.error(msg="IP不存在")
        return ResponseUtil.success(data=lifecycle)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@ipLifecycleController.post("")
@Log(title="IP生命周期", business_type=BusinessType.INSERT)
async def add_lifecycle(lifecycle: IpLifecycleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IpLifecycleService(db)
        result = await service.add_lifecycle(lifecycle.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@ipLifecycleController.put("/{ip_address}")
@Log(title="IP生命周期", business_type=BusinessType.UPDATE)
async def update_lifecycle(ip_address: str, lifecycle: IpLifecycleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IpLifecycleService(db)
        result = await service.update_lifecycle(ip_address, lifecycle.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="IP不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")


# ==================== 自动化编排 ====================

orchestrationController = APIRouter(prefix="/network/orchestration", tags=["网络管理-自动化编排"])

@orchestrationController.get("/list")
async def get_orchestration_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = OrchestrationService(db)
        result = await service.get_orchestration_list(page, page_size, category, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@orchestrationController.get("/all")
async def get_all_orchestrations(db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        orchestrations = await service.get_all_orchestrations()
        return ResponseUtil.success(data=orchestrations)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@orchestrationController.get("/{orchestration_id}")
async def get_orchestration(orchestration_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        orchestration = await service.get_orchestration_by_id(orchestration_id)
        if not orchestration:
            return ResponseUtil.error(msg="编排不存在")
        return ResponseUtil.success(data=orchestration)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@orchestrationController.post("")
@Log(title="自动化编排", business_type=BusinessType.INSERT)
async def add_orchestration(orchestration: OrchestrationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        orchestration_data = orchestration.model_dump()
        orchestration_data['workflow_steps'] = json.dumps(orchestration_data['workflow_steps'])
        if orchestration_data.get('input_schema'):
            orchestration_data['input_schema'] = json.dumps(orchestration_data['input_schema'])
        orchestration_data['create_by'] = '管理员'
        result = await service.add_orchestration(orchestration_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@orchestrationController.put("/{orchestration_id}")
@Log(title="自动化编排", business_type=BusinessType.UPDATE)
async def update_orchestration(orchestration_id: int, orchestration: OrchestrationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        orchestration_data = orchestration.model_dump(exclude_unset=True)
        if orchestration_data.get('workflow_steps'):
            orchestration_data['workflow_steps'] = json.dumps(orchestration_data['workflow_steps'])
        if orchestration_data.get('input_schema'):
            orchestration_data['input_schema'] = json.dumps(orchestration_data['input_schema'])
        result = await service.update_orchestration(orchestration_id, orchestration_data)
        if not result:
            return ResponseUtil.error(msg="编排不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@orchestrationController.delete("/{orchestration_id}")
@Log(title="自动化编排", business_type=BusinessType.DELETE)
async def delete_orchestration(orchestration_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        await service.delete_orchestration(orchestration_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@orchestrationController.post("/{orchestration_id}/run")
@Log(title="自动化编排", business_type=BusinessType.INSERT)
async def start_orchestration_run(orchestration_id: int, input_data: dict = None, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        result = await service.start_run(orchestration_id, input_data, execute_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@orchestrationController.get("/{orchestration_id}/runs")
async def get_orchestration_runs(
    orchestration_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = OrchestrationService(db)
        result = await service.get_run_list(orchestration_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@orchestrationController.get("/run/{run_id}")
async def get_orchestration_run_details(run_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = OrchestrationService(db)
        result = await service.get_run_details(run_id)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
