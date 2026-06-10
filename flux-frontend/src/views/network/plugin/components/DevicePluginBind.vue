<template>
  <div>
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleBind">
          <el-icon><Plus /></el-icon>绑定设备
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
          <span v-if="row.plugin_name">{{ row.plugin_name }}</span>
          <el-tag v-else type="warning">未绑定</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleBind(row)">
            <el-icon><Connection /></el-icon>绑定
          </el-button>
          <el-button type="success" link @click="handleTest(row)">
            <el-icon><Monitor /></el-icon>测试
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
            <el-option v-for="p in plugins" :key="p.id" :label="`${p.name} (${p.vendor})`" :value="p.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="bindDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitBind">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import { getAllPlugins, bindDevicePlugin, getDevicePlugin } from '@/api/network/plugin'

const deviceList = ref([])
const plugins = ref([])
const loading = ref(false)
const bindDialogVisible = ref(false)
const currentDevice = ref(null)
const bindForm = reactive({ plugin_id: null })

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
  bindForm.plugin_id = null
  bindDialogVisible.value = true
}

const submitBind = async () => {
  try {
    await bindDevicePlugin({ device_id: currentDevice.value.id, plugin_id: bindForm.plugin_id })
    ElMessage.success('绑定成功')
    bindDialogVisible.value = false
    getDevices()
  } catch (e) {
    console.error(e)
  }
}

const handleTest = async (row) => {
  // TODO: 测试设备连接
  ElMessage.info('测试功能开发中...')
}

onMounted(() => {
  getDevices()
  getPlugins()
})
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
</style>
