# -*- coding:utf-8 -*-

from sqlalchemy import Column, String
from config.database import BaseMixin, Base

class Switch(Base, BaseMixin):
    __tablename__ = "switch"

    name = Column(String(255), nullable=False, comment='交换机名称')
    ip = Column(String(64), nullable=False, comment='交换机IP')
    username = Column(String(64), nullable=False, comment='登录用户名')
    password = Column(String(128), nullable=False, comment='登录密码')
    protocol = Column(String(16), nullable=False, comment='连接协议（SSH/Telnet）')
    type = Column(String(64), nullable=False, comment='交换机类型（如华为S5700）')
    description = Column(String(255), comment='备注')
    location = Column(String(128), nullable=True, comment='位置信息') 