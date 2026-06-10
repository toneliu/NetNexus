from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.enhanced_monitoring_service import (
    PortStatusService, AlertRuleEngineService, BackupStrategyService, PerformanceReportService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class PortStatusUpdate(BaseModel):
    port_name: str
    description: Optional[str] = None
    admin_status: Optional[str] = None

class AlertRuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    rule_type: str
    category: Optional[str] = None
    severity: Optional[str] = 'warning'
    conditions: dict
    actions: dict
    scope: Optional[dict] = None
    cooldown_minutes: Optional[int] = 5
    max_alerts_per_hour: Optional[int] = 10
    is_active: Optional[bool] = True

class BackupStrategyCreate(BaseModel):
    name: str
    strategy_type: str
    device_filter: Optional[dict] = None
    backup_content: Optional[str] = 'running-config'
    schedule_cron: Optional[str] = None
    incremental_interval: Optional[int] = None
    full_backup_cron: Optional[str] = None
    retention_count: Optional[int] = 30
    retention_days: Optional[int] = 90
    compress: Optional[bool] = True
    compress_algorithm: Optional[str] = 'gzip'
    encrypt: Optional[bool] = False
    storage_type: Optional[str] = 'local'
    is_active: Optional[bool] = True

class PerformanceReportCreate(BaseModel):
    name: str
    report_type: str
    data_sources: Optional[list] = None
    metrics: Optional[list] = None
    output_format: Optional[str] = 'pdf'
    schedule_cron: Optional[str] = None
    is_active: Optional[bool] = True

# ==================== 端口状态管理 ====================

portStatusController = APIRouter(prefix="/network/port-status", tags=["网络管理-端口状态"])

@portStatusController.get("/device/{device_id}")
async def get_device_ports(
    device_id: int, oper_status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = PortStatusService(db)
        ports = await service.get_port_list(device_id, oper_status)
        return ResponseUtil.success(data=ports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@portStatusController.get("/device/{device_id}/stats")
async def get_port_stats(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PortStatusService(db)
        stats = await service.get_port_stats(device_id)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@portStatusController.put("/{port_id}")
@Log(title="端口状态", business_type=BusinessType.UPDATE)
async def update_port(port_id: int, port: PortStatusUpdate, db: AsyncSession = Depends(get_db)):
    try:
        service = PortStatusService(db)
        result = await service.update_port(port_id, port.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="端口不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@portStatusController.get("/device/{device_id}/traffic")
async def get_port_traffic(
    device_id: int, port_name: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=168), db: AsyncSession = Depends(get_db)
):
    try:
        service = PortStatusService(db)
        history = await service.get_traffic_history(device_id, port_name, hours)
        return ResponseUtil.success(data=history)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 告警规则引擎 ====================

alertRuleEngineController = APIRouter(prefix="/network/alert-rule-engine", tags=["网络管理-告警规则"])

@alertRuleEngineController.get("/rules")
async def get_alert_rules(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    rule_type: Optional[str] = Query(None), category: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AlertRuleEngineService(db)
        result = await service.get_rule_list(page, page_size, rule_type, category)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertRuleEngineController.get("/rules/all")
async def get_all_alert_rules(db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        rules = await service.get_all_rules()
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertRuleEngineController.post("/rules")
@Log(title="告警规则", business_type=BusinessType.INSERT)
async def add_alert_rule(rule: AlertRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        rule_data = rule.model_dump()
        rule_data['conditions'] = json.dumps(rule_data['conditions'])
        rule_data['actions'] = json.dumps(rule_data['actions'])
        if rule_data.get('scope'):
            rule_data['scope'] = json.dumps(rule_data['scope'])
        rule_data['create_by'] = '管理员'
        result = await service.add_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@alertRuleEngineController.put("/rules/{rule_id}")
@Log(title="告警规则", business_type=BusinessType.UPDATE)
async def update_alert_rule(rule_id: int, rule: AlertRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        rule_data = rule.model_dump(exclude_unset=True)
        if rule_data.get('conditions'):
            rule_data['conditions'] = json.dumps(rule_data['conditions'])
        if rule_data.get('actions'):
            rule_data['actions'] = json.dumps(rule_data['actions'])
        result = await service.update_rule(rule_id, rule_data)
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@alertRuleEngineController.delete("/rules/{rule_id}")
@Log(title="告警规则", business_type=BusinessType.DELETE)
async def delete_alert_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@alertRuleEngineController.get("/history")
async def get_alert_history(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    device_id: Optional[int] = Query(None), severity: Optional[str] = Query(None),
    is_resolved: Optional[bool] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AlertRuleEngineService(db)
        result = await service.get_alert_history(page, page_size, device_id, severity, is_resolved)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertRuleEngineController.get("/stats")
async def get_alert_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        stats = await service.get_alert_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@alertRuleEngineController.put("/history/{alert_id}/resolve")
@Log(title="告警管理", business_type=BusinessType.UPDATE)
async def resolve_alert(alert_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AlertRuleEngineService(db)
        result = await service.resolve_alert(alert_id, resolved_by='管理员')
        if not result:
            return ResponseUtil.error(msg="告警不存在")
        return ResponseUtil.success(msg="已解决")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 备份策略增强 ====================

backupStrategyController = APIRouter(prefix="/network/backup-strategy", tags=["网络管理-备份策略"])

@backupStrategyController.get("/list")
async def get_strategy_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    strategy_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = BackupStrategyService(db)
        result = await service.get_strategy_list(page, page_size, strategy_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupStrategyController.get("/all")
async def get_all_strategies(db: AsyncSession = Depends(get_db)):
    try:
        service = BackupStrategyService(db)
        strategies = await service.get_all_strategies()
        return ResponseUtil.success(data=strategies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@backupStrategyController.post("")
@Log(title="备份策略", business_type=BusinessType.INSERT)
async def add_strategy(strategy: BackupStrategyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupStrategyService(db)
        strategy_data = strategy.model_dump()
        if strategy_data.get('device_filter'):
            strategy_data['device_filter'] = json.dumps(strategy_data['device_filter'])
        strategy_data['create_by'] = '管理员'
        result = await service.add_strategy(strategy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@backupStrategyController.put("/{strategy_id}")
@Log(title="备份策略", business_type=BusinessType.UPDATE)
async def update_strategy(strategy_id: int, strategy: BackupStrategyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupStrategyService(db)
        strategy_data = strategy.model_dump(exclude_unset=True)
        if strategy_data.get('device_filter'):
            strategy_data['device_filter'] = json.dumps(strategy_data['device_filter'])
        result = await service.update_strategy(strategy_id, strategy_data)
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@backupStrategyController.delete("/{strategy_id}")
@Log(title="备份策略", business_type=BusinessType.DELETE)
async def delete_strategy(strategy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = BackupStrategyService(db)
        await service.delete_strategy(strategy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 性能报告增强 ====================

performanceReportController = APIRouter(prefix="/network/performance-report", tags=["网络管理-性能报告"])

@performanceReportController.get("/list")
async def get_report_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    report_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = PerformanceReportService(db)
        result = await service.get_report_list(page, page_size, report_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceReportController.get("/all")
async def get_all_reports(db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceReportService(db)
        reports = await service.get_all_reports()
        return ResponseUtil.success(data=reports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceReportController.post("")
@Log(title="性能报告", business_type=BusinessType.INSERT)
async def add_report(report: PerformanceReportCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceReportService(db)
        report_data = report.model_dump()
        if report_data.get('data_sources'):
            report_data['data_sources'] = json.dumps(report_data['data_sources'])
        if report_data.get('metrics'):
            report_data['metrics'] = json.dumps(report_data['metrics'])
        report_data['create_by'] = '管理员'
        result = await service.add_report(report_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@performanceReportController.put("/{report_id}")
@Log(title="性能报告", business_type=BusinessType.UPDATE)
async def update_report(report_id: int, report: PerformanceReportCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceReportService(db)
        report_data = report.model_dump(exclude_unset=True)
        if report_data.get('data_sources'):
            report_data['data_sources'] = json.dumps(report_data['data_sources'])
        if report_data.get('metrics'):
            report_data['metrics'] = json.dumps(report_data['metrics'])
        result = await service.update_report(report_id, report_data)
        if not result:
            return ResponseUtil.error(msg="报告不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@performanceReportController.delete("/{report_id}")
@Log(title="性能报告", business_type=BusinessType.DELETE)
async def delete_report(report_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceReportService(db)
        await service.delete_report(report_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@performanceReportController.post("/{report_id}/generate")
@Log(title="性能报告", business_type=BusinessType.INSERT)
async def generate_report(report_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = PerformanceReportService(db)
        result = await service.generate_report(report_id, generate_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@performanceReportController.get("/{report_id}/generations")
async def get_report_generations(
    report_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = PerformanceReportService(db)
        result = await service.get_generation_list(report_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
