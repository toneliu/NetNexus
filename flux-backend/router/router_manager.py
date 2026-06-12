from fastapi import APIRouter

from module_admin.controller.cache_controller import cacheController
from module_admin.controller.captcha_controller import captchaController
from module_admin.controller.car_driver_controller import carDriverController
from module_admin.controller.common_controller import commonController
from module_admin.controller.config_controller import configController
from module_admin.controller.dept_controller import deptController
from module_admin.controller.dict_controller import dictController
from module_admin.controller.import_controller import importController
from module_admin.controller.log_controller import logController
from module_admin.controller.login_controller import loginController
from module_admin.controller.job_controller import jobController
from module_admin.controller.menu_controller import menuController
from module_admin.controller.notice_controller import noticeController
from module_admin.controller.online_controller import onlineController
from module_admin.controller.post_controler import postController
from module_admin.controller.role_controller import roleController
from module_admin.controller.server_controller import serverController
from module_admin.controller.student_info_controller import studentInfoController
from module_admin.controller.sys_form_controller import sysFormController
from module_admin.controller.sys_form_data_controller import sysFormDataController
from module_admin.controller.sys_table_controller import sysTableController
from module_admin.controller.user_controller import userController
from module_admin.controller.word_template_controller import wordTemplateController
from module_app.controller.app_login_controller import appLoginController
from module_gen.controller.gen_controller import gen1Controller
from module_website.controller.home_controller import homeRouter
from module_admin.controller.switch_controller import switchController
from module_network.controller.network_device_controller import (
    networkDeviceController, networkHostController, ipPoolController,
    ipConflictController, deviceConnectionController, scheduledTaskController,
    networkDashboardController
)
from module_network.controller.ip_mac_apply_controller import ipMacApplyController, ipMacBindController
from module_network.controller.device_ledger_controller import (
    roomController, cabinetController, deviceLedgerController, maintenanceController
)
from module_network.controller.plugin_controller import (
    pluginController, configBackupController, inspectionController, trafficController
)
from module_network.controller.web_ssh_controller import webSshController
from module_network.controller.discovery_alert_controller import (
    discoveryController, alertController
)
from module_network.controller.topology_controller import topologyController
from module_network.controller.advanced_controller import (
    deviceGroupController, batchCommandController, userCommandController,
    deviceTagController, configVersionController
)
from module_network.controller.snmp_trap_workflow_controller import (
    snmpTrapController, configTemplateController, workflowController,
    performanceController, eventLogController
)
from module_network.controller.vlan_acl_firmware_controller import (
    vlanController, aclController, firmwareController, complianceController, bandwidthReportController
)
from module_network.controller.ipam_change_doc_controller import (
    ipamController, changeController, documentController, configDiffController, dashboardWidgetController
)
from module_network.controller.advanced_analytics_controller import (
    automationScriptController, capacityPlanController, securityScanController,
    behaviorAnalysisController, apiManagementController
)
from module_network.controller.wireless_tenant_report_controller import (
    wirelessController, tenantController, reportController, ztpController, simulationController
)
from module_network.controller.health_audit_integration_controller import (
    healthScoreController, predictiveMaintenanceController, autoRemediationController,
    auditTrailController, integrationController, benchmarkController
)
from module_network.controller.digital_twin_intent_controller import (
    digitalTwinController, intentController, closedLoopController,
    sparePartController, vendorController
)
from module_network.controller.sla_qos_nat_vpn_lb_controller import (
    slaController, qosController, natController, vpnController, loadBalanceController
)
from module_network.controller.policy_compliance_lifecycle_controller import (
    securityPolicyController, compliancePolicyController, ipLifecycleController, orchestrationController
)
from module_network.controller.traffic_analysis_config_git_controller import (
    trafficAnalysisController, configGitController, testAutomationController,
    docGeneratorController, advancedReportController
)
from module_network.controller.ansible_snmp_polling_controller import (
    ansibleController, snmpPollingController, configRollbackController,
    backupScheduleController, baselineController, rootCauseController
)
from module_network.controller.device_lifecycle_compliance_controller import (
    deviceLifecycleController, configComplianceController, deviceMonitorController,
    performanceRecommendationController, vendorAdapterController,
    changeWindowController, maintenanceCalendarController
)
from module_network.controller.automation_engine_controller import (
    automationEngineController, configTemplateController,
    securityAuditController, networkBaselineController
)
from module_network.controller.cdp_service_monitor_controller import (
    lldpController, serviceMonitorController, cableController,
    patchPanelController, alertEscalationController, portMappingController
)
from module_network.controller.netflow_rack_visual_controller import (
    flowCollectorController, deviceEnvironmentController, rackUnitController,
    backupPolicyController, eventCorrelationController, capacityForecastController
)
from module_network.controller.policy_compliance_batch_controller import (
    policyComplianceController, batchConfigController, benchmarkController,
    topologyNodeController, deviceHealthCheckController
)
from module_network.controller.template_engine_firmware_controller import (
    advancedTemplateController, firmwareRepoController, performanceDashboardController,
    metricDefinitionController, auditLogController, configBaselineController
)
from module_network.controller.config_diff_diagnostic_controller import (
    configDiffController, batchOperationController, diagnosticController,
    assetController, knowledgeController, configSnippetController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.enhanced_monitoring_controller import (
    portStatusController, alertRuleEngineController, backupStrategyController, performanceReportController
)
from module_network.controller.config_management_enhanced_controller import (
    configTemplateLibraryController, configSnippetLibraryController,
    firmwareUpgradePlanController, monitorDashboardController,
    batchConfigJobController, documentEnhancedController
)
from module_network.controller.config_management_enhanced_controller import (
    configTemplateLibraryController, configSnippetLibraryController,
    firmwareUpgradePlanController, monitorDashboardController,
    batchConfigJobController, documentEnhancedController
)

admin_controllers = [
    {'router': loginController, 'tags': ['登录模块']},
    {'router': captchaController, 'tags': ['验证码模块']},
    {'router': userController, 'tags': ['系统管理-用户管理']},
    {'router': roleController, 'tags': ['系统管理-角色管理']},
    {'router': menuController, 'tags': ['系统管理-菜单管理']},
    {'router': sysTableController, 'tags': ['系统管理-表格管理']},
    {'router': deptController, 'tags': ['系统管理-部门管理']},
    {'router': postController, 'tags': ['系统管理-岗位管理']},
    {'router': dictController, 'tags': ['系统管理-字典管理']},
    {'router': configController, 'tags': ['系统管理-参数管理']},
    {'router': noticeController, 'tags': ['系统管理-通知公告管理']},
    {'router': logController, 'tags': ['系统管理-日志管理']},
    {'router': onlineController, 'tags': ['系统监控-在线用户']},
    {'router': jobController, 'tags': ['系统监控-定时任务']},
    {'router': serverController, 'tags': ['系统监控-菜单管理']},
    {'router': cacheController, 'tags': ['系统监控-缓存监控']},
    {'router': commonController, 'tags': ['通用模块']},
    {'router': gen1Controller, 'tags': ['系统工具-代码生成']},
    {'router': sysFormController, 'tags': ['系统工具-表单构建']},
    {'router': sysFormDataController, 'tags': ['系统工具-表单构建']},
    {'router': homeRouter, 'tags': ['产品官网']},
    {'router': carDriverController, 'tags': ['测试业务']},
    {'router': studentInfoController, 'tags': ['测试业务']},
    {'router': importController, 'tags': ['导入数据']},
    {'router': wordTemplateController, 'tags': ['系统工具-Word模板管理']},
    {'router': switchController, 'tags': ['系统管理-交换机管理']},
    {'router': networkDashboardController, 'tags': ['网络管理-仪表板']},
    {'router': networkDeviceController, 'tags': ['网络管理-设备管理']},
    {'router': networkHostController, 'tags': ['网络管理-终端管理']},
    {'router': ipPoolController, 'tags': ['网络管理-地址池']},
    {'router': ipConflictController, 'tags': ['网络管理-IP冲突']},
    {'router': deviceConnectionController, 'tags': ['网络管理-设备连接']},
    {'router': scheduledTaskController, 'tags': ['网络管理-定时任务']},
    {'router': ipMacApplyController, 'tags': ['网络管理-IP/MAC申请']},
    {'router': ipMacBindController, 'tags': ['网络管理-IP/MAC绑定']},
    {'router': roomController, 'tags': ['网络管理-机房管理']},
    {'router': cabinetController, 'tags': ['网络管理-机柜管理']},
    {'router': deviceLedgerController, 'tags': ['网络管理-设备台账']},
    {'router': maintenanceController, 'tags': ['网络管理-维护记录']},
    {'router': pluginController, 'tags': ['网络管理-插件管理']},
    {'router': configBackupController, 'tags': ['网络管理-配置备份']},
    {'router': inspectionController, 'tags': ['网络管理-巡检管理']},
    {'router': trafficController, 'tags': ['网络管理-流量监控']},
    {'router': webSshController, 'tags': ['网络管理-WebSSH']},
    {'router': discoveryController, 'tags': ['网络管理-设备发现']},
    {'router': alertController, 'tags': ['网络管理-告警管理']},
    {'router': topologyController, 'tags': ['网络管理-网络拓扑']},
    {'router': deviceGroupController, 'tags': ['网络管理-设备分组']},
    {'router': batchCommandController, 'tags': ['网络管理-批量命令']},
    {'router': userCommandController, 'tags': ['网络管理-自定义命令']},
    {'router': deviceTagController, 'tags': ['网络管理-设备标签']},
    {'router': configVersionController, 'tags': ['网络管理-配置版本']},
    {'router': snmpTrapController, 'tags': ['网络管理-SNMP Trap']},
    {'router': configTemplateController, 'tags': ['网络管理-配置模板']},
    {'router': workflowController, 'tags': ['网络管理-自动化工作流']},
    {'router': performanceController, 'tags': ['网络管理-性能监控']},
    {'router': eventLogController, 'tags': ['网络管理-事件日志']},
    {'router': vlanController, 'tags': ['网络管理-VLAN管理']},
    {'router': aclController, 'tags': ['网络管理-ACL管理']},
    {'router': firmwareController, 'tags': ['网络管理-固件管理']},
    {'router': complianceController, 'tags': ['网络管理-合规检查']},
    {'router': bandwidthReportController, 'tags': ['网络管理-带宽报表']},
    {'router': ipamController, 'tags': ['网络管理-IPAM管理']},
    {'router': changeController, 'tags': ['网络管理-变更管理']},
    {'router': documentController, 'tags': ['网络管理-网络文档']},
    {'router': configDiffController, 'tags': ['网络管理-配置差异']},
    {'router': dashboardWidgetController, 'tags': ['网络管理-仪表板组件']},
    {'router': automationScriptController, 'tags': ['网络管理-自动化脚本']},
    {'router': capacityPlanController, 'tags': ['网络管理-容量规划']},
    {'router': securityScanController, 'tags': ['网络管理-安全扫描']},
    {'router': behaviorAnalysisController, 'tags': ['网络管理-行为分析']},
    {'router': apiManagementController, 'tags': ['网络管理-API管理']},
    {'router': wirelessController, 'tags': ['网络管理-无线网络']},
    {'router': tenantController, 'tags': ['网络管理-租户管理']},
    {'router': reportController, 'tags': ['网络管理-报表管理']},
    {'router': ztpController, 'tags': ['网络管理-零配置部署']},
    {'router': simulationController, 'tags': ['网络管理-网络仿真']},
    {'router': healthScoreController, 'tags': ['网络管理-健康评分']},
    {'router': predictiveMaintenanceController, 'tags': ['网络管理-预测性维护']},
    {'router': autoRemediationController, 'tags': ['网络管理-自动修复']},
    {'router': auditTrailController, 'tags': ['网络管理-审计追踪']},
    {'router': integrationController, 'tags': ['网络管理-集成管理']},
    {'router': benchmarkController, 'tags': ['网络管理-基准测试']},
    {'router': digitalTwinController, 'tags': ['网络管理-数字孪生']},
    {'router': intentController, 'tags': ['网络管理-意图网络']},
    {'router': closedLoopController, 'tags': ['网络管理-闭环自动化']},
    {'router': sparePartController, 'tags': ['网络管理-备件管理']},
    {'router': vendorController, 'tags': ['网络管理-供应商管理']},
    {'router': slaController, 'tags': ['网络管理-SLA管理']},
    {'router': qosController, 'tags': ['网络管理-QoS管理']},
    {'router': natController, 'tags': ['网络管理-NAT管理']},
    {'router': vpnController, 'tags': ['网络管理-VPN管理']},
    {'router': loadBalanceController, 'tags': ['网络管理-负载均衡']},
    {'router': securityPolicyController, 'tags': ['网络管理-安全策略']},
    {'router': compliancePolicyController, 'tags': ['网络管理-合规管理']},
    {'router': ipLifecycleController, 'tags': ['网络管理-IP生命周期']},
    {'router': orchestrationController, 'tags': ['网络管理-自动化编排']},
    {'router': trafficAnalysisController, 'tags': ['网络管理-流量分析']},
    {'router': configGitController, 'tags': ['网络管理-配置版本控制']},
    {'router': testAutomationController, 'tags': ['网络管理-自动化测试']},
    {'router': docGeneratorController, 'tags': ['网络管理-文档生成']},
    {'router': advancedReportController, 'tags': ['网络管理-高级报表']},
    {'router': ansibleController, 'tags': ['网络管理-Ansible集成']},
    {'router': snmpPollingController, 'tags': ['网络管理-SNMP轮询']},
    {'router': configRollbackController, 'tags': ['网络管理-配置回滚']},
    {'router': backupScheduleController, 'tags': ['网络管理-备份计划']},
    {'router': baselineController, 'tags': ['网络管理-性能基线']},
    {'router': rootCauseController, 'tags': ['网络管理-根因分析']},
    {'router': deviceLifecycleController, 'tags': ['网络管理-设备生命周期']},
    {'router': configComplianceController, 'tags': ['网络管理-配置合规']},
    {'router': deviceMonitorController, 'tags': ['网络管理-设备监控']},
    {'router': performanceRecommendationController, 'tags': ['网络管理-性能优化']},
    {'router': vendorAdapterController, 'tags': ['网络管理-厂商适配器']},
    {'router': changeWindowController, 'tags': ['网络管理-变更窗口']},
    {'router': maintenanceCalendarController, 'tags': ['网络管理-维护日历']},
    {'router': automationEngineController, 'tags': ['网络管理-自动化引擎']},
    {'router': configTemplateController, 'tags': ['网络管理-配置模板管理']},
    {'router': securityAuditController, 'tags': ['网络管理-安全审计']},
    {'router': networkBaselineController, 'tags': ['网络管理-网络基线']},
    {'router': lldpController, 'tags': ['网络管理-链路发现']},
    {'router': serviceMonitorController, 'tags': ['网络管理-服务监控']},
    {'router': cableController, 'tags': ['网络管理-线缆管理']},
    {'router': patchPanelController, 'tags': ['网络管理-配线架']},
    {'router': alertEscalationController, 'tags': ['网络管理-告警升级']},
    {'router': portMappingController, 'tags': ['网络管理-端口映射']},
    {'router': flowCollectorController, 'tags': ['网络管理-NetFlow采集器']},
    {'router': deviceEnvironmentController, 'tags': ['网络管理-设备环境']},
    {'router': rackUnitController, 'tags': ['网络管理-机柜U位']},
    {'router': backupPolicyController, 'tags': ['网络管理-备份策略']},
    {'router': eventCorrelationController, 'tags': ['网络管理-事件关联']},
    {'router': capacityForecastController, 'tags': ['网络管理-容量预测']},
    {'router': policyComplianceController, 'tags': ['网络管理-策略合规']},
    {'router': batchConfigController, 'tags': ['网络管理-批量配置']},
    {'router': benchmarkController, 'tags': ['网络管理-基准测试']},
    {'router': topologyNodeController, 'tags': ['网络管理-拓扑节点']},
    {'router': deviceHealthCheckController, 'tags': ['网络管理-设备健康']},
    {'router': advancedTemplateController, 'tags': ['网络管理-高级模板']},
    {'router': firmwareRepoController, 'tags': ['网络管理-固件仓库']},
    {'router': performanceDashboardController, 'tags': ['网络管理-性能仪表板']},
    {'router': metricDefinitionController, 'tags': ['网络管理-指标定义']},
    {'router': auditLogController, 'tags': ['网络管理-审计日志']},
    {'router': configBaselineController, 'tags': ['网络管理-配置基线']},
    {'router': configDiffController, 'tags': ['网络管理-配置对比']},
    {'router': batchOperationController, 'tags': ['网络管理-批量操作']},
    {'router': diagnosticController, 'tags': ['网络管理-诊断工具']},
    {'router': assetController, 'tags': ['网络管理-资产管理']},
    {'router': knowledgeController, 'tags': ['网络管理-知识库']},
    {'router': configSnippetController, 'tags': ['网络管理-配置片段']},
    {'router': portStatusController, 'tags': ['网络管理-端口状态']},
    {'router': alertRuleEngineController, 'tags': ['网络管理-告警规则']},
    {'router': backupStrategyController, 'tags': ['网络管理-备份策略']},
    {'router': performanceReportController, 'tags': ['网络管理-性能报告']},
    {'router': configTemplateLibraryController, 'tags': ['网络管理-配置模板库']},
    {'router': configSnippetLibraryController, 'tags': ['网络管理-配置片段库']},
    {'router': firmwareUpgradePlanController, 'tags': ['网络管理-固件升级计划']},
    {'router': monitorDashboardController, 'tags': ['网络管理-监控大屏']},
    {'router': batchConfigJobController, 'tags': ['网络管理-批量配置任务']},
    {'router': documentEnhancedController, 'tags': ['网络管理-网络文档']},
]

app_controllers = [
    {'router': appLoginController, 'prefix': '/wechat', 'tags': ['登录模块']},
]

def get_admin_router():
    admin_router = APIRouter(prefix="")
    for controller in admin_controllers:
        admin_router.include_router(router=controller.get('router'), tags=controller.get('tags'))
    return admin_router

def get_app_router():
    app_router = APIRouter(prefix="/api/v1")
    for controller in app_controllers:
        app_router.include_router(router=controller.get('router'), prefix=controller.get('prefix') ,
                                  tags=controller.get('tags'))
    return app_router


def register_router():
    all_router = APIRouter()
    all_router.include_router(router=get_admin_router())
    all_router.include_router(router=get_app_router())
    return all_router

