import paramiko
from typing import List, Dict, Any, Optional
from netmiko import ConnectHandler

class SSHUtil:
    @staticmethod
    def send_commands_sync(host: str, username: str, password: str, commands: List[str], device_type: str = "huawei") -> Dict[str, Any]:
        """
        使用netmiko同步方式发送SSH命令
        
        Args:
            host: 主机地址
            username: 用户名
            password: 密码
            commands: 命令列表
            device_type: 设备类型，默认"huawei"
        
        Returns:
            执行结果字典
        """
        print("send_commands_sync")
        try:
            device = {
                "device_type": device_type,
                "host": host,
                "username": username,
                "password": password,
                'timeout': 30

            }
            net_connect = ConnectHandler(**device)
            # 进入system-view
            # net_connect.send_command("system-view")
            net_connect.enable()

            results = []
            for cmd in commands:
                output = net_connect.send_config_set(cmd)
                # print(output)
                results.append({"command": cmd, "output": output, "status": "success"})
            # 保存配置
            net_connect.save_config()
                
            # 断开连接
            net_connect.disconnect()

            return {
                "success": True,
                "msg": "配置下发成功",
                "results": results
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
            cmd = f"arp static {binding['ip']} {mac_fmt}"
            commands.append(cmd)
        return commands 