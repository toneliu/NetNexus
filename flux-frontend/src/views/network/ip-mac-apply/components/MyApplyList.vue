<template>
  <div>
    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>提交申请
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="applyList" border>
      <el-table-column label="申请编号" width="180">
        <template #default="{ row }">{{ row.applyNo || row.apply_no || '-' }}</template>
      </el-table-column>
      <el-table-column label="申请类型" width="120">
        <template #default="{ row }">
          <el-tag>{{ getTypeLabel(row.applyType || row.apply_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="MAC地址" width="150">
        <template #default="{ row }">{{ row.macAddress || row.mac_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备名称" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.deviceName || row.device_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">{{ getStatusLabel(row.status) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="申请时间" width="160">
        <template #default="{ row }">{{ row.applyTime || row.apply_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleDetail(row)">
            <el-icon><View /></el-icon>详情
          </el-button>
          <el-button v-if="row.status === 'pending'" type="danger" link @click="handleCancel(row)">
            <el-icon><Close /></el-icon>取消
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <el-pagination
      v-show="total > 0"
      v-model:current-page="queryParams.page"
      v-model:page-size="queryParams.page_size"
      :page-sizes="[10, 20, 50, 100]"
      :total="total"
      layout="total, sizes, prev, pager, next, jumper"
      @size-change="getList"
      @current-change="getList"
    />

    <!-- 提交申请对话框 -->
    <el-dialog v-model="dialogVisible" title="提交IP/MAC申请" width="600px" append-to-body>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="申请类型" prop="apply_type">
          <el-select v-model="form.apply_type" placeholder="请选择">
            <el-option label="仅申请IP" value="ip_only" />
            <el-option label="仅申请MAC" value="mac_only" />
            <el-option label="IP/MAC绑定" value="ip_mac_bind" />
          </el-select>
        </el-form-item>
        <el-form-item v-if="form.apply_type !== 'mac_only'" label="IP地址" prop="ip_address">
          <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
        </el-form-item>
        <el-form-item v-if="form.apply_type !== 'ip_only'" label="MAC地址" prop="mac_address">
          <el-input v-model="form.mac_address" placeholder="请输入MAC地址" />
        </el-form-item>
        <el-form-item label="设备名称">
          <el-input v-model="form.device_name" placeholder="请输入设备名称" />
        </el-form-item>
        <el-form-item label="设备位置">
          <el-input v-model="form.device_location" placeholder="请输入设备位置" />
        </el-form-item>
        <el-form-item label="申请原因">
          <el-input v-model="form.apply_reason" type="textarea" :rows="3" placeholder="请输入申请原因" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitForm">提 交</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getMyApplies, submitApply, cancelApply } from '@/api/network/ip-mac-apply'

const queryParams = reactive({
  page: 1,
  page_size: 10
})

const applyList = ref([])
const total = ref(0)
const loading = ref(false)
const dialogVisible = ref(false)
const form = ref({})
const rules = {
  apply_type: [{ required: true, message: '请选择申请类型', trigger: 'change' }],
  ip_address: [{ required: true, message: '请输入IP地址', trigger: 'blur' }],
  mac_address: [{ required: true, message: '请输入MAC地址', trigger: 'blur' }]
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getMyApplies(queryParams)
    if (res.code === 200) {
      applyList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    console.error('获取列表失败:', error)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  form.value = {
    apply_type: 'ip_mac_bind',
    ip_address: '',
    mac_address: '',
    device_name: '',
    device_location: '',
    apply_reason: ''
  }
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    await submitApply(form.value)
    ElMessage.success('申请提交成功')
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

const handleCancel = async (row) => {
  try {
    await ElMessageBox.confirm('确认取消该申请？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await cancelApply(row.id)
    ElMessage.success('已取消')
    getList()
  } catch (error) {
    console.error('取消失败:', error)
  }
}

const handleDetail = (row) => {
  // TODO: 显示详情
  console.log('查看详情:', row)
}

const getTypeLabel = (type) => {
  const types = { ip_only: '仅IP', mac_only: '仅MAC', ip_mac_bind: 'IP/MAC绑定' }
  return types[type] || type
}

const getStatusLabel = (status) => {
  const statuses = { pending: '待审批', approved: '已通过', rejected: '已拒绝', cancelled: '已取消' }
  return statuses[status] || status
}

const getStatusType = (status) => {
  const types = { pending: 'warning', approved: 'success', rejected: 'danger', cancelled: 'info' }
  return types[status] || ''
}

onMounted(() => {
  getList()
})

defineExpose({ getList })
</script>

<style scoped>
.mb8 {
  margin-bottom: 8px;
}
.dialog-footer {
  text-align: right;
}
</style>
