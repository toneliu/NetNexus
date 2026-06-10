<template>
  <div>
    <el-alert title="命令映射说明" type="info" :closable="false" show-icon class="mb8">
      <p>统一命令键映射到不同厂商设备的具体命令，实现一套接口管理多种设备。</p>
    </el-alert>

    <el-table :data="mappingList" border>
      <el-table-column label="统一命令键" prop="unified_key" width="150" />
      <el-table-column label="命令名称" prop="unified_name" width="150" />
      <el-table-column label="描述" prop="description" min-width="200" />
      <el-table-column label="华为命令" width="200">
        <template #default="{ row }">
          <code>{{ getCommand(row.unified_key, 'huawei_switch') }}</code>
        </template>
      </el-table-column>
      <el-table-column label="H3C命令" width="200">
        <template #default="{ row }">
          <code>{{ getCommand(row.unified_key, 'h3c_switch') }}</code>
        </template>
      </el-table-column>
      <el-table-column label="Cisco命令" width="200">
        <template #default="{ row }">
          <code>{{ getCommand(row.unified_key, 'cisco_switch') }}</code>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAllPlugins, getPluginCommands } from '@/api/network/plugin'

const mappingList = ref([
  { unified_key: 'show_version', unified_name: '查看设备版本', description: '获取设备型号、版本、运行时间等信息' },
  { unified_key: 'show_mac', unified_name: '查看MAC地址表', description: '获取设备MAC地址表' },
  { unified_key: 'show_arp', unified_name: '查看ARP表', description: '获取设备ARP表' },
  { unified_key: 'show_interface', unified_name: '查看接口信息', description: '获取所有接口状态信息' },
  { unified_key: 'show_vlan', unified_name: '查看VLAN信息', description: '获取VLAN配置信息' },
  { unified_key: 'show_running', unified_name: '查看运行配置', description: '获取设备当前运行配置' },
  { unified_key: 'show_cpu', unified_name: '查看CPU使用率', description: '获取设备CPU使用情况' },
  { unified_key: 'show_memory', unified_name: '查看内存使用率', description: '获取设备内存使用情况' },
  { unified_key: 'backup_config', unified_name: '备份配置', description: '备份设备运行配置' },
  { unified_key: 'show_port_traffic', unified_name: '查看端口流量', description: '获取指定端口的流量统计' },
  { unified_key: 'show_route', unified_name: '查看路由表', description: '获取IP路由表' },
])

const pluginCommands = ref({})

const getCommand = (key, pluginCode) => {
  const commands = pluginCommands.value[pluginCode]
  if (!commands) return '-'
  const cmd = commands.find(c => c.command_key === key)
  return cmd ? cmd.command_text : '-'
}

const loadPluginCommands = async () => {
  try {
    const res = await getAllPlugins()
    if (res.code === 200) {
      for (const plugin of res.data) {
        const cmdRes = await getPluginCommands(plugin.id)
        if (cmdRes.code === 200) {
          pluginCommands.value[plugin.code] = cmdRes.data || []
        }
      }
    }
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => {
  loadPluginCommands()
})
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
code {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
}
</style>
