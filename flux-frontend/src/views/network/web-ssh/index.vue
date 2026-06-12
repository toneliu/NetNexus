<template>
  <div class="app-container">
    <!-- 设备选择 -->
    <el-card class="mb8">
      <el-form :inline="true">
        <el-form-item label="选择设备">
          <el-select v-model="selectedDevice" placeholder="请选择交换机" style="width: 300px" filterable>
            <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id">
              <span>{{ d.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 12px">{{ d.ip_address }}</span>
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="connectSSH" :loading="connecting" :disabled="!selectedDevice">
            <el-icon><Connection /></el-icon>连接
          </el-button>
          <el-button type="danger" @click="disconnectSSH" :disabled="!connected">
            <el-icon><Close /></el-icon>断开
          </el-button>
        </el-form-item>
        <el-form-item>
          <el-tag :type="connected ? 'success' : 'info'" size="large">
            {{ connected ? '已连接' : '未连接' }}
          </el-tag>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 快捷命令 -->
    <el-card v-if="connected" class="mb8">
      <template #header>
        <div class="terminal-header">
          <span>快捷命令</span>
          <el-tag v-if="currentPluginName" type="success" size="small">{{ currentPluginName }}</el-tag>
        </div>
      </template>
      <div class="quick-commands">
        <el-button v-for="cmd in quickCommands" :key="cmd.command_key" size="small" @click="sendQuickCommand(cmd)" :type="cmd.command_type === 'config' ? 'warning' : ''">
          {{ cmd.command_name }}
        </el-button>
      </div>
    </el-card>

    <!-- 终端区域 -->
    <el-card>
      <template #header>
        <div class="terminal-header">
          <span>SSH终端</span>
          <div>
            <el-button size="small" @click="clearTerminal">清屏</el-button>
            <el-button size="small" @click="copyOutput">复制</el-button>
          </div>
        </div>
      </template>
      <div class="terminal-container" ref="terminalRef">
        <div class="terminal-output" ref="outputRef">
          <pre v-html="outputHtml"></pre>
        </div>
        <div v-if="connected" class="terminal-input">
          <span class="prompt">$ </span>
          <input
            ref="inputRef"
            v-model="commandInput"
            @keyup.enter="sendCommand"
            @keyup.up="historyUp"
            @keyup.down="historyDown"
            placeholder="输入命令..."
            autofocus
          />
        </div>
      </div>
    </el-card>

    <!-- 会话信息 -->
    <el-card v-if="connected" class="mt8">
      <template #header>
        <span>会话信息</span>
      </template>
      <el-descriptions :column="3" border>
        <el-descriptions-item label="设备名称">{{ currentDevice?.name }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ currentDevice?.ip_address }}</el-descriptions-item>
        <el-descriptions-item label="会话ID">{{ sessionId?.substring(0, 8) }}...</el-descriptions-item>
        <el-descriptions-item label="连接时间">{{ connectTime }}</el-descriptions-item>
        <el-descriptions-item label="执行命令数">{{ commandCount }}</el-descriptions-item>
        <el-descriptions-item label="状态">
          <el-tag type="success">活跃</el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import { getDevicePlugin, getPluginCommands } from '@/api/network/plugin'

const devices = ref([])
const selectedDevice = ref(null)
const connecting = ref(false)
const connected = ref(false)
const sessionId = ref(null)
const ws = ref(null)
const commandInput = ref('')
const output = ref('')
const outputRef = ref(null)
const inputRef = ref(null)
const terminalRef = ref(null)
const connectTime = ref('')
const commandCount = ref(0)
const commandHistory = ref([])
const historyIndex = ref(-1)
const currentPluginName = ref('')

const currentDevice = computed(() => {
  return devices.value.find(d => d.id === selectedDevice.value)
})

const outputHtml = computed(() => {
  return output.value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br>')
    .replace(/\r/g, '')
})

const quickCommands = ref([
  { command_key: 'show_version', command_name: '查看版本', command_text: 'display version' },
  { command_key: 'show_interface', command_name: '接口状态', command_text: 'display interface brief' },
  { command_key: 'show_mac', command_name: 'MAC表', command_text: 'display mac-address' },
  { command_key: 'show_arp', command_name: 'ARP表', command_text: 'display arp' },
  { command_key: 'show_vlan', command_name: 'VLAN', command_text: 'display vlan' },
  { command_key: 'show_running', command_name: '运行配置', command_text: 'display current-configuration' },
  { command_key: 'show_cpu', command_name: 'CPU', command_text: 'display cpu-usage' },
  { command_key: 'show_memory', command_name: '内存', command_text: 'display memory' },
  { command_key: 'show_route', command_name: '路由表', command_text: 'display ip routing-table' },
])

const loadPluginCommands = async (deviceId) => {
  try {
    const pluginRes = await getDevicePlugin(deviceId)
    if (pluginRes.code === 200 && pluginRes.data?.plugin) {
      currentPluginName.value = pluginRes.data.plugin.name
      const cmdRes = await getPluginCommands(pluginRes.data.plugin.id)
      if (cmdRes.code === 200 && cmdRes.data?.length > 0) {
        quickCommands.value = cmdRes.data.filter(c => c.command_type === 'query')
      }
    } else {
      currentPluginName.value = ''
    }
  } catch (e) {
    // 使用默认命令
    currentPluginName.value = ''
  }
}

const getDevices = async () => {
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      devices.value = res.data.rows || []
    }
  } catch (e) {
    console.error(e)
  }
}

const connectSSH = async () => {
  if (!selectedDevice.value) return

  connecting.value = true
  try {
    // 加载插件命令
    await loadPluginCommands(selectedDevice.value)

    // 创建SSH会话
    const res = await fetch('/api/network/web-ssh/connect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ device_id: selectedDevice.value })
    })
    const data = await res.json()

    if (data.code === 200) {
      sessionId.value = data.data.session_id
      connectTime.value = new Date().toLocaleString()
      commandCount.value = 0

      // 建立WebSocket连接
      connectWebSocket()

      connected.value = true
      appendOutput(`已连接到 ${currentDevice.value.name} (${currentDevice.value.ip_address})\n`)
      if (currentPluginName.value) {
        appendOutput(`插件: ${currentPluginName.value}\n`)
      }
      appendOutput('='.repeat(50) + '\n')
    } else {
      ElMessage.error(data.msg || '连接失败')
    }
  } catch (e) {
    ElMessage.error('连接失败: ' + e.message)
  } finally {
    connecting.value = false
  }
}

const connectWebSocket = () => {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const host = window.location.host
  const wsUrl = `${protocol}//${host}/api/network/web-ssh/ws/${sessionId.value}`

  ws.value = new WebSocket(wsUrl)

  ws.value.onopen = () => {
    console.log('WebSocket连接已建立')
  }

  ws.value.onmessage = (event) => {
    const data = event.data
    if (data === '__pong__') return
    appendOutput(data)
    commandCount.value++
  }

  ws.value.onclose = () => {
    connected.value = false
    appendOutput('\n[连接已断开]\n')
  }

  ws.value.onerror = (error) => {
    console.error('WebSocket错误:', error)
    ElMessage.error('WebSocket连接错误')
  }
}

const sendCommand = () => {
  if (!commandInput.value.trim()) return

  const cmd = commandInput.value.trim()
  commandHistory.value.push(cmd)
  historyIndex.value = commandHistory.value.length

  if (ws.value && ws.value.readyState === WebSocket.OPEN) {
    ws.value.send(cmd)
    commandInput.value = ''
  } else {
    appendOutput('[未连接]\n')
  }
}

const sendQuickCommand = (cmd) => {
  commandInput.value = cmd.command_text
  sendCommand()
}

const disconnectSSH = async () => {
  if (ws.value) {
    ws.value.close()
  }

  if (sessionId.value) {
    try {
      await fetch(`/api/network/web-ssh/sessions/${sessionId.value}`, {
        method: 'DELETE'
      })
    } catch (e) {
      console.error(e)
    }
  }

  connected.value = false
  sessionId.value = null
  appendOutput('\n[已手动断开连接]\n')
}

const appendOutput = (text) => {
  output.value += text
  nextTick(() => {
    if (outputRef.value) {
      outputRef.value.scrollTop = outputRef.value.scrollHeight
    }
  })
}

const clearTerminal = () => {
  output.value = ''
}

const copyOutput = () => {
  navigator.clipboard.writeText(output.value.replace(/<[^>]+>/g, ''))
    .then(() => ElMessage.success('已复制'))
    .catch(() => ElMessage.error('复制失败'))
}

const historyUp = () => {
  if (historyIndex.value > 0) {
    historyIndex.value--
    commandInput.value = commandHistory.value[historyIndex.value]
  }
}

const historyDown = () => {
  if (historyIndex.value < commandHistory.value.length - 1) {
    historyIndex.value++
    commandInput.value = commandHistory.value[historyIndex.value]
  } else {
    historyIndex.value = commandHistory.value.length
    commandInput.value = ''
  }
}

// 心跳保活
let heartbeatTimer = null
const startHeartbeat = () => {
  heartbeatTimer = setInterval(() => {
    if (ws.value && ws.value.readyState === WebSocket.OPEN) {
      ws.value.send('__ping__')
    }
  }, 30000)
}

onMounted(() => {
  getDevices()
  startHeartbeat()
})

onBeforeUnmount(() => {
  if (heartbeatTimer) {
    clearInterval(heartbeatTimer)
  }
  disconnectSSH()
})
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.mt8 {
  margin-top: 8px;
}
.terminal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.terminal-container {
  background-color: #1e1e1e;
  border-radius: 4px;
  padding: 16px;
  min-height: 400px;
  max-height: 600px;
  overflow-y: auto;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 14px;
  color: #d4d4d4;
}
.terminal-output pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}
.terminal-input {
  display: flex;
  align-items: center;
  margin-top: 8px;
}
.terminal-input .prompt {
  color: #569cd6;
  margin-right: 8px;
}
.terminal-input input {
  flex: 1;
  background: transparent;
  border: none;
  color: #d4d4d4;
  font-family: inherit;
  font-size: inherit;
  outline: none;
}
.quick-commands {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
</style>
