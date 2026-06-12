<template>
  <div class="app-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>批量命令</span>
          <el-button type="primary" plain @click="handleAdd">
            <el-icon><Plus /></el-icon>新建批量任务
          </el-button>
        </div>
      </template>

      <el-table v-loading="loading" :data="batchList" border>
        <el-table-column label="任务名称" min-width="150">
          <template #default="{ row }">{{ row.batchName || row.batch_name || '-' }}</template>
        </el-table-column>
        <el-table-column label="命令" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">{{ row.commandText || row.command_text || '-' }}</template>
        </el-table-column>
        <el-table-column label="设备数量" width="100" align="center">
          <template #default="{ row }">{{ row.deviceCount || row.device_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="成功" width="80" align="center">
          <template #default="{ row }">{{ row.successCount || row.success_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="失败" width="80" align="center">
          <template #default="{ row }">{{ row.failedCount || row.failed_count || 0 }}</template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleDetail(row)">
              <el-icon><View /></el-icon>详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-show="total > 0"
        v-model:current-page="queryParams.page"
        v-model:page-size="queryParams.page_size"
        :page-sizes="[10, 20, 50]"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
        @size-change="getList"
        @current-change="getList"
      />
    </el-card>

    <!-- 新建批量任务对话框 -->
    <el-dialog v-model="dialogVisible" title="新建批量任务" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="任务名称">
          <el-input v-model="form.batch_name" placeholder="请输入任务名称" />
        </el-form-item>
        <el-form-item label="执行命令" prop="command_text">
          <el-input v-model="form.command_text" type="textarea" :rows="3" placeholder="请输入要执行的命令" />
        </el-form-item>
        <el-form-item label="选择设备" prop="device_ids">
          <el-select v-model="form.device_ids" multiple placeholder="请选择设备" style="width: 100%">
            <el-option v-for="d in devices" :key="d.id" :label="`${d.name} (${d.ip_address})`" :value="d.id" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">执行</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getDeviceList } from '@/api/network/device'
import request from '@/utils/request'

const queryParams = reactive({ page: 1, page_size: 10 })
const batchList = ref([])
const total = ref(0)
const loading = ref(false)
const dialogVisible = ref(false)
const submitting = ref(false)
const devices = ref([])

const form = reactive({
  batch_name: '',
  command_text: '',
  device_ids: []
})

const rules = {
  command_text: [{ required: true, message: '请输入命令', trigger: 'blur' }],
  device_ids: [{ required: true, message: '请选择设备', trigger: 'change' }]
}

const getList = async () => {
  loading.value = true
  try {
    const res = await request({
      url: '/network/batch-command/list',
      method: 'get',
      params: queryParams
    })
    if (res.code === 200) {
      batchList.value = res.data?.rows || []
      total.value = res.data?.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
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

const handleAdd = () => {
  form.batch_name = ''
  form.command_text = ''
  form.device_ids = []
  dialogVisible.value = true
}

const submitForm = async () => {
  submitting.value = true
  try {
    const res = await request({
      url: '/network/batch-command',
      method: 'post',
      data: form
    })
    if (res.code === 200) {
      ElMessage.success('任务已创建')
      dialogVisible.value = false
      getList()
    } else {
      ElMessage.error(res.msg || '创建失败')
    }
  } catch (e) {
    ElMessage.error('创建失败')
  } finally {
    submitting.value = false
  }
}

const handleDetail = (row) => {
  ElMessage.info('查看详情: ' + row.batch_name)
}

const getStatusType = (status) => {
  const types = { pending: 'info', running: 'warning', completed: 'success', failed: 'danger' }
  return types[status] || 'info'
}

const getStatusLabel = (status) => {
  const labels = { pending: '待执行', running: '执行中', completed: '已完成', failed: '失败' }
  return labels[status] || status
}

onMounted(() => {
  getList()
  getDevices()
})
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
