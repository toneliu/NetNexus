from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.advanced_analytics_service import (
    AutomationScriptService, CapacityPlanService, SecurityScanService,
    BehaviorAnalysisService, ApiService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class ScriptCreate(BaseModel):
    name: str
    script_type: str
    content: str
    description: Optional[str] = None
    parameters: Optional[list] = None
    is_public: Optional[bool] = True

class ScriptExecutionCreate(BaseModel):
    script_id: int
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    parameters: Optional[dict] = None

class CapacityPlanCreate(BaseModel):
    name: str
    resource_type: str
    current_value: Optional[float] = None
    max_value: Optional[float] = None
    usage_rate: Optional[float] = None
    forecast_date: Optional[str] = None
    trend: Optional[str] = 'stable'
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    recommendation: Optional[str] = None

class SecurityScanCreate(BaseModel):
    scan_name: str
    scan_type: str
    target_type: str
    target_value: str
    scan_config: Optional[dict] = None

class VulnerabilityCreate(BaseModel):
    scan_id: Optional[int] = None
    device_id: Optional[int] = None
    device_name: Optional[str] = None
    device_ip: Optional[str] = None
    vuln_type: str
    vuln_name: str
    severity: str
    description: Optional[str] = None
    solution: Optional[str] = None
    cve_id: Optional[str] = None

class ApiEndpointCreate(BaseModel):
    name: str
    path: str
    method: str
    description: Optional[str] = None
    request_params: Optional[list] = None
    response_example: Optional[str] = None
    auth_type: Optional[str] = 'token'
    rate_limit: Optional[int] = 100

# ==================== 自动化脚本 ====================

automationScriptController = APIRouter(prefix="/network/automation-script", tags=["网络管理-自动化脚本"])

@automationScriptController.get("/list")
async def get_script_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    script_type: Optional[str] = Query(None), is_public: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutomationScriptService(db)
        result = await service.get_script_list(page, page_size, script_type, is_public)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationScriptController.get("/all")
async def get_all_scripts(script_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        scripts = await service.get_all_scripts(script_type)
        return ResponseUtil.success(data=scripts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationScriptController.get("/{script_id}")
async def get_script(script_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        script = await service.get_script_by_id(script_id)
        if not script:
            return ResponseUtil.error(msg="脚本不存在")
        return ResponseUtil.success(data=script)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationScriptController.post("")
@Log(title="自动化脚本", business_type=BusinessType.INSERT)
async def add_script(script: ScriptCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        script_data = script.model_dump()
        if script_data.get('parameters'):
            script_data['parameters'] = json.dumps(script_data['parameters'])
        script_data['create_by'] = '管理员'
        result = await service.add_script(script_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@automationScriptController.put("/{script_id}")
@Log(title="自动化脚本", business_type=BusinessType.UPDATE)
async def update_script(script_id: int, script: ScriptCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        script_data = script.model_dump(exclude_unset=True)
        if script_data.get('parameters'):
            script_data['parameters'] = json.dumps(script_data['parameters'])
        result = await service.update_script(script_id, script_data)
        if not result:
            return ResponseUtil.error(msg="脚本不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@automationScriptController.delete("/{script_id}")
@Log(title="自动化脚本", business_type=BusinessType.DELETE)
async def delete_script(script_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        await service.delete_script(script_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@automationScriptController.post("/execute")
@Log(title="自动化脚本", business_type=BusinessType.INSERT)
async def execute_script(execution: ScriptExecutionCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AutomationScriptService(db)
        execution_data = execution.model_dump()
        if execution_data.get('parameters'):
            execution_data['parameters'] = json.dumps(execution_data['parameters'])
        execution_data['execute_by'] = '管理员'
        execution_data['status'] = 'success'
        result = await service.add_execution(execution_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@automationScriptController.get("/{script_id}/executions")
async def get_executions(
    script_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AutomationScriptService(db)
        result = await service.get_execution_list(script_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 容量规划 ====================

capacityPlanController = APIRouter(prefix="/network/capacity-plan", tags=["网络管理-容量规划"])

@capacityPlanController.get("/list")
async def get_plan_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    resource_type: Optional[str] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = CapacityPlanService(db)
        result = await service.get_plan_list(page, page_size, resource_type, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@capacityPlanController.post("")
@Log(title="容量规划", business_type=BusinessType.INSERT)
async def add_plan(plan: CapacityPlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CapacityPlanService(db)
        result = await service.add_plan(plan.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@capacityPlanController.put("/{plan_id}")
@Log(title="容量规划", business_type=BusinessType.UPDATE)
async def update_plan(plan_id: int, plan: CapacityPlanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = CapacityPlanService(db)
        result = await service.update_plan(plan_id, plan.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="规划不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@capacityPlanController.get("/alerts")
async def get_capacity_alerts(
    threshold: float = Query(80.0, ge=0, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = CapacityPlanService(db)
        alerts = await service.get_capacity_alerts(threshold)
        return ResponseUtil.success(data=alerts)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 安全扫描 ====================

securityScanController = APIRouter(prefix="/network/security-scan", tags=["网络管理-安全扫描"])

@securityScanController.get("/list")
async def get_scan_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    scan_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityScanService(db)
        result = await service.get_scan_list(page, page_size, scan_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityScanController.get("/{scan_id}")
async def get_scan(scan_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityScanService(db)
        scan = await service.get_scan_by_id(scan_id)
        if not scan:
            return ResponseUtil.error(msg="扫描不存在")
        return ResponseUtil.success(data=scan)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityScanController.post("")
@Log(title="安全扫描", business_type=BusinessType.INSERT)
async def add_scan(scan: SecurityScanCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityScanService(db)
        scan_data = scan.model_dump()
        if scan_data.get('scan_config'):
            scan_data['scan_config'] = json.dumps(scan_data['scan_config'])
        scan_data['create_by'] = '管理员'
        result = await service.add_scan(scan_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@securityScanController.get("/vulnerability/list")
async def get_vulnerability_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = SecurityScanService(db)
        result = await service.get_vulnerability_list(page, page_size, device_id, severity, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityScanController.get("/vulnerability/stats")
async def get_vulnerability_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityScanService(db)
        stats = await service.get_vulnerability_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@securityScanController.post("/vulnerability")
@Log(title="安全扫描", business_type=BusinessType.INSERT)
async def add_vulnerability(vuln: VulnerabilityCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SecurityScanService(db)
        result = await service.add_vulnerability(vuln.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 行为分析 ====================

behaviorAnalysisController = APIRouter(prefix="/network/behavior-analysis", tags=["网络管理-行为分析"])

@behaviorAnalysisController.get("/anomalies")
async def get_anomalies(
    device_id: Optional[int] = Query(None), hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BehaviorAnalysisService(db)
        anomalies = await service.get_anomalies(device_id, hours)
        return ResponseUtil.success(data=anomalies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@behaviorAnalysisController.get("/stats")
async def get_analysis_stats(
    device_id: Optional[int] = Query(None), hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = BehaviorAnalysisService(db)
        stats = await service.get_analysis_stats(device_id, hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== API管理 ====================

apiManagementController = APIRouter(prefix="/network/api-management", tags=["网络管理-API管理"])

@apiManagementController.get("/endpoints")
async def get_endpoint_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    is_active: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = ApiService(db)
        result = await service.get_endpoint_list(page, page_size, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@apiManagementController.get("/endpoints/all")
async def get_all_endpoints(db: AsyncSession = Depends(get_db)):
    try:
        service = ApiService(db)
        endpoints = await service.get_all_endpoints()
        return ResponseUtil.success(data=endpoints)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@apiManagementController.post("/endpoints")
@Log(title="API管理", business_type=BusinessType.INSERT)
async def add_endpoint(endpoint: ApiEndpointCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ApiService(db)
        endpoint_data = endpoint.model_dump()
        if endpoint_data.get('request_params'):
            endpoint_data['request_params'] = json.dumps(endpoint_data['request_params'])
        result = await service.add_endpoint(endpoint_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@apiManagementController.put("/endpoints/{endpoint_id}")
@Log(title="API管理", business_type=BusinessType.UPDATE)
async def update_endpoint(endpoint_id: int, endpoint: ApiEndpointCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ApiService(db)
        endpoint_data = endpoint.model_dump(exclude_unset=True)
        if endpoint_data.get('request_params'):
            endpoint_data['request_params'] = json.dumps(endpoint_data['request_params'])
        result = await service.update_endpoint(endpoint_id, endpoint_data)
        if not result:
            return ResponseUtil.error(msg="端点不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@apiManagementController.get("/logs")
async def get_api_logs(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    api_id: Optional[int] = Query(None), hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ApiService(db)
        result = await service.get_log_list(page, page_size, api_id, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@apiManagementController.get("/stats")
async def get_api_stats(hours: int = Query(24, ge=1, le=168), db: AsyncSession = Depends(get_db)):
    try:
        service = ApiService(db)
        stats = await service.get_api_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
