from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.automation_engine_service import (
    AutomationEngineService, ConfigTemplateService,
    SecurityAuditService, BaselineService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class AutomationTaskCreate(BaseModel):
    name: str
    task_type: str
    engine_id: Optional[int] = None
    script_content: Optional[str] = None
    parameters: Optional[list] = None
    device_filter: Optional[dict] = None
    schedule: Optional[str] = None
    timeout_seconds: Optional[int] = 300
    is_active: Optional[bool] = True

class TaskExecutionCreate(BaseModel):
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    input_params: Optional[dict] = None

class ConfigTemplateCreate(BaseModel):
    name: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    template_type: str
    config_content: str
    variables: Optional[list] = None
    description: Optional[str] = None
    is_active: Optional[bool] = True

class SecurityAuditRuleCreate(BaseModel):
    name: str
    category: str
    severity: Optional[str] = 'medium'
    check_type: str
    check_content: Optional[str] = None
    expected_result: Optional[str] = None
    remediation: Optional[str] = None
    compliance_standard: Optional[str] = None
    is_active: Optional[bool] = True

class SecurityAuditTaskCreate(BaseModel):
    name: str
    audit_type: str
    device_ids: Optional[list] = None
    rule_ids: Optional[list] = None
    compliance_standard: Optional[str] = None

class NetworkBaselineCreate(BaseModel):
    name: str
    baseline_type: str
    vendor: Optional[str] = None
    device_type: Optional[str] = None
    rules: dict
    description: Optional[str] = None
    is_active: Optional[bool] = True

# ==================== 自动化引擎 ====================

automationEngineController = APIRouter(prefix="/network/automation-engine", tags=["网络管理-自动化引擎"])

@automationEngineController.get("/engines")
async def get_engines(page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        result = await service.get_engine_list(page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationEngineController.get("/tasks")
async def get_tasks(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    task_type: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutomationEngineService(db)
        result = await service.get_task_list(page, page_size, task_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationEngineController.get("/tasks/all")
async def get_all_tasks(db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        tasks = await service.get_all_tasks()
        return ResponseUtil.success(data=tasks)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationEngineController.get("/tasks/{task_id}")
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        task = await service.get_task_by_id(task_id)
        if not task:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(data=task)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationEngineController.post("/tasks")
@Log(title="自动化引擎", business_type=BusinessType.INSERT)
async def add_task(task: AutomationTaskCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        task_data = task.model_dump()
        if task_data.get('parameters'):
            task_data['parameters'] = json.dumps(task_data['parameters'])
        if task_data.get('device_filter'):
            task_data['device_filter'] = json.dumps(task_data['device_filter'])
        task_data['create_by'] = '管理员'
        result = await service.add_task(task_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@automationEngineController.put("/tasks/{task_id}")
@Log(title="自动化引擎", business_type=BusinessType.UPDATE)
async def update_task(task_id: int, task: AutomationTaskCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        task_data = task.model_dump(exclude_unset=True)
        if task_data.get('parameters'):
            task_data['parameters'] = json.dumps(task_data['parameters'])
        if task_data.get('device_filter'):
            task_data['device_filter'] = json.dumps(task_data['device_filter'])
        result = await service.update_task(task_id, task_data)
        if not result:
            return ResponseUtil.error(msg="任务不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@automationEngineController.delete("/tasks/{task_id}")
@Log(title="自动化引擎", business_type=BusinessType.DELETE)
async def delete_task(task_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        await service.delete_task(task_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@automationEngineController.post("/tasks/{task_id}/execute")
@Log(title="自动化引擎", business_type=BusinessType.INSERT)
async def execute_task(task_id: int, execution: TaskExecutionCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationEngineService(db)
        result = await service.execute_task(
            task_id, execution.device_id, execution.device_name,
            execution.input_params, execute_by='管理员'
        )
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationEngineController.get("/executions")
async def get_executions(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    task_id: Optional[int] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutomationEngineService(db)
        result = await service.get_execution_list(page, page_size, task_id, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置模板 ====================

configTemplateController = APIRouter(prefix="/network/config-template-mgmt", tags=["网络管理-配置模板管理"])

@configTemplateController.get("/list")
async def get_template_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vendor: Optional[str] = Query(None), template_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigTemplateService(db)
        result = await service.get_template_list(page, page_size, vendor, template_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.get("/all")
async def get_all_templates(vendor: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        templates = await service.get_all_templates(vendor)
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.get("/{template_id}")
async def get_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        template = await service.get_template_by_id(template_id)
        if not template:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=template)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configTemplateController.post("")
@Log(title="配置模板管理", business_type=BusinessType.INSERT)
async def add_template(template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        template_data = template.model_dump()
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        template_data['create_by'] = '管理员'
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@configTemplateController.put("/{template_id}")
@Log(title="配置模板管理", business_type=BusinessType.UPDATE)
async def update_template(template_id: int, template: ConfigTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        template_data = template.model_dump(exclude_unset=True)
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        result = await service.update_template(template_id, template_data)
        if not result:
            return ResponseUtil.error(msg="模板不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@configTemplateController.delete("/{template_id}")
@Log(title="配置模板管理", business_type=BusinessType.DELETE)
async def delete_template(template_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        await service.delete_template(template_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@configTemplateController.post("/{template_id}/render")
async def render_template(template_id: int, variables: dict, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigTemplateService(db)
        content = await service.render_template(template_id, variables)
        return ResponseUtil.success(data={'content': content})
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 安全审计 ====================

securityAuditController = APIRouter(prefix="/network/security-audit", tags=["网络管理-安全审计"])

@securityAuditController.get("/rules")
async def get_audit_rules(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    category: Optional[str] = Query(None), compliance_standard: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityAuditService(db)
        result = await service.get_rule_list(page, page_size, category, compliance_standard)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityAuditController.get("/rules/all")
async def get_all_audit_rules(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        rules = await service.get_all_rules(category)
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityAuditController.get("/stats")
async def get_audit_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        stats = await service.get_audit_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityAuditController.post("/rules")
@Log(title="安全审计", business_type=BusinessType.INSERT)
async def add_audit_rule(rule: SecurityAuditRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        result = await service.add_rule(rule.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@securityAuditController.put("/rules/{rule_id}")
@Log(title="安全审计", business_type=BusinessType.UPDATE)
async def update_audit_rule(rule_id: int, rule: SecurityAuditRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        result = await service.update_rule(rule_id, rule.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@securityAuditController.delete("/rules/{rule_id}")
@Log(title="安全审计", business_type=BusinessType.DELETE)
async def delete_audit_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@securityAuditController.get("/tasks")
async def get_audit_tasks(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    audit_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityAuditService(db)
        result = await service.get_task_list(page, page_size, audit_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityAuditController.post("/tasks")
@Log(title="安全审计", business_type=BusinessType.INSERT)
async def add_audit_task(task: SecurityAuditTaskCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityAuditService(db)
        task_data = task.model_dump()
        if task_data.get('device_ids'):
            task_data['device_ids'] = json.dumps(task_data['device_ids'])
        if task_data.get('rule_ids'):
            task_data['rule_ids'] = json.dumps(task_data['rule_ids'])
        task_data['create_by'] = '管理员'
        result = await service.add_task(task_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@securityAuditController.get("/tasks/{task_id}/results")
async def get_audit_results(
    task_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    check_result: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityAuditService(db)
        result = await service.get_result_list(task_id, page, page_size, check_result)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 网络基线 ====================

networkBaselineController = APIRouter(prefix="/network/baseline-mgmt", tags=["网络管理-网络基线"])

@networkBaselineController.get("/list")
async def get_baseline_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    baseline_type: Optional[str] = Query(None), vendor: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BaselineService(db)
        result = await service.get_baseline_list(page, page_size, baseline_type, vendor)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkBaselineController.get("/all")
async def get_all_baselines(baseline_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        baselines = await service.get_all_baselines(baseline_type)
        return ResponseUtil.success(data=baselines)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkBaselineController.get("/{baseline_id}")
async def get_baseline(baseline_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        baseline = await service.get_baseline_by_id(baseline_id)
        if not baseline:
            return ResponseUtil.error(msg="基线不存在")
        return ResponseUtil.success(data=baseline)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@networkBaselineController.post("")
@Log(title="网络基线", business_type=BusinessType.INSERT)
async def add_baseline(baseline: NetworkBaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        baseline_data = baseline.model_dump()
        baseline_data['rules'] = json.dumps(baseline_data['rules'])
        baseline_data['create_by'] = '管理员'
        result = await service.add_baseline(baseline_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@networkBaselineController.put("/{baseline_id}")
@Log(title="网络基线", business_type=BusinessType.UPDATE)
async def update_baseline(baseline_id: int, baseline: NetworkBaselineCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        baseline_data = baseline.model_dump(exclude_unset=True)
        if baseline_data.get('rules'):
            baseline_data['rules'] = json.dumps(baseline_data['rules'])
        result = await service.update_baseline(baseline_id, baseline_data)
        if not result:
            return ResponseUtil.error(msg="基线不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@networkBaselineController.delete("/{baseline_id}")
@Log(title="网络基线", business_type=BusinessType.DELETE)
async def delete_baseline(baseline_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BaselineService(db)
        await service.delete_baseline(baseline_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@networkBaselineController.get("/{baseline_id}/checks")
async def get_baseline_checks(
    baseline_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BaselineService(db)
        result = await service.get_check_list(baseline_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
