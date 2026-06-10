from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.health_audit_integration_service import (
    HealthScoreService, PredictiveMaintenanceService, AutoRemediationService,
    AuditTrailService, IntegrationService, BenchmarkService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class HealthScoreCreate(BaseModel):
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    score: float
    availability_score: Optional[float] = None
    performance_score: Optional[float] = None
    security_score: Optional[float] = None
    config_score: Optional[float] = None
    risk_level: Optional[str] = None
    issues: Optional[list] = None
    recommendations: Optional[list] = None

class PredictiveMaintenanceCreate(BaseModel):
    device_id: int
    device_name: Optional[str] = None
    component_type: str
    component_name: Optional[str] = None
    current_value: Optional[float] = None
    threshold_value: Optional[float] = None
    trend: Optional[str] = None
    failure_probability: Optional[float] = None
    predicted_failure_date: Optional[str] = None
    confidence: Optional[float] = None
    status: Optional[str] = 'monitoring'
    recommendation: Optional[str] = None

class AutoRemediationCreate(BaseModel):
    name: str
    trigger_type: str
    trigger_condition: Optional[dict] = None
    action_type: str
    action_config: Optional[dict] = None
    device_filter: Optional[dict] = None
    priority: Optional[int] = 0
    is_active: Optional[bool] = True
    max_retries: Optional[int] = 3
    cooldown_seconds: Optional[int] = 300

class IntegrationCreate(BaseModel):
    name: str
    integration_type: str
    vendor: Optional[str] = None
    config: Optional[dict] = None
    auth_type: Optional[str] = None
    auth_config: Optional[dict] = None
    sync_direction: Optional[str] = 'both'
    sync_interval: Optional[int] = 300
    is_active: Optional[bool] = True
    description: Optional[str] = None

class BenchmarkCreate(BaseModel):
    name: str
    test_type: str
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    test_config: Optional[dict] = None
    result_value: Optional[float] = None
    result_unit: Optional[str] = None
    baseline_value: Optional[float] = None
    deviation: Optional[float] = None

# ==================== 网络健康评分 ====================

healthScoreController = APIRouter(prefix="/network/health-score", tags=["网络管理-健康评分"])

@healthScoreController.get("/list")
async def get_score_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), risk_level: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = HealthScoreService(db)
        result = await service.get_score_list(page, page_size, device_id, risk_level)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@healthScoreController.get("/device/{device_id}")
async def get_device_health(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = HealthScoreService(db)
        score = await service.get_latest_score(device_id)
        return ResponseUtil.success(data=score)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@healthScoreController.post("")
@Log(title="健康评分", business_type=BusinessType.INSERT)
async def add_score(score: HealthScoreCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = HealthScoreService(db)
        score_data = score.model_dump()
        if score_data.get('issues'):
            score_data['issues'] = json.dumps(score_data['issues'])
        if score_data.get('recommendations'):
            score_data['recommendations'] = json.dumps(score_data['recommendations'])
        result = await service.add_score(score_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@healthScoreController.get("/overview")
async def get_health_overview(db: AsyncSession = Depends(get_db)):
    try:
        service = HealthScoreService(db)
        overview = await service.get_health_overview()
        return ResponseUtil.success(data=overview)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 预测性维护 ====================

predictiveMaintenanceController = APIRouter(prefix="/network/predictive-maintenance", tags=["网络管理-预测性维护"])

@predictiveMaintenanceController.get("/list")
async def get_prediction_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), component_type: Optional[str] = Query(None),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PredictiveMaintenanceService(db)
        result = await service.get_prediction_list(page, page_size, device_id, component_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@predictiveMaintenanceController.post("")
@Log(title="预测性维护", business_type=BusinessType.INSERT)
async def add_prediction(prediction: PredictiveMaintenanceCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PredictiveMaintenanceService(db)
        result = await service.add_prediction(prediction.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@predictiveMaintenanceController.get("/alerts")
async def get_maintenance_alerts(
    threshold: float = Query(50.0, ge=0, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = PredictiveMaintenanceService(db)
        alerts = await service.get_maintenance_alerts(threshold)
        return ResponseUtil.success(data=alerts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@predictiveMaintenanceController.get("/stats")
async def get_prediction_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = PredictiveMaintenanceService(db)
        stats = await service.get_prediction_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 自动修复 ====================

autoRemediationController = APIRouter(prefix="/network/auto-remediation", tags=["网络管理-自动修复"])

@autoRemediationController.get("/rules")
async def get_rule_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    trigger_type: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutoRemediationService(db)
        result = await service.get_rule_list(page, page_size, trigger_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@autoRemediationController.get("/rules/all")
async def get_all_rules(db: AsyncSession = Depends(get_db)):
    try:
        service = AutoRemediationService(db)
        rules = await service.get_all_rules()
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@autoRemediationController.post("/rules")
@Log(title="自动修复", business_type=BusinessType.INSERT)
async def add_rule(rule: AutoRemediationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutoRemediationService(db)
        rule_data = rule.model_dump()
        if rule_data.get('trigger_condition'):
            rule_data['trigger_condition'] = json.dumps(rule_data['trigger_condition'])
        if rule_data.get('action_config'):
            rule_data['action_config'] = json.dumps(rule_data['action_config'])
        if rule_data.get('device_filter'):
            rule_data['device_filter'] = json.dumps(rule_data['device_filter'])
        rule_data['create_by'] = '管理员'
        result = await service.add_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@autoRemediationController.put("/rules/{rule_id}")
@Log(title="自动修复", business_type=BusinessType.UPDATE)
async def update_rule(rule_id: int, rule: AutoRemediationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutoRemediationService(db)
        rule_data = rule.model_dump(exclude_unset=True)
        if rule_data.get('trigger_condition'):
            rule_data['trigger_condition'] = json.dumps(rule_data['trigger_condition'])
        if rule_data.get('action_config'):
            rule_data['action_config'] = json.dumps(rule_data['action_config'])
        result = await service.update_rule(rule_id, rule_data)
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@autoRemediationController.delete("/rules/{rule_id}")
@Log(title="自动修复", business_type=BusinessType.DELETE)
async def delete_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AutoRemediationService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@autoRemediationController.get("/logs")
async def get_remediation_logs(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    rule_id: Optional[int] = Query(None), result: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutoRemediationService(db)
        result_data = await service.get_log_list(page, page_size, rule_id, result)
        return ResponseUtil.success(vars(result_data) if hasattr(result_data, '__dict__') else result_data)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@autoRemediationController.get("/stats")
async def get_remediation_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = AutoRemediationService(db)
        stats = await service.get_remediation_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 审计追踪 ====================

auditTrailController = APIRouter(prefix="/network/audit-trail", tags=["网络管理-审计追踪"])

@auditTrailController.get("/list")
async def get_audit_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    user_id: Optional[int] = Query(None), action_type: Optional[str] = Query(None),
    resource_type: Optional[str] = Query(None), hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AuditTrailService(db)
        result = await service.get_audit_list(page, page_size, user_id, action_type, resource_type, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@auditTrailController.get("/stats")
async def get_audit_stats(
    hours: int = Query(24, ge=1, le=720),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AuditTrailService(db)
        stats = await service.get_audit_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 集成管理 ====================

integrationController = APIRouter(prefix="/network/integration", tags=["网络管理-集成管理"])

@integrationController.get("/list")
async def get_integration_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    integration_type: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IntegrationService(db)
        result = await service.get_integration_list(page, page_size, integration_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@integrationController.get("/all")
async def get_all_integrations(db: AsyncSession = Depends(get_db)):
    try:
        service = IntegrationService(db)
        integrations = await service.get_all_integrations()
        return ResponseUtil.success(data=integrations)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@integrationController.post("")
@Log(title="集成管理", business_type=BusinessType.INSERT)
async def add_integration(integration: IntegrationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IntegrationService(db)
        integration_data = integration.model_dump()
        if integration_data.get('config'):
            integration_data['config'] = json.dumps(integration_data['config'])
        if integration_data.get('auth_config'):
            integration_data['auth_config'] = json.dumps(integration_data['auth_config'])
        integration_data['create_by'] = '管理员'
        result = await service.add_integration(integration_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@integrationController.put("/{integration_id}")
@Log(title="集成管理", business_type=BusinessType.UPDATE)
async def update_integration(integration_id: int, integration: IntegrationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = IntegrationService(db)
        integration_data = integration.model_dump(exclude_unset=True)
        if integration_data.get('config'):
            integration_data['config'] = json.dumps(integration_data['config'])
        if integration_data.get('auth_config'):
            integration_data['auth_config'] = json.dumps(integration_data['auth_config'])
        result = await service.update_integration(integration_id, integration_data)
        if not result:
            return ResponseUtil.error(msg="集成不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@integrationController.delete("/{integration_id}")
@Log(title="集成管理", business_type=BusinessType.DELETE)
async def delete_integration(integration_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = IntegrationService(db)
        await service.delete_integration(integration_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@integrationController.get("/{integration_id}/logs")
async def get_integration_logs(
    integration_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = IntegrationService(db)
        result = await service.get_log_list(integration_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 基准测试 ====================

benchmarkController = APIRouter(prefix="/network/benchmark", tags=["网络管理-基准测试"])

@benchmarkController.get("/list")
async def get_benchmark_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), test_type: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BenchmarkService(db)
        result = await service.get_benchmark_list(page, page_size, device_id, test_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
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

@benchmarkController.get("/stats")
async def get_benchmark_stats(
    device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BenchmarkService(db)
        stats = await service.get_benchmark_stats(device_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
