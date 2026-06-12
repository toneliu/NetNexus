<template>
  <div class="app-container">
    <!-- 扫描配置 -->
    <el-card class="mb8">
      <template #header>
        <span>设备发现</span>
      </template>
      <el-form :inline="true">
        <el-form-item label="IP范围">
          <el-input v-model="scanForm.ip_range" placeholder="如: 192.168.1.1-254 或 192.168.1.0/24" style="width: 300px" />
        </el-form-item>
        <el-form-item label="扫描名称">
          <el-input v-model="scanForm.scan_name" placeholder="可选" style="width: 200px" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="startScan" :loading="scanning">
            <el-icon><Search /></el-icon>开始扫描
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 扫描结果 -->
    <el-card v-if="scanResult" class="mb8">
      <template #header>
        <span>扫描结果</span>
      </template>
      <el-descriptions :column="4" border>
        <el-descriptions-item label="扫描IP数">{{ scanResult.total_ips }}</el-descriptions-item>
        <el-descriptions-item label="发现设备">{{ scanResult.found_count }}</el-descriptions-item>
        <el-descriptions-item label="新增设备">{{ scanResult.new_count }}</el-descriptions-item>
        <el-descriptions-item label="耗时">{{ scanResult.duration }}秒</el-descriptions-item>
      </el-descriptions>

      <div v-if="scanResult.found_devices?.length" class="mt8">
        <h4>发现的设备:</h4>
        <el-table :data="scanResult.found_devices.map(ip => ({ ip }))" border max-height="300">
          <el-table-column label="IP地址" prop="ip" />
          <el-table-column label="操作" width="150">
            <template #default="{ row }">
              <el-button type="primary" size="small" @click="handleAddDevice(row.ip)">
                <el-icon><Plus /></el-icon>添加到设备
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </el-card>

    <!-- 扫描历史 -->
    <el-card>
      <template #header>
        <span>扫描历史</span>
      </template>
      <el-table v-loading="loading" :data="recordList" border>
        <el-table-column label="扫描名称" min-width="150">
          <template #default="{ row }">{{ row.scanName || row.scan_name || '-' }}</template>
        </el-table-column>
        <el-table-column label="IP范围" width="180">
          <template #default="{ row }">{{ row.ipRange || row.ip_range || '-' }}</template>
        </el-table-column>
        <el-table-column label="扫描类型" width="100">
          <template #default="{ row }">
            <el-tag>{{ row.scanType || row.scan_type }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="IP总数" width="100">
          <template #default="{ row }">{{ row.totalIps || row.total_ips || 0 }}</template>
        </el-table-column>
        <el-table-column label="发现数" width="100">
          <template #default="{ row }">{{ row.foundCount || row.found_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="新增数" width="100">
          <template #default="{ row }">{{ row.newCount || row.new_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 'completed' ? 'success' : row.status === 'failed' ? 'danger' : 'warning'">
              {{ row.status === 'completed' ? '完成' : row.status === 'failed' ? '失败' : '运行中' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="耗时" width="100">
          <template #default="{ row }">{{ row.duration || '-' }}秒</template>
        </el-table-column>
        <el-table-column label="扫描时间" width="180">
          <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-show="total > 0"
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.page_size"
        :total="total"
        layout="total, sizes, prev, pager, next"
        @size-change="getRecords"
        @current-change="getRecords"
        class="mt8"
      />
    </el-card>

    <!-- 添加设备对话框 -->
    <el-dialog v-model="addDialogVisible" title="添加设备" width="500px">
      <el-form :model="addForm" label-width="100px">
        <el-form-item label="IP地址">
          <el-input v-model="addForm.ip" disabled />
        </el-form-item>
        <el-form-item label="设备名称">
          <el-input v-model="addForm.name" placeholder="请输入设备名称" />
        </el-form-item>
        <el-form-item label="设备类型">
          <el-select v-model="addForm.device_type">
            <el-option label="交换机" value="switch" />
            <el-option label="路由器" value="router" />
            <el-option label="防火墙" value="firewall" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="addDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddDevice">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getDiscoveryList, startScan as startScanApi, addDiscoveredDevice } from '@/api/network/discovery-alert'

const scanForm = reactive({ ip_range: '', scan_name: '' })
const scanning = ref(false)
const scanResult = ref(null)
const loading = ref(false)
const recordList = ref([])
const total = ref(0)
const queryParams = reactive({ page: 1, page_size: 10 })
const addDialogVisible = ref(false)
const addForm = reactive({ ip: '', name: '', device_type: 'switch' })

const getRecords = async () => {
  loading.value = true
  try {
    const res = await getDiscoveryList(queryParams)
    if (res.code === 200) {
      recordList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const startScan = async () => {
  if (!scanForm.ip_range) {
    ElMessage.warning('请输入IP范围')
    return
  }
  scanning.value = true
  try {
    const res = await startScanApi(scanForm)
    if (res.code === 200) {
      scanResult.value = res.data
      ElMessage.success(`扫描完成，发现 ${res.data.found_count} 个设备`)
      getRecords()
    } else {
      ElMessage.error(res.msg || '扫描失败')
    }
  } catch (e) {
    ElMessage.error('扫描失败')
  } finally {
    scanning.value = false
  }
}

const handleAddDevice = (ip) => {
  addForm.ip = ip
  addForm.name = `Device-${ip}`
  addForm.device_type = 'switch'
  addDialogVisible.value = true
}

const submitAddDevice = async () => {
  try {
    await addDiscoveredDevice(addForm)
    ElMessage.success('设备添加成功')
    addDialogVisible.value = false
  } catch (e) {
    ElMessage.error('添加失败')
  }
}

onMounted(() => { getRecords() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
.mt8 { margin-top: 8px; }
</style>
