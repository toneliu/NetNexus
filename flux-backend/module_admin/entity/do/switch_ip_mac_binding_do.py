# -*- coding:utf-8 -*-

from sqlalchemy import Column, Integer, String, ForeignKey
from config.database import BaseMixin, Base

class SwitchIpMacBinding(Base, BaseMixin):
    __tablename__ = "switch_ip_mac_binding"

    ip = Column(String(64), nullable=False, comment='绑定IP')
    mac = Column(String(64), nullable=False, comment='绑定MAC')
    user = Column(String(64), comment='使用人')
    dept_name = Column(String(64), comment='部门名称')
    description = Column(String(255), comment='备注')
    dept_id = Column(Integer, nullable=True, comment='部门ID') 