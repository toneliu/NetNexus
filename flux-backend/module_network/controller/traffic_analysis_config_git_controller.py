from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.traffic_analysis_config_git_service import (
    TrafficAnalysisService, ConfigGitService, TestAutomationService,
    DocGeneratorService, AdvancedReportService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class TrafficAnomalyCreate(BaseModel):
    anomaly_type: str
    severity: str
    source_ip: Optional[str] = None
    dest_ip: Optional[str] = None
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    metric_name: Optional[str] = None
    metric_value: Optional[float] = None
    baseline_value: Optional[float] = None
    description: Optional[str] = None

class ApplicationCreate(BaseModel):
    name: str
    category: Optional[str] = None
    protocol: Optional[str] = None
    port_range: Optional[str] = None
    risk_level: Optional[str] = 'low'
    is_blocked: Optional[bool] = False
    bandwidth_limit: Optional[float] = None
    description: Optional[str] = None

class ConfigCommitCreate(BaseModel):
    config_content: str
    commit_message: str
    branch: Optional[str] = 'main'

class BranchCreate(BaseModel):
    branch_name: str
    parent_branch: Optional[str] = 'main'
    description: Optional[str] = None

class TestCaseCreate(BaseModel):
    name: str
    test_type: str
    category: Optional[str] = None
    description: Optional[str] = None
    test_steps: list
    expected_result: Optional[str] = None
    timeout_seconds: Optional[int] = 60
    is_active: Optional[bool] = True

class TestExecutionCreate(BaseModel):
    device_id: int
    device_name: Optional[str] = None
    case_ids: Optional[list] = None

class DocTemplateCreate(BaseModel):
    name: str
    doc_type: str
    content_template: str
    variables: Optional[list] = None
    output_format: Optional[str] = 'markdown'

class DocGenerateCreate(BaseModel):
    template_id: int
    variables: dict
    device_id: Optional[int] = None

class AdvancedReportCreate(BaseModel):
    name: str
    report_type: str
    data_sources: Optional[list] = None
    metrics: Optional[list] = None
    chart_config: Optional[dict] = None
    schedule: Optional[str] = None
    is_active: Optional[bool] = True

# ==================== 流量分析 ====================

trafficAnalysisController = APIRouter(prefix="/network/traffic-analysis", tags=["网络管理-流量分析"])

@trafficAnalysisController.get("/sessions")
async def get_traffic_sessions(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    source_ip: Optional[str] = Query(None), dest_ip: Optional[str] = Query(None),
    application: Optional[str] = Query(None), hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TrafficAnalysisService(db)
        result = await service.get_session_list(page, page_size, source_ip, dest_ip, application, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficAnalysisController.get("/anomalies")
async def get_traffic_anomalies(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    anomaly_type: Optional[str] = Query(None), severity: Optional[str] = Query(None),
    hours: int = Query(24, ge=1, le=168), db: AsyncSession = Depends(get_db)
):
    try:
        service = TrafficAnalysisService(db)
        result = await service.get_anomaly_list(page, page_size, anomaly_type, severity, hours)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficAnalysisController.post("/anomalies")
@Log(title="流量分析", business_type=BusinessType.INSERT)
async def add_traffic_anomaly(anomaly: TrafficAnomalyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TrafficAnalysisService(db)
        result = await service.add_anomaly(anomaly.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficAnalysisController.get("/applications")
async def get_applications(category: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = TrafficAnalysisService(db)
        apps = await service.get_application_list(category)
        return ResponseUtil.success(data=apps)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficAnalysisController.post("/applications")
@Log(title="流量分析", business_type=BusinessType.INSERT)
async def add_application(app: ApplicationCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TrafficAnalysisService(db)
        result = await service.add_application(app.model_dump())
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@trafficAnalysisController.get("/stats")
async def get_traffic_stats(hours: int = Query(24, ge=1, le=168), db: AsyncSession = Depends(get_db)):
    try:
        service = TrafficAnalysisService(db)
        stats = await service.get_traffic_stats(hours)
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 配置版本控制 ====================

configGitController = APIRouter(prefix="/network/config-git", tags=["网络管理-配置版本控制"])

@configGitController.get("/versions/{device_id}")
async def get_config_versions(
    device_id: int, branch: str = Query('main'),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigGitService(db)
        result = await service.get_version_list(device_id, branch, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configGitController.post("/commit/{device_id}")
@Log(title="配置版本控制", business_type=BusinessType.INSERT)
async def commit_config(device_id: int, commit: ConfigCommitCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigGitService(db)
        result = await service.commit_config(
            device_id, commit.config_content, commit.commit_message,
            author='管理员', branch=commit.branch
        )
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"提交失败: {str(e)}")

@configGitController.get("/compare/{device_id}")
async def compare_versions(
    device_id: int, version1: int = Query(...), version2: int = Query(...),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = ConfigGitService(db)
        result = await service.compare_versions(device_id, version1, version2)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configGitController.get("/branches/{device_id}")
async def get_branches(device_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigGitService(db)
        branches = await service.get_branch_list(device_id)
        return ResponseUtil.success(data=branches)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@configGitController.post("/branches/{device_id}")
@Log(title="配置版本控制", business_type=BusinessType.INSERT)
async def create_branch(device_id: int, branch: BranchCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = ConfigGitService(db)
        result = await service.create_branch(device_id, branch.branch_name, branch.parent_branch, branch.description)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 自动化测试 ====================

testAutomationController = APIRouter(prefix="/network/test-automation", tags=["网络管理-自动化测试"])

@testAutomationController.get("/cases")
async def get_test_cases(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    test_type: Optional[str] = Query(None), is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TestAutomationService(db)
        result = await service.get_case_list(page, page_size, test_type, is_active)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@testAutomationController.get("/cases/all")
async def get_all_cases(test_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        cases = await service.get_all_cases(test_type)
        return ResponseUtil.success(data=cases)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@testAutomationController.post("/cases")
@Log(title="自动化测试", business_type=BusinessType.INSERT)
async def add_test_case(case: TestCaseCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        case_data = case.model_dump()
        case_data['test_steps'] = json.dumps(case_data['test_steps'])
        case_data['create_by'] = '管理员'
        result = await service.add_case(case_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@testAutomationController.put("/cases/{case_id}")
@Log(title="自动化测试", business_type=BusinessType.UPDATE)
async def update_test_case(case_id: int, case: TestCaseCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        case_data = case.model_dump(exclude_unset=True)
        if case_data.get('test_steps'):
            case_data['test_steps'] = json.dumps(case_data['test_steps'])
        result = await service.update_case(case_id, case_data)
        if not result:
            return ResponseUtil.error(msg="用例不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@testAutomationController.delete("/cases/{case_id}")
@Log(title="自动化测试", business_type=BusinessType.DELETE)
async def delete_test_case(case_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        await service.delete_case(case_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@testAutomationController.post("/execute")
@Log(title="自动化测试", business_type=BusinessType.INSERT)
async def start_test_execution(execution: TestExecutionCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        result = await service.start_execution(
            execution.device_id, execution.device_name,
            execution.case_ids, execute_by='管理员'
        )
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@testAutomationController.get("/executions")
async def get_test_executions(
    device_id: Optional[int] = Query(None),
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = TestAutomationService(db)
        result = await service.get_execution_list(device_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@testAutomationController.get("/executions/{execution_id}")
async def get_test_execution_details(execution_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = TestAutomationService(db)
        result = await service.get_execution_details(execution_id)
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 文档生成 ====================

docGeneratorController = APIRouter(prefix="/network/doc-generator", tags=["网络管理-文档生成"])

@docGeneratorController.get("/templates")
async def get_doc_templates(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    doc_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DocGeneratorService(db)
        result = await service.get_template_list(page, page_size, doc_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@docGeneratorController.get("/templates/all")
async def get_all_doc_templates(doc_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)):
    try:
        service = DocGeneratorService(db)
        templates = await service.get_all_templates(doc_type)
        return ResponseUtil.success(data=templates)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@docGeneratorController.post("/templates")
@Log(title="文档生成", business_type=BusinessType.INSERT)
async def add_doc_template(template: DocTemplateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocGeneratorService(db)
        template_data = template.model_dump()
        if template_data.get('variables'):
            template_data['variables'] = json.dumps(template_data['variables'])
        template_data['create_by'] = '管理员'
        result = await service.add_template(template_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@docGeneratorController.post("/generate")
@Log(title="文档生成", business_type=BusinessType.INSERT)
async def generate_document(doc: DocGenerateCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = DocGeneratorService(db)
        result = await service.generate_document(doc.template_id, doc.variables, doc.device_id, create_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@docGeneratorController.get("/documents")
async def get_generated_documents(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    doc_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = DocGeneratorService(db)
        result = await service.get_doc_list(page, page_size, doc_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))


# ==================== 高级报表 ====================

advancedReportController = APIRouter(prefix="/network/advanced-report", tags=["网络管理-高级报表"])

@advancedReportController.get("/list")
async def get_report_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    report_type: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = AdvancedReportService(db)
        result = await service.get_report_list(page, page_size, report_type)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedReportController.get("/all")
async def get_all_reports(db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedReportService(db)
        reports = await service.get_all_reports()
        return ResponseUtil.success(data=reports)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedReportController.post("")
@Log(title="高级报表", business_type=BusinessType.INSERT)
async def add_report(report: AdvancedReportCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedReportService(db)
        report_data = report.model_dump()
        if report_data.get('data_sources'):
            report_data['data_sources'] = json.dumps(report_data['data_sources'])
        if report_data.get('metrics'):
            report_data['metrics'] = json.dumps(report_data['metrics'])
        if report_data.get('chart_config'):
            report_data['chart_config'] = json.dumps(report_data['chart_config'])
        report_data['create_by'] = '管理员'
        result = await service.add_report(report_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@advancedReportController.put("/{report_id}")
@Log(title="高级报表", business_type=BusinessType.UPDATE)
async def update_report(report_id: int, report: AdvancedReportCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedReportService(db)
        report_data = report.model_dump(exclude_unset=True)
        if report_data.get('data_sources'):
            report_data['data_sources'] = json.dumps(report_data['data_sources'])
        if report_data.get('metrics'):
            report_data['metrics'] = json.dumps(report_data['metrics'])
        if report_data.get('chart_config'):
            report_data['chart_config'] = json.dumps(report_data['chart_config'])
        result = await service.update_report(report_id, report_data)
        if not result:
            return ResponseUtil.error(msg="报表不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@advancedReportController.delete("/{report_id}")
@Log(title="高级报表", business_type=BusinessType.DELETE)
async def delete_report(report_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedReportService(db)
        await service.delete_report(report_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@advancedReportController.post("/{report_id}/generate")
@Log(title="高级报表", business_type=BusinessType.INSERT)
async def generate_report(report_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = AdvancedReportService(db)
        result = await service.generate_report(report_id, generate_by='管理员')
        return ResponseUtil.success(data=result)
    except ValueError as e:
        return ResponseUtil.error(msg=str(e))
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@advancedReportController.get("/{report_id}/history")
async def get_report_history(
    report_id: int, page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = AdvancedReportService(db)
        result = await service.get_history_list(report_id, page, page_size)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))
