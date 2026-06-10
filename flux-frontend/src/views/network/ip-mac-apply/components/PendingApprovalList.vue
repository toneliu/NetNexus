<template>
  <div>
    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="applyList" border>
      <el-table-column label="申请编号" prop="apply_no" width="180" />
      <el-table-column label="申请人" prop="apply_user_name" width="100" />
      <el-table-column label="申请类型" width="120">
        <template #default="{ row }">
          <el-tag>{{ getTypeLabel(row.apply_type) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="IP地址" prop="ip_address" width="140" />
      <el-table-column label="MAC地址" prop="mac_address" width="150" />
      <el-table-column label="设备名称" prop="device_name" min-width="120" show-overflow-tooltip />
      <el-table-column label="申请原因" prop="apply_reason" min-width="150" show-overflow-tooltip />
      <el-table-column label="申请时间" prop="apply_time" width="160" />
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="success" link @click="handleApprove(row)">
            <el-icon><Check /></el-icon>通过
          </el-button>
          <el-button type="danger" link @click="handleReject(row)">
            <el-icon><Close /></el-icon>拒绝
          </el-button>
          <el-button type="primary" link @click="handleDetail(row)">
            <el-icon><View /></el-icon>详情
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

    <!-- 审批对话框 -->
    <el-dialog v-model="approveDialogVisible" :title="approveType === 'approve' ? '审批通过' : '审批拒绝'" width="500px" append-to-body>
      <el-form label-width="80px">
        <el-form-item label="审批备注">
          <el-input v-model="approveRemark" type="textarea" :rows="3" placeholder="请输入审批备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="approveDialogVisible = false">取 消</el-button>
          <el-button :type="approveType === 'approve' ? 'success' : 'danger'" @click="submitApprove">确 定</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getPendingApprovals, approveApply, rejectApply } from '@/api/network/ip-mac-apply'

const queryParams = reactive({
  page: 1,
  page_size: 10
})

const applyList = ref([])
const total = ref(0)
const loading = ref(false)
const approveDialogVisible = ref(false)
const approveType = ref('approve')
const approveRemark = ref('')
const currentApply = ref(null)

const getList = async () => {
  loading.value = true
  try {
    const res = await getPendingApprovals(queryParams)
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

const handleApprove = (row) => {
  currentApply.value = row
  approveType.value = 'approve'
  approveRemark.value = ''
  approveDialogVisible.value = true
}

const handleReject = (row) => {
  currentApply.value = row
  approveType.value = 'reject'
  approveRemark.value = ''
  approveDialogVisible.value = true
}

const submitApprove = async () => {
  try {
    const data = { approve_remark: approveRemark.value }
    if (approveType.value === 'approve') {
      await approveApply(currentApply.value.id, data)
      ElMessage.success('审批通过')
    } else {
      await rejectApply(currentApply.value.id, data)
      ElMessage.success('已拒绝')
    }
    approveDialogVisible.value = false
    getList()
  } catch (error) {
    console.error('审批失败:', error)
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

onMounted(() => {
  getList()
})

defineExpose({ getList })
</script>

<style scoped>
.dialog-footer {
  text-align: right;
}
</style>
