<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="状态">
        <el-select v-model="queryParams.resolved" placeholder="请选择" clearable>
          <el-option label="未解决" :value="false" />
          <el-option label="已解决" :value="true" />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="handleQuery">
          <el-icon><Search /></el-icon>搜索
        </el-button>
        <el-button @click="resetQuery">
          <el-icon><Refresh /></el-icon>重置
        </el-button>
      </el-form-item>
    </el-form>

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="success" plain @click="handleRefresh">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="conflictList" border>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="MAC地址1" width="150">
        <template #default="{ row }">{{ row.macAddress1 || row.mac_address1 || '-' }}</template>
      </el-table-column>
      <el-table-column label="MAC地址2" width="150">
        <template #default="{ row }">{{ row.macAddress2 || row.mac_address2 || '-' }}</template>
      </el-table-column>
      <el-table-column label="冲突时间" width="160">
        <template #default="{ row }">{{ row.conflictTime || row.conflict_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="状态" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="row.resolved ? 'success' : 'danger'">
            {{ row.resolved ? '已解决' : '未解决' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="解决时间" width="160">
        <template #default="{ row }">{{ row.resolvedTime || row.resolved_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="描述" min-width="150" show-overflow-tooltip>
        <template #default="{ row }">{{ row.description || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button v-if="!row.resolved" type="success" link @click="handleResolve(row)">
            <el-icon><Check /></el-icon>解决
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
import { ElMessage, ElMessageBox } from 'element-plus'
import { getIpConflictList, resolveIpConflict } from '@/api/network/device'

// 查询参数
const queryParams = reactive({
  page: 1,
  page_size: 10,
  resolved: undefined
})

// 数据
const conflictList = ref([])
const total = ref(0)
const loading = ref(false)

// 获取列表
const getList = async () => {
  loading.value = true
  try {
    const res = await getIpConflictList(queryParams)
    if (res.code === 200) {
      conflictList.value = res.data.rows
      total.value = res.data.total
    }
  } catch (error) {
    console.error('获取冲突列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 搜索
const handleQuery = () => {
  queryParams.page = 1
  getList()
}

// 重置
const resetQuery = () => {
  queryParams.resolved = undefined
  handleQuery()
}

// 刷新
const handleRefresh = () => {
  getList()
}

// 解决冲突
const handleResolve = async (row) => {
  try {
    await ElMessageBox.confirm('确认将该冲突标记为已解决？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })
    await resolveIpConflict(row.id)
    ElMessage.success('操作成功')
    getList()
  } catch (error) {
    console.error('操作失败:', error)
  }
}

onMounted(() => {
  getList()
})
</script>

<style scoped>
.search-form {
  margin-bottom: 20px;
}
.mb8 {
  margin-bottom: 8px;
}
</style>
