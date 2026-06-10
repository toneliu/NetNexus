# -*- coding:utf-8 -*-
from pydantic import BaseModel, Field
from typing import Optional
from fastapi import Query

class SwitchPageModel(BaseModel):
    page_num: int = Field(1, description="页码")
    page_size: int = Field(10, description="每页数量")
    name: Optional[str] = Field(None, description="交换机名称")
    ip: Optional[str] = Field(None, description="交换机IP")
    type: Optional[str] = Field(None, description="交换机类型")
    location: Optional[str] = None

    @staticmethod
    def as_query(
        page_num: int = Query(1, description="页码"),
        page_size: int = Query(10, description="每页数量"),
        name: str = Query(None, description="交换机名称"),
        ip: str = Query(None, description="交换机IP"),
        type: str = Query(None, description="交换机类型")
    ):
        return SwitchPageModel(
            page_num=page_num,
            page_size=page_size,
            name=name,
            ip=ip,
            type=type
        )

class SwitchModel(BaseModel):
    id: Optional[int] = None
    name: str
    ip: str
    username: str
    password: str
    protocol: str
    type: str
    description: Optional[str] = None
    create_time: Optional[str] = None
    update_time: Optional[str] = None
    del_flag: Optional[str] = None
    create_by: Optional[int] = None
    dept_id: Optional[int] = None
    location: Optional[str] = None

    class Config:
        from_attributes = True 