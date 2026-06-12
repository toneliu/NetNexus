<template>
  <div>
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="状态">
        <el-select v-model="queryParams.status" placeholder="请选择" clearable>
          <el-option label="待审批" value="pending" />
          <el-option label="已通过" value="approved" />
          <el-option label="已拒绝" value="rejected" />
          <el-option label="已取消" value="cancelled" />
        </el-select>
      </el-form-item>
      <el-form-item label="关键字">
        <el-input v-model="queryParams.keyword" placeholder="申请编号/IP/MAC" clearable @keyup.enter="getList" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="getList">
          <el-icon><Search /></el-icon>搜索
        </el-button>
        <el-button @click="resetQuery">
          <el-icon><Refresh /></el-icon>重置
        </el-button>
      </el-form-item>
    </el-form>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="applyList" border>
      <el-table-column label="申请编号" width="180">
        <template #default="{ row }">{{ row.applyNo || row.apply_no || '-' }}</template>
      </el-table-column>
      <el-table-column label="申请人" width="100">
        <template #default="{ row }">{{ row.applyUserName || row.apply_user_name || '-' }}</template>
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
      <el-table-column label="审批人" width="100">
        <template #default="{ row }">{{ row.approveUserName || row.approve_user_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="申请时间" width="160">
        <template #default="{ row }">{{ row.applyTime || row.apply_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100" fixed="right">
        <template #default="{ row }">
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { getApplyList } from '@/api/network/ip-mac-apply'

const queryParams = reactive({
  page: 1,
  page_size: 10,
  status: undefined,
  keyword: undefined
})

const applyList = ref([])
const total = ref(0)
const loading = ref(false)

const getList = async () => {
  loading.value = true
  try {
    const res = await getApplyList(queryParams)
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

const resetQuery = () => {
  queryParams.status = undefined
  queryParams.keyword = undefined
  queryParams.page = 1
  getList()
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
.search-form {
  margin-bottom: 20px;
}
</style>
