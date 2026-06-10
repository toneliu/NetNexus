from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
import json

from config.get_db import get_db
from module_network.service.sla_qos_nat_vpn_lb_service import (
    SlaService, QosService, NatService, VpnService, LoadBalanceService
)
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class SlaCreate(BaseModel):
    name: str
    sla_type: str
    target_value: float
    target_unit: str
    threshold_warning: Optional[float] = None
    threshold_critical: Optional[float] = None
    measure_interval: Optional[int] = 300
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    service_name: Optional[str] = None
    customer_name: Optional[str] = None
    contract_no: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None

class QosPolicyCreate(BaseModel):
    name: str
    policy_type: str
    priority: Optional[int] = 0
    device_id: Optional[int] = None
    interface_name: Optional[str] = None
    match_conditions: Optional[dict] = None
    action_config: Optional[dict] = None
    bandwidth_limit: Optional[float] = None
    burst_size: Optional[int] = None
    dscp_marking: Optional[str] = None
    queue_type: Optional[str] = None
    is_active: Optional[bool] = True
    description: Optional[str] = None

class NatRuleCreate(BaseModel):
    name: str
    nat_type: str
    direction: str
    device_id: Optional[int] = None
    inside_local: Optional[str] = None
    inside_global: Optional[str] = None
    outside_local: Optional[str] = None
    outside_global: Optional[str] = None
    protocol: Optional[str] = None
    local_port: Optional[int] = None
    global_port: Optional[int] = None
    acl_number: Optional[int] = None
    pool_name: Optional[str] = None
    is_active: Optional[bool] = True
    description: Optional[str] = None

class VpnTunnelCreate(BaseModel):
    name: str
    vpn_type: str
    device_id: Optional[int] = None
    local_endpoint: Optional[str] = None
    remote_endpoint: Optional[str] = None
    local_subnet: Optional[str] = None
    remote_subnet: Optional[str] = None
    pre_shared_key: Optional[str] = None
    encryption: Optional[str] = None
    authentication: Optional[str] = None
    dh_group: Optional[int] = None
    ike_version: Optional[int] = 2
    lifetime: Optional[int] = None
    description: Optional[str] = None

class LbVirtualServiceCreate(BaseModel):
    name: str
    vip: str
    vport: int
    protocol: Optional[str] = 'tcp'
    lb_method: Optional[str] = 'roundrobin'
    persistence: Optional[str] = None
    health_check: Optional[dict] = None
    max_connections: Optional[int] = None
    description: Optional[str] = None

class LbRealServerCreate(BaseModel):
    name: Optional[str] = None
    ip_address: str
    port: int
    weight: Optional[int] = 100
    max_connections: Optional[int] = None
    status: Optional[str] = 'active'

# ==================== SLA管理 ====================

slaController = APIRouter(prefix="/network/sla", tags=["网络管理-SLA管理"])

@slaController.get("/list")
async def get_sla_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    sla_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = SlaService(db)
        result = await service.get_sla_list(page, page_size, sla_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@slaController.get("/all")
async def get_all_slas(db: AsyncSession = Depends(get_db)):
    try:
        service = SlaService(db)
        slas = await service.get_all_slas()
        return ResponseUtil.success(data=slas)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@slaController.get("/stats")
async def get_sla_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = SlaService(db)
        stats = await service.get_sla_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@slaController.post("")
@Log(title="SLA管理", business_type=BusinessType.INSERT)
async def add_sla(sla: SlaCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SlaService(db)
        sla_data = sla.model_dump()
        sla_data['create_by'] = '管理员'
        result = await service.add_sla(sla_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@slaController.put("/{sla_id}")
@Log(title="SLA管理", business_type=BusinessType.UPDATE)
async def update_sla(sla_id: int, sla: SlaCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = SlaService(db)
        result = await service.update_sla(sla_id, sla.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="SLA不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@slaController.delete("/{sla_id}")
@Log(title="SLA管理", business_type=BusinessType.DELETE)
async def delete_sla(sla_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = SlaService(db)
        await service.delete_sla(sla_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== QoS管理 ====================

qosController = APIRouter(prefix="/network/qos", tags=["网络管理-QoS管理"])

@qosController.get("/policy/list")
async def get_policy_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    policy_type: Optional[str] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = QosService(db)
        result = await service.get_policy_list(page, page_size, policy_type, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@qosController.get("/policy/all")
async def get_all_policies(db: AsyncSession = Depends(get_db)):
    try:
        service = QosService(db)
        policies = await service.get_all_policies()
        return ResponseUtil.success(data=policies)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@qosController.post("/policy")
@Log(title="QoS管理", business_type=BusinessType.INSERT)
async def add_policy(policy: QosPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = QosService(db)
        policy_data = policy.model_dump()
        if policy_data.get('match_conditions'):
            policy_data['match_conditions'] = json.dumps(policy_data['match_conditions'])
        if policy_data.get('action_config'):
            policy_data['action_config'] = json.dumps(policy_data['action_config'])
        policy_data['create_by'] = '管理员'
        result = await service.add_policy(policy_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@qosController.put("/policy/{policy_id}")
@Log(title="QoS管理", business_type=BusinessType.UPDATE)
async def update_policy(policy_id: int, policy: QosPolicyCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = QosService(db)
        policy_data = policy.model_dump(exclude_unset=True)
        if policy_data.get('match_conditions'):
            policy_data['match_conditions'] = json.dumps(policy_data['match_conditions'])
        if policy_data.get('action_config'):
            policy_data['action_config'] = json.dumps(policy_data['action_config'])
        result = await service.update_policy(policy_id, policy_data)
        if not result:
            return ResponseUtil.error(msg="策略不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@qosController.delete("/policy/{policy_id}")
@Log(title="QoS管理", business_type=BusinessType.DELETE)
async def delete_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = QosService(db)
        await service.delete_policy(policy_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== NAT管理 ====================

natController = APIRouter(prefix="/network/nat", tags=["网络管理-NAT管理"])

@natController.get("/rule/list")
async def get_nat_rule_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    nat_type: Optional[str] = Query(None), device_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = NatService(db)
        result = await service.get_rule_list(page, page_size, nat_type, device_id)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@natController.get("/rule/all")
async def get_all_nat_rules(db: AsyncSession = Depends(get_db)):
    try:
        service = NatService(db)
        rules = await service.get_all_rules()
        return ResponseUtil.success(data=rules)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@natController.post("/rule")
@Log(title="NAT管理", business_type=BusinessType.INSERT)
async def add_nat_rule(rule: NatRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = NatService(db)
        rule_data = rule.model_dump()
        rule_data['create_by'] = '管理员'
        result = await service.add_rule(rule_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@natController.put("/rule/{rule_id}")
@Log(title="NAT管理", business_type=BusinessType.UPDATE)
async def update_nat_rule(rule_id: int, rule: NatRuleCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = NatService(db)
        result = await service.update_rule(rule_id, rule.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="规则不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@natController.delete("/rule/{rule_id}")
@Log(title="NAT管理", business_type=BusinessType.DELETE)
async def delete_nat_rule(rule_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = NatService(db)
        await service.delete_rule(rule_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== VPN管理 ====================

vpnController = APIRouter(prefix="/network/vpn", tags=["网络管理-VPN管理"])

@vpnController.get("/tunnel/list")
async def get_vpn_tunnel_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    vpn_type: Optional[str] = Query(None), status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    try:
        service = VpnService(db)
        result = await service.get_tunnel_list(page, page_size, vpn_type, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vpnController.get("/tunnel/all")
async def get_all_vpn_tunnels(db: AsyncSession = Depends(get_db)):
    try:
        service = VpnService(db)
        tunnels = await service.get_all_tunnels()
        return ResponseUtil.success(data=tunnels)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vpnController.get("/stats")
async def get_vpn_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = VpnService(db)
        stats = await service.get_vpn_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@vpnController.post("/tunnel")
@Log(title="VPN管理", business_type=BusinessType.INSERT)
async def add_vpn_tunnel(tunnel: VpnTunnelCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VpnService(db)
        tunnel_data = tunnel.model_dump()
        tunnel_data['create_by'] = '管理员'
        result = await service.add_tunnel(tunnel_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@vpnController.put("/tunnel/{tunnel_id}")
@Log(title="VPN管理", business_type=BusinessType.UPDATE)
async def update_vpn_tunnel(tunnel_id: int, tunnel: VpnTunnelCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = VpnService(db)
        result = await service.update_tunnel(tunnel_id, tunnel.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="隧道不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@vpnController.delete("/tunnel/{tunnel_id}")
@Log(title="VPN管理", business_type=BusinessType.DELETE)
async def delete_vpn_tunnel(tunnel_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = VpnService(db)
        await service.delete_tunnel(tunnel_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")


# ==================== 负载均衡管理 ====================

loadBalanceController = APIRouter(prefix="/network/load-balance", tags=["网络管理-负载均衡"])

@loadBalanceController.get("/service/list")
async def get_lb_service_list(
    page: int = Query(1, ge=1), page_size: int = Query(10, ge=1, le=100),
    status: Optional[str] = Query(None), db: AsyncSession = Depends(get_db)
):
    try:
        service = LoadBalanceService(db)
        result = await service.get_service_list(page, page_size, status)
        return ResponseUtil.success(vars(result) if hasattr(result, '__dict__') else result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@loadBalanceController.get("/service/all")
async def get_all_lb_services(db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        services = await service.get_all_services()
        return ResponseUtil.success(data=services)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@loadBalanceController.get("/service/{service_id}")
async def get_lb_service(service_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        result = await service.get_service_by_id(service_id)
        if not result:
            return ResponseUtil.error(msg="服务不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@loadBalanceController.get("/stats")
async def get_lb_stats(db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        stats = await service.get_lb_stats()
        return ResponseUtil.success(data=stats)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@loadBalanceController.post("/service")
@Log(title="负载均衡", business_type=BusinessType.INSERT)
async def add_lb_service(lb_service: LbVirtualServiceCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        service_data = lb_service.model_dump()
        if service_data.get('health_check'):
            service_data['health_check'] = json.dumps(service_data['health_check'])
        service_data['create_by'] = '管理员'
        result = await service.add_service(service_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@loadBalanceController.put("/service/{service_id}")
@Log(title="负载均衡", business_type=BusinessType.UPDATE)
async def update_lb_service(service_id: int, lb_service: LbVirtualServiceCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        service_data = lb_service.model_dump(exclude_unset=True)
        if service_data.get('health_check'):
            service_data['health_check'] = json.dumps(service_data['health_check'])
        result = await service.update_service(service_id, service_data)
        if not result:
            return ResponseUtil.error(msg="服务不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@loadBalanceController.delete("/service/{service_id}")
@Log(title="负载均衡", business_type=BusinessType.DELETE)
async def delete_lb_service(service_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service_service = LoadBalanceService(db)
        await service_service.delete_service(service_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")

@loadBalanceController.post("/service/{service_id}/server")
@Log(title="负载均衡", business_type=BusinessType.INSERT)
async def add_lb_server(service_id: int, server: LbRealServerCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        server_data = server.model_dump()
        server_data['service_id'] = service_id
        result = await service.add_server(server_data)
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"添加失败: {str(e)}")

@loadBalanceController.get("/service/{service_id}/servers")
async def get_lb_servers(service_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        servers = await service.get_servers_by_service(service_id)
        return ResponseUtil.success(data=servers)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@loadBalanceController.put("/server/{server_id}")
@Log(title="负载均衡", business_type=BusinessType.UPDATE)
async def update_lb_server(server_id: int, server: LbRealServerCreate, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        result = await service.update_server(server_id, server.model_dump(exclude_unset=True))
        if not result:
            return ResponseUtil.error(msg="服务器不存在")
        return ResponseUtil.success(data=result)
    except Exception as e:
        return ResponseUtil.error(msg=f"更新失败: {str(e)}")

@loadBalanceController.delete("/server/{server_id}")
@Log(title="负载均衡", business_type=BusinessType.DELETE)
async def delete_lb_server(server_id: int, db: AsyncSession = Depends(get_db)):
    try:
        service = LoadBalanceService(db)
        await service.delete_server(server_id)
        return ResponseUtil.success(msg="删除成功")
    except Exception as e:
        return ResponseUtil.error(msg=f"删除失败: {str(e)}")
