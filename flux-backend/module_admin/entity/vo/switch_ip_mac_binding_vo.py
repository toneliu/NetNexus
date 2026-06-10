# -*- coding:utf-8 -*-
from pydantic import BaseModel, Field
from typing import Optional
from fastapi import Query

class SwitchIpMacBindingPageModel(BaseModel):
    page_num: int = Field(1, description="页码")
    page_size: int = Field(10, description="每页数量")
    switch_id: Optional[int] = Field(None, description="交换机ID")
    ip: Optional[str] = Field(None, description="绑定IP")
    mac: Optional[str] = Field(None, description="绑定MAC")
    user: Optional[str] = Field(None, description="使用人")
    dept_name: Optional[str] = Field(None, description="部门名称")

    @staticmethod
    def as_query(
        page_num: int = Query(1, description="页码"),
        page_size: int = Query(10, description="每页数量"),
        switch_id: int = Query(None, description="交换机ID"),
        ip: str = Query(None, description="绑定IP"),
        mac: str = Query(None, description="绑定MAC"),
        user: str = Query(None, description="使用人"),
        dept_name: str = Query(None, description="部门名称")
    ):
        return SwitchIpMacBindingPageModel(
            page_num=page_num,
            page_size=page_size,
            switch_id=switch_id,
            ip=ip,
            mac=mac,
            user=user,
            dept_name=dept_name
        )

class SwitchIpMacBindingModel(BaseModel):
    id: Optional[int] = None
    ip: str
    mac: str
    user: str
    dept_name: Optional[str] = Field(None, description="部门名称", alias="deptName")
    description: Optional[str] = None
    create_time: Optional[str] = None
    update_time: Optional[str] = None
    del_flag: Optional[str] = None
    create_by: Optional[int] = None
    dept_id: Optional[int] = None

    class Config:
        # 允许从数据库模型转换时使用别名
        alias_generator = None
        populate_by_name = True
        # 允许额外字段
        extra = "allow"
        # 允许字段别名
        allow_population_by_field_name = True 