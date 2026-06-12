<template>
  <div>
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleBatchBind">
          <el-icon><Connection /></el-icon>批量绑定
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getDevices">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <el-table v-loading="loading" :data="deviceList" border>
      <el-table-column label="设备名称" prop="name" min-width="120" />
      <el-table-column label="IP地址" prop="ip_address" width="140" />
      <el-table-column label="设备类型" width="100">
        <template #default="{ row }">
          <el-tag>{{ row.device_type }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="绑定插件" width="150">
        <template #default="{ row }">
          <span v-if="row.plugin_name" class="text-success">
            <el-icon><Connection /></el-icon> {{ row.plugin_name }}
          </span>
          <el-tag v-else type="warning">未绑定</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
            {{ row.is_active ? '在线' : '离线' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleBind(row)">
            <el-icon><Connection /></el-icon>{{ row.plugin_name ? '更换' : '绑定' }}
          </el-button>
          <el-button type="success" link @click="handleTest(row)">
            <el-icon><Monitor /></el-icon>测试
          </el-button>
          <el-button v-if="row.plugin_name" type="danger" link @click="handleUnbind(row)">
            <el-icon><Close /></el-icon>解绑
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 绑定对话框 -->
    <el-dialog v-model="bindDialogVisible" title="绑定设备插件" width="500px">
      <el-form label-width="100px">
        <el-form-item label="设备">
          <el-input :value="currentDevice?.name" disabled />
        </el-form-item>
        <el-form-item label="选择插件">
          <el-select v-model="bindForm.plugin_id" placeholder="请选择插件" style="width: 100%">
            <el-option v-for="p in plugins" :key="p.id" :label="`${p.name} (${p.vendor})`" :value="p.id">
              <span>{{ p.name }}</span>
              <span style="float: right; color: #8492a6; font-size: 12px">{{ p.vendor }}</span>
            </el-option>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bindDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBind" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- 测试结果对话框 -->
    <el-dialog v-model="testDialogVisible" title="连接测试" width="500px">
      <el-result
        :icon="testResult.success ? 'success' : 'error'"
        :title="testResult.success ? '连接成功' : '连接失败'"
        :sub-title="testResult.message"
      />
      <div v-if="testResult.details" class="test-details">
        <el-descriptions :column="1" border size="small">
          <el-descriptions-item label="设备IP">{{ testResult.details.ip }}</el-descriptions-item>
          <el-descriptions-item label="响应时间">{{ testResult.details.time }}ms</el-descriptions-item>
          <el-descriptions-item label="插件">{{ testResult.details.plugin || '未绑定' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import { getAllPlugins, bindDevicePlugin, getDevicePlugin } from '@/api/network/plugin'

const deviceList = ref([])
const plugins = ref([])
const loading = ref(false)
const submitting = ref(false)
const bindDialogVisible = ref(false)
const currentDevice = ref(null)
const bindForm = reactive({ plugin_id: null })

const testDialogVisible = ref(false)
const testResult = reactive({ success: false, message: '', details: null })

const getDevices = async () => {
  loading.value = true
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      deviceList.value = res.data.rows || []
      // 获取每个设备的插件绑定
      for (const device of deviceList.value) {
        try {
          const pluginRes = await getDevicePlugin(device.id)
          if (pluginRes.code === 200 && pluginRes.data) {
            device.plugin_name = pluginRes.data.plugin?.name
            device.plugin_id = pluginRes.data.plugin?.id
          }
        } catch (e) {
          // ignore
        }
      }
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const getPlugins = async () => {
  try {
    const res = await getAllPlugins()
    if (res.code === 200) {
      plugins.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
}

const handleBind = (row) => {
  currentDevice.value = row
  bindForm.plugin_id = row.plugin_id || null
  bindDialogVisible.value = true
}

const handleBatchBind = () => {
  ElMessage.info('请选择单个设备进行绑定')
}

const submitBind = async () => {
  if (!bindForm.plugin_id) {
    ElMessage.warning('请选择插件')
    return
  }
  submitting.value = true
  try {
    await bindDevicePlugin({ device_id: currentDevice.value.id, plugin_id: bindForm.plugin_id })
    ElMessage.success('绑定成功')
    bindDialogVisible.value = false
    getDevices()
  } catch (e) {
    console.error(e)
  } finally {
    submitting.value = false
  }
}

const handleUnbind = async (row) => {
  try {
    await ElMessageBox.confirm(`确认解绑设备「${row.name}」的插件？`, '警告', { type: 'warning' })
    await bindDevicePlugin({ device_id: row.id, plugin_id: 0 })
    ElMessage.success('解绑成功')
    getDevices()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const handleTest = async (row) => {
  // 测试设备连接
  testResult.success = false
  testResult.message = '正在测试连接...'
  testResult.details = null
  testDialogVisible.value = true

  try {
    // 模拟测试（实际应该调用后端测试接口）
    const startTime = Date.now()
    const res = await fetch('/api/network/web-ssh/connect', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ device_id: row.id })
    })
    const data = await res.json()
    const elapsed = Date.now() - startTime

    if (data.code === 200) {
      testResult.success = true
      testResult.message = `设备 ${row.name} (${row.ip_address}) 连接正常`
      testResult.details = {
        ip: row.ip_address,
        time: elapsed,
        plugin: row.plugin_name || '未绑定'
      }
      // 关闭测试会话
      if (data.data?.session_id) {
        await fetch(`/api/network/web-ssh/sessions/${data.data.session_id}`, { method: 'DELETE' })
      }
    } else {
      testResult.success = false
      testResult.message = data.msg || '连接失败'
      testResult.details = { ip: row.ip_address, time: elapsed, plugin: row.plugin_name || '未绑定' }
    }
  } catch (e) {
    testResult.success = false
    testResult.message = '连接失败: ' + e.message
  }
}

onMounted(() => {
  getDevices()
  getPlugins()
})
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
.text-success { color: #67c23a; }
.test-details { margin-top: 16px; }
</style>
