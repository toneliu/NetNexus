<template>
  <div>
    <el-alert title="命令映射说明" type="info" :closable="false" show-icon class="mb8">
      <p>统一命令键映射到不同厂商设备的具体命令，实现一套接口管理多种设备。点击「初始化默认插件」可自动创建华为/H3C/Cisco/锐捷等厂商的命令模板。</p>
    </el-alert>

    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="success" plain @click="loadData" :loading="loading">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <el-table v-loading="loading" :data="mappingList" border>
      <el-table-column label="统一命令键" prop="unified_key" width="150" />
      <el-table-column label="命令名称" prop="unified_name" width="150" />
      <el-table-column label="描述" prop="description" min-width="200" />
      <el-table-column v-for="plugin in plugins" :key="plugin.code" :label="plugin.name" width="200">
        <template #default="{ row }">
          <code>{{ getCommand(row.unified_key, plugin.code) }}</code>
        </template>
      </el-table-column>
      <template #empty>
        <el-empty description="暂无命令映射数据，请先初始化默认插件" />
      </template>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAllPlugins, getPluginCommands } from '@/api/network/plugin'

const mappingList = ref([])
const plugins = ref([])
const pluginCommands = ref({})
const loading = ref(false)

const getCommand = (key, pluginCode) => {
  const commands = pluginCommands.value[pluginCode]
  if (!commands) return '-'
  const cmd = commands.find(c => c.command_key === key)
  return cmd ? cmd.command_text : '-'
}

const loadData = async () => {
  loading.value = true
  try {
    // 加载插件列表
    const pluginRes = await getAllPlugins()
    if (pluginRes.code === 200) {
      plugins.value = pluginRes.data || []

      // 加载每个插件的命令
      for (const plugin of plugins.value) {
        try {
          const cmdRes = await getPluginCommands(plugin.id)
          if (cmdRes.code === 200) {
            pluginCommands.value[plugin.code] = cmdRes.data || []
          }
        } catch (e) {
          console.error(e)
        }
      }

      // 构建映射列表（从所有插件的命令中提取唯一的 command_key）
      const allKeys = new Set()
      Object.values(pluginCommands.value).forEach(cmds => {
        cmds.forEach(c => allKeys.add(c.command_key))
      })

      const keyNameMap = {
        'show_version': ['查看设备版本', '获取设备型号、版本、运行时间等信息'],
        'show_mac': ['查看MAC地址表', '获取设备MAC地址表'],
        'show_arp': ['查看ARP表', '获取设备ARP表'],
        'show_interface': ['查看接口信息', '获取所有接口状态信息'],
        'show_vlan': ['查看VLAN信息', '获取VLAN配置信息'],
        'show_running': ['查看运行配置', '获取设备当前运行配置'],
        'show_cpu': ['查看CPU使用率', '获取设备CPU使用情况'],
        'show_memory': ['查看内存使用率', '获取设备内存使用情况'],
        'backup_config': ['备份配置', '备份设备运行配置'],
        'show_port_traffic': ['查看端口流量', '获取指定端口的流量统计'],
        'show_route': ['查看路由表', '获取IP路由表'],
        'add_arp': ['添加ARP绑定', '添加IP-MAC静态ARP绑定'],
        'save_config': ['保存配置', '保存设备当前配置'],
      }

      mappingList.value = Array.from(allKeys).map(key => ({
        unified_key: key,
        unified_name: keyNameMap[key]?.[0] || key,
        description: keyNameMap[key]?.[1] || ''
      }))
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
code {
  background-color: #f5f7fa;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 12px;
  word-break: break-all;
}
</style>
