from sqlalchemy import select, func, and_, or_, desc, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import json

from module_network.entity.vlan_acl_firmware_entities import (
    NetVlan, NetVlanPort, NetAcl, NetAclRule, NetFirmware, NetFirmwareUpgrade,
    NetComplianceRule, NetComplianceCheck, NetBandwidthReport
)
from utils.page_util import PageUtil, PageResponseModel


class VlanService:
    """VLAN服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_vlan_list(self, page: int = 1, page_size: int = 10,
                            status: str = None, keyword: str = None) -> PageResponseModel:
        """获取VLAN列表"""
        query = select(NetVlan)
        if status:
            query = query.where(NetVlan.status == status)
        if keyword:
            query = query.where(or_(
                NetVlan.name.like(f"%{keyword}%"),
                NetVlan.vlan_id.cast(str).like(f"%{keyword}%")
            ))
        query = query.order_by(NetVlan.vlan_id)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_vlans(self) -> List[Dict]:
        """获取所有VLAN"""
        result = await self.db.execute(
            select(NetVlan).where(NetVlan.status == 'active').order_by(NetVlan.vlan_id)
        )
        vlans = result.scalars().all()
        return [self._vlan_to_dict(v) for v in vlans]

    async def get_vlan_by_id(self, vlan_id: int) -> Optional[Dict]:
        """获取VLAN详情"""
        result = await self.db.execute(select(NetVlan).where(NetVlan.id == vlan_id))
        vlan = result.scalars().first()
        return self._vlan_to_dict(vlan) if vlan else None

    async def add_vlan(self, vlan_data: dict) -> Dict:
        """添加VLAN"""
        vlan = NetVlan(**vlan_data)
        self.db.add(vlan)
        await self.db.flush()
        await self.db.commit()
        return self._vlan_to_dict(vlan)

    async def update_vlan(self, vlan_id: int, vlan_data: dict) -> Optional[Dict]:
        """更新VLAN"""
        result = await self.db.execute(select(NetVlan).where(NetVlan.id == vlan_id))
        vlan = result.scalars().first()
        if not vlan:
            return None
        for key, value in vlan_data.items():
            if hasattr(vlan, key):
                setattr(vlan, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._vlan_to_dict(vlan)

    async def delete_vlan(self, vlan_id: int) -> bool:
        """删除VLAN"""
        await self.db.execute(delete(NetVlanPort).where(NetVlanPort.vlan_id == vlan_id))
        await self.db.execute(delete(NetVlan).where(NetVlan.id == vlan_id))
        await self.db.commit()
        return True

    async def add_vlan_port(self, vlan_id: int, device_id: int, port_name: str, port_type: str = 'access') -> Dict:
        """添加VLAN端口"""
        port = NetVlanPort(vlan_id=vlan_id, device_id=device_id, port_name=port_name, port_type=port_type)
        self.db.add(port)
        await self.db.flush()
        await self.db.commit()
        return {'id': port.id, 'vlan_id': vlan_id, 'port_name': port_name}

    async def get_vlan_ports(self, vlan_id: int) -> List[Dict]:
        """获取VLAN端口"""
        result = await self.db.execute(
            select(NetVlanPort).where(NetVlanPort.vlan_id == vlan_id)
        )
        ports = result.scalars().all()
        return [{'id': p.id, 'device_id': p.device_id, 'port_name': p.port_name, 'port_type': p.port_type} for p in ports]

    def _vlan_to_dict(self, vlan: NetVlan) -> Dict:
        return {
            'id': vlan.id, 'vlan_id': vlan.vlan_id, 'name': vlan.name,
            'description': vlan.description, 'ip_address': vlan.ip_address,
            'subnet_mask': vlan.subnet_mask, 'status': vlan.status,
            'device_count': vlan.device_count, 'port_count': vlan.port_count,
            'create_time': vlan.create_time.strftime('%Y-%m-%d %H:%M:%S') if vlan.create_time else None,
        }


class AclService:
    """ACL服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_acl_list(self, page: int = 1, page_size: int = 10,
                           device_id: int = None, acl_type: str = None) -> PageResponseModel:
        """获取ACL列表"""
        query = select(NetAcl)
        if device_id:
            query = query.where(NetAcl.device_id == device_id)
        if acl_type:
            query = query.where(NetAcl.acl_type == acl_type)
        query = query.order_by(desc(NetAcl.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_acl_by_id(self, acl_id: int) -> Optional[Dict]:
        """获取ACL详情"""
        result = await self.db.execute(select(NetAcl).where(NetAcl.id == acl_id))
        acl = result.scalars().first()
        if not acl:
            return None
        acl_dict = self._acl_to_dict(acl)
        acl_dict['rules'] = await self.get_acl_rules(acl_id)
        return acl_dict

    async def add_acl(self, acl_data: dict) -> Dict:
        """添加ACL"""
        acl = NetAcl(**acl_data)
        self.db.add(acl)
        await self.db.flush()
        await self.db.commit()
        return self._acl_to_dict(acl)

    async def update_acl(self, acl_id: int, acl_data: dict) -> Optional[Dict]:
        """更新ACL"""
        result = await self.db.execute(select(NetAcl).where(NetAcl.id == acl_id))
        acl = result.scalars().first()
        if not acl:
            return None
        for key, value in acl_data.items():
            if hasattr(acl, key):
                setattr(acl, key, value)
        await self.db.flush()
        await self.db.commit()
        return self._acl_to_dict(acl)

    async def delete_acl(self, acl_id: int) -> bool:
        """删除ACL"""
        await self.db.execute(delete(NetAclRule).where(NetAclRule.acl_id == acl_id))
        await self.db.execute(delete(NetAcl).where(NetAcl.id == acl_id))
        await self.db.commit()
        return True

    async def add_acl_rule(self, rule_data: dict) -> Dict:
        """添加ACL规则"""
        rule = NetAclRule(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def get_acl_rules(self, acl_id: int) -> List[Dict]:
        """获取ACL规则"""
        result = await self.db.execute(
            select(NetAclRule).where(NetAclRule.acl_id == acl_id).order_by(NetAclRule.rule_id)
        )
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def delete_acl_rule(self, rule_id: int) -> bool:
        """删除ACL规则"""
        await self.db.execute(delete(NetAclRule).where(NetAclRule.id == rule_id))
        await self.db.commit()
        return True

    def _acl_to_dict(self, acl: NetAcl) -> Dict:
        return {
            'id': acl.id, 'name': acl.name, 'acl_number': acl.acl_number,
            'acl_type': acl.acl_type, 'description': acl.description,
            'device_id': acl.device_id, 'status': acl.status,
            'rule_count': acl.rule_count,
            'create_time': acl.create_time.strftime('%Y-%m-%d %H:%M:%S') if acl.create_time else None,
        }

    def _rule_to_dict(self, rule: NetAclRule) -> Dict:
        return {
            'id': rule.id, 'acl_id': rule.acl_id, 'rule_id': rule.rule_id,
            'action': rule.action, 'protocol': rule.protocol,
            'source_ip': rule.source_ip, 'source_wildcard': rule.source_wildcard,
            'dest_ip': rule.dest_ip, 'dest_wildcard': rule.dest_wildcard,
            'port_operator': rule.port_operator, 'port_value': rule.port_value,
            'description': rule.description, 'hit_count': rule.hit_count,
        }


class FirmwareService:
    """固件服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_firmware_list(self, page: int = 1, page_size: int = 10,
                                vendor: str = None, model: str = None) -> PageResponseModel:
        """获取固件列表"""
        query = select(NetFirmware)
        if vendor:
            query = query.where(NetFirmware.vendor == vendor)
        if model:
            query = query.where(NetFirmware.model == model)
        query = query.order_by(desc(NetFirmware.is_latest), desc(NetFirmware.release_date))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_firmware(self, vendor: str = None) -> List[Dict]:
        """获取所有固件"""
        query = select(NetFirmware)
        if vendor:
            query = query.where(NetFirmware.vendor == vendor)
        result = await self.db.execute(query)
        firmware = result.scalars().all()
        return [self._firmware_to_dict(f) for f in firmware]

    async def add_firmware(self, firmware_data: dict) -> Dict:
        """添加固件"""
        firmware = NetFirmware(**firmware_data)
        self.db.add(firmware)
        await self.db.flush()
        await self.db.commit()
        return self._firmware_to_dict(firmware)

    async def delete_firmware(self, firmware_id: int) -> bool:
        """删除固件"""
        await self.db.execute(delete(NetFirmware).where(NetFirmware.id == firmware_id))
        await self.db.commit()
        return True

    async def create_upgrade(self, upgrade_data: dict) -> Dict:
        """创建升级任务"""
        upgrade = NetFirmwareUpgrade(**upgrade_data)
        self.db.add(upgrade)
        await self.db.flush()
        await self.db.commit()
        return self._upgrade_to_dict(upgrade)

    async def get_upgrade_list(self, page: int = 1, page_size: int = 10,
                               device_id: int = None, status: str = None) -> PageResponseModel:
        """获取升级记录"""
        query = select(NetFirmwareUpgrade)
        if device_id:
            query = query.where(NetFirmwareUpgrade.device_id == device_id)
        if status:
            query = query.where(NetFirmwareUpgrade.status == status)
        query = query.order_by(desc(NetFirmwareUpgrade.create_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def update_upgrade_status(self, upgrade_id: int, status: str, progress: int = None, error_msg: str = None):
        """更新升级状态"""
        values = {'status': status}
        if progress is not None:
            values['progress'] = progress
        if error_msg:
            values['error_msg'] = error_msg
        if status in ('success', 'failed', 'rollback'):
            values['end_time'] = datetime.utcnow()
        await self.db.execute(
            update(NetFirmwareUpgrade).where(NetFirmwareUpgrade.id == upgrade_id).values(**values)
        )
        await self.db.commit()

    def _firmware_to_dict(self, firmware: NetFirmware) -> Dict:
        return {
            'id': firmware.id, 'name': firmware.name, 'version': firmware.version,
            'vendor': firmware.vendor, 'device_type': firmware.device_type,
            'model': firmware.model, 'file_size': firmware.file_size,
            'release_date': firmware.release_date.strftime('%Y-%m-%d') if firmware.release_date else None,
            'release_notes': firmware.release_notes, 'download_count': firmware.download_count,
            'is_latest': firmware.is_latest,
        }

    def _upgrade_to_dict(self, upgrade: NetFirmwareUpgrade) -> Dict:
        return {
            'id': upgrade.id, 'device_id': upgrade.device_id,
            'device_name': upgrade.device_name, 'firmware_id': upgrade.firmware_id,
            'old_version': upgrade.old_version, 'new_version': upgrade.new_version,
            'status': upgrade.status, 'progress': upgrade.progress,
            'start_time': upgrade.start_time.strftime('%Y-%m-%d %H:%M:%S') if upgrade.start_time else None,
            'end_time': upgrade.end_time.strftime('%Y-%m-%d %H:%M:%S') if upgrade.end_time else None,
            'error_msg': upgrade.error_msg,
        }


class ComplianceService:
    """合规检查服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_rule_list(self, page: int = 1, page_size: int = 10,
                            category: str = None, is_active: bool = None) -> PageResponseModel:
        """获取规则列表"""
        query = select(NetComplianceRule)
        if category:
            query = query.where(NetComplianceRule.category == category)
        if is_active is not None:
            query = query.where(NetComplianceRule.is_active == is_active)
        query = query.order_by(NetComplianceRule.category, NetComplianceRule.id)
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_all_rules(self, category: str = None) -> List[Dict]:
        """获取所有规则"""
        query = select(NetComplianceRule).where(NetComplianceRule.is_active == True)
        if category:
            query = query.where(NetComplianceRule.category == category)
        result = await self.db.execute(query)
        rules = result.scalars().all()
        return [self._rule_to_dict(r) for r in rules]

    async def add_rule(self, rule_data: dict) -> Dict:
        """添加规则"""
        rule = NetComplianceRule(**rule_data)
        self.db.add(rule)
        await self.db.flush()
        await self.db.commit()
        return self._rule_to_dict(rule)

    async def delete_rule(self, rule_id: int) -> bool:
        """删除规则"""
        await self.db.execute(delete(NetComplianceRule).where(NetComplianceRule.id == rule_id))
        await self.db.commit()
        return True

    async def add_check_result(self, check_data: dict) -> Dict:
        """添加检查结果"""
        check = NetComplianceCheck(**check_data)
        self.db.add(check)
        await self.db.flush()
        await self.db.commit()
        return self._check_to_dict(check)

    async def get_check_list(self, page: int = 1, page_size: int = 10,
                             device_id: int = None, result: str = None) -> PageResponseModel:
        """获取检查记录"""
        query = select(NetComplianceCheck)
        if device_id:
            query = query.where(NetComplianceCheck.device_id == device_id)
        if result:
            query = query.where(NetComplianceCheck.result == result)
        query = query.order_by(desc(NetComplianceCheck.check_time))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def get_compliance_stats(self, device_id: int = None) -> Dict:
        """获取合规统计"""
        query = select(NetComplianceCheck)
        if device_id:
            query = query.where(NetComplianceCheck.device_id == device_id)

        result = await self.db.execute(select(func.count(NetComplianceCheck.id)))
        total = result.scalar()

        result = await self.db.execute(
            select(NetComplianceCheck.result, func.count(NetComplianceCheck.id)).group_by(NetComplianceCheck.result)
        )
        result_stats = {r: c for r, c in result.all()}

        return {'total': total, 'result_stats': result_stats}

    def _rule_to_dict(self, rule: NetComplianceRule) -> Dict:
        return {
            'id': rule.id, 'name': rule.name, 'category': rule.category,
            'severity': rule.severity, 'check_command': rule.check_command,
            'expected_pattern': rule.expected_pattern, 'description': rule.description,
            'remediation': rule.remediation, 'is_active': rule.is_active,
        }

    def _check_to_dict(self, check: NetComplianceCheck) -> Dict:
        return {
            'id': check.id, 'check_name': check.check_name,
            'device_id': check.device_id, 'device_name': check.device_name,
            'rule_id': check.rule_id, 'rule_name': check.rule_name,
            'result': check.result, 'actual_value': check.actual_value,
            'check_time': check.check_time.strftime('%Y-%m-%d %H:%M:%S') if check.check_time else None,
        }


class BandwidthReportService:
    """带宽报表服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_report_list(self, page: int = 1, page_size: int = 10,
                              report_type: str = None, device_id: int = None) -> PageResponseModel:
        """获取报表列表"""
        query = select(NetBandwidthReport)
        if report_type:
            query = query.where(NetBandwidthReport.report_type == report_type)
        if device_id:
            query = query.where(NetBandwidthReport.device_id == device_id)
        query = query.order_by(desc(NetBandwidthReport.report_date))
        return await PageUtil.paginate(self.db, query, page, page_size, True)

    async def add_report(self, report_data: dict) -> Dict:
        """添加报表"""
        report = NetBandwidthReport(**report_data)
        self.db.add(report)
        await self.db.flush()
        await self.db.commit()
        return self._report_to_dict(report)

    async def generate_daily_report(self, device_id: int, report_date: date = None) -> Dict:
        """生成日报表"""
        if not report_date:
            report_date = date.today()

        # TODO: 从流量数据聚合生成报表
        report_data = {
            'report_name': f'带宽日报 {report_date}',
            'report_type': 'daily',
            'device_id': device_id,
            'report_date': report_date,
        }
        return await self.add_report(report_data)

    def _report_to_dict(self, report: NetBandwidthReport) -> Dict:
        return {
            'id': report.id, 'report_name': report.report_name,
            'report_type': report.report_type, 'device_id': report.device_id,
            'interface_name': report.interface_name,
            'avg_in_speed': float(report.avg_in_speed) if report.avg_in_speed else None,
            'avg_out_speed': float(report.avg_out_speed) if report.avg_out_speed else None,
            'max_in_speed': float(report.max_in_speed) if report.max_in_speed else None,
            'max_out_speed': float(report.max_out_speed) if report.max_out_speed else None,
            'avg_bandwidth_usage': float(report.avg_bandwidth_usage) if report.avg_bandwidth_usage else None,
            'max_bandwidth_usage': float(report.max_bandwidth_usage) if report.max_bandwidth_usage else None,
            'total_in_bytes': report.total_in_bytes,
            'total_out_bytes': report.total_out_bytes,
            'report_date': report.report_date.strftime('%Y-%m-%d') if report.report_date else None,
        }
