from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from pydantic import BaseModel

from config.get_db import get_db
from module_network.service.ssh_service import web_ssh_service
from module_network.dao.network_dao import NetworkDeviceDao
from module_admin.annotation.log_annotation import Log
from config.enums import BusinessType
from utils.response_util import ResponseUtil

# ==================== Pydantic 模型 ====================

class SSHConnectRequest(BaseModel):
    device_id: int

# ==================== 控制器 ====================

webSshController = APIRouter(prefix="/network/web-ssh", tags=["网络管理-WebSSH"])

@webSshController.post("/connect")
async def create_ssh_session(
    request: SSHConnectRequest,
    db: AsyncSession = Depends(get_db)
):
    """创建SSH会话"""
    try:
        # 获取设备信息
        device = await NetworkDeviceDao.get_device_by_id(db, request.device_id)
        if not device:
            return ResponseUtil.error(msg="设备不存在")

        # 创建会话
        device_info = {
            'ip_address': device.ip_address,
            'name': device.name,
            'username': device.username,
            'password': device.password,
        }

        session = await web_ssh_service.create_session(
            device_id=request.device_id,
            device_info=device_info,
            user_id=1,  # TODO: 从token获取
            user_name='管理员'
        )

        return ResponseUtil.success(data=session)
    except Exception as e:
        return ResponseUtil.error(msg=f"连接失败: {str(e)}")

@webSshController.get("/sessions")
async def get_active_sessions():
    """获取活跃会话列表"""
    try:
        sessions = web_ssh_service.get_active_sessions()
        return ResponseUtil.success(data=sessions)
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@webSshController.delete("/sessions/{session_id}")
async def close_ssh_session(session_id: str):
    """关闭SSH会话"""
    try:
        await web_ssh_service.close_session(session_id)
        return ResponseUtil.success(msg="会话已关闭")
    except Exception as e:
        return ResponseUtil.error(msg=str(e))

@webSshController.websocket("/ws/{session_id}")
async def websocket_ssh(websocket: WebSocket, session_id: str):
    """WebSocket SSH连接"""
    from config.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        await web_ssh_service.handle_websocket(websocket, session_id, db)
