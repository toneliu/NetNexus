import asyncio
import paramiko
import uuid
from typing import Dict, Optional
from datetime import datetime
from fastapi import WebSocket
from sqlalchemy.ext.asyncio import AsyncSession

from module_network.entity.plugin_entities import SshSession, SshAudit
from module_network.entity.network_entities import NetworkDevice


class SSHConnection:
    """SSH连接管理"""

    def __init__(self):
        self.client: Optional[paramiko.SSHClient] = None
        self.channel: Optional[paramiko.Channel] = None
        self.shell = None

    async def connect(self, host: str, port: int, username: str, password: str,
                      timeout: int = 30) -> bool:
        """建立SSH连接"""
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            self.client.connect(
                hostname=host,
                port=port,
                username=username,
                password=password,
                timeout=timeout,
                allow_agent=False,
                look_for_keys=False
            )
            self.channel = self.client.invoke_shell(term='xterm', width=200, height=50)
            self.channel.settimeout(0.0)
            return True
        except Exception as e:
            print(f"SSH连接失败: {str(e)}")
            return False

    async def send_command(self, command: str) -> str:
        """发送命令"""
        if not self.channel:
            return "SSH未连接"

        try:
            self.channel.send(command + '\n')
            await asyncio.sleep(0.5)
            return await self._read_output()
        except Exception as e:
            return f"发送命令失败: {str(e)}"

    async def _read_output(self) -> str:
        """读取输出"""
        output = ""
        try:
            while self.channel.recv_ready():
                chunk = self.channel.recv(4096).decode('utf-8', errors='ignore')
                output += chunk
                await asyncio.sleep(0.1)
        except Exception:
            pass
        return output

    async def read_output(self) -> str:
        """读取当前输出"""
        return await self._read_output()

    def is_connected(self) -> bool:
        """检查连接状态"""
        return self.channel is not None and not self.channel.closed

    async def disconnect(self):
        """断开连接"""
        try:
            if self.channel:
                self.channel.close()
            if self.client:
                self.client.close()
        except Exception:
            pass
        finally:
            self.channel = None
            self.client = None


class WebSSHService:
    """Web SSH服务"""

    def __init__(self):
        # 活跃的SSH连接 {session_id: SSHConnection}
        self.connections: Dict[str, SSHConnection] = {}

    async def create_session(self, device_id: int, device_info: dict,
                             user_id: int = None, user_name: str = None) -> dict:
        """创建SSH会话"""
        session_id = str(uuid.uuid4())

        # 建立SSH连接
        conn = SSHConnection()
        success = await conn.connect(
            host=device_info.get('ip_address'),
            port=22,
            username=device_info.get('username', ''),
            password=device_info.get('password', ''),
            timeout=30
        )

        if not success:
            raise Exception("SSH连接失败，请检查设备配置")

        self.connections[session_id] = conn

        return {
            'session_id': session_id,
            'device_id': device_id,
            'device_name': device_info.get('name'),
            'status': 'connected' if success else 'failed'
        }

    async def execute_command(self, session_id: str, command: str) -> str:
        """执行命令"""
        conn = self.connections.get(session_id)
        if not conn or not conn.is_connected():
            raise Exception("SSH会话已断开")

        output = await conn.send_command(command)
        return output

    async def close_session(self, session_id: str):
        """关闭会话"""
        conn = self.connections.get(session_id)
        if conn:
            await conn.disconnect()
            del self.connections[session_id]

    def get_session(self, session_id: str) -> Optional[SSHConnection]:
        """获取会话"""
        return self.connections.get(session_id)

    async def handle_websocket(self, websocket: WebSocket, session_id: str,
                               db: AsyncSession):
        """处理WebSocket连接"""
        conn = self.connections.get(session_id)
        if not conn:
            await websocket.close(code=4001, reason="会话不存在")
            return

        try:
            await websocket.accept()

            # 发送欢迎信息
            welcome = await conn.read_output()
            if welcome:
                await websocket.send_text(welcome)

            # 持续处理命令
            while True:
                try:
                    data = await websocket.receive_text()

                    if data == '__ping__':
                        await websocket.send_text('__pong__')
                        continue

                    # 发送命令到SSH
                    output = await conn.send_command(data)

                    # 发送输出到前端
                    if output:
                        await websocket.send_text(output)

                    # 记录审计
                    # await self._save_audit(db, session_id, data, output)

                except Exception as e:
                    if "disconnect" in str(e).lower():
                        break
                    await websocket.send_text(f"\r\n错误: {str(e)}\r\n")

        except Exception as e:
            print(f"WebSocket错误: {str(e)}")
        finally:
            await self.close_session(session_id)

    def get_active_sessions(self) -> list:
        """获取活跃会话列表"""
        sessions = []
        for session_id, conn in self.connections.items():
            sessions.append({
                'session_id': session_id,
                'is_connected': conn.is_connected()
            })
        return sessions


# 全局Web SSH服务实例
web_ssh_service = WebSSHService()
