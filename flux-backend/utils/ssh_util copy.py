import socket
from typing import List, Dict, Any, Optional
from netmiko import ConnectHandler
from netmiko.ssh_exception import NetMikoTimeoutException, AuthenticationException
import telnetlib
import time

class SSHUtil:
    @staticmethod
    def check_ssh_available(host: str, port: int = 22, timeout: int = 5) -> bool:
        """
        检查SSH端口是否可用
        
        Args:
            host: 主机地址
            port: SSH端口号
            timeout: 超时时间（秒）
            
        Returns:
            bool: SSH端口是否可用
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False

    @staticmethod
    def check_telnet_available(host: str, port: int = 23, timeout: int = 5) -> bool:
        """
        检查Telnet端口是否可用
        
        Args:
            host: 主机地址
            port: Telnet端口号
            timeout: 超时时间（秒）
            
        Returns:
            bool: Telnet端口是否可用
        """
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return result == 0
        except:
            return False

    @staticmethod
    def send_commands_sync(host: str, username: str, password: str, commands: List[str]) -> Dict[str, Any]:
        """
        发送配置命令到交换机（自动判断使用SSH还是Telnet）
        
        Args:
            host: 主机地址
            username: 用户名
            password: 密码
            commands: 命令列表
            
        Returns:
            执行结果字典
        """
        # 检查连接方式
        use_ssh = SSHUtil.check_ssh_available(host)
        use_telnet = SSHUtil.check_telnet_available(host) if not use_ssh else False
        
        if not use_ssh and not use_telnet:
            return {
                "success": False,
                "msg": f"无法连接到设备 {host}：SSH和Telnet端口都不可用",
                "results": []
            }

        try:
            # 准备设备连接参数
            device_params = {
                'device_type': 'huawei' if use_ssh else 'huawei_telnet',
                'host': host,
                'username': username,
                'password': password,
                'secret': password,  # enable密码
                'port': 22 if use_ssh else 23,
                'timeout': 20,
                'session_log': None
            }

            # 连接设备
            with ConnectHandler(**device_params) as conn:
                # 进入配置模式
                conn.config_mode()
                
                results = []
                # 发送配置命令
                for cmd in commands:
                    try:
                        output = conn.send_config_set([cmd], exit_config_mode=False)
                        results.append({
                            "command": cmd,
                            "status": "success",
                            "output": output
                        })
                    except Exception as cmd_err:
                        results.append({
                            "command": cmd,
                            "status": "failed",
                            "error": str(cmd_err)
                        })

                # 退出配置模式
                conn.exit_config_mode()
                
                return {
                    "success": True,
                    "msg": "配置下发成功",
                    "connection_type": "ssh" if use_ssh else "telnet",
                    "results": results
                }

        except NetMikoTimeoutException:
            return {
                "success": False,
                "msg": f"连接超时：{host}",
                "results": []
            }
        except AuthenticationException:
            return {
                "success": False,
                "msg": f"认证失败：{host}",
                "results": []
            }
        except Exception as e:
            return {
                "success": False,
                "msg": f"配置下发失败: {str(e)}",
                "results": []
            }

    @staticmethod
    def format_mac_address(mac: str) -> str:
        """
        格式化MAC地址为4位一组用-分隔的格式
        
        Args:
            mac: 原始MAC地址
            
        Returns:
            格式化后的MAC地址
        """
        mac_clean = mac.replace(':', '').replace('-', '').replace(' ', '').upper()
        return '-'.join([mac_clean[i:i+4] for i in range(0, len(mac_clean), 4)])
        
    @staticmethod
    def prepare_arp_commands(bindings: List[Dict[str, Any]]) -> List[str]:
        """
        准备ARP静态绑定命令
        
        Args:
            bindings: 绑定配置列表
            
        Returns:
            命令列表
        """
        commands = []
        for binding in bindings:
            mac_fmt = SSHUtil.format_mac_address(binding['mac'])
            cmd = f"arp static {binding['ip']} {mac_fmt} interface Vlanif1"
            commands.append(cmd)
        return commands 