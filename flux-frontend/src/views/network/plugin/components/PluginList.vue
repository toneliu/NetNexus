<template>
  <div>
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增插件
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <el-table v-loading="loading" :data="pluginList" border>
      <el-table-column label="插件名称" prop="name" min-width="120" />
      <el-table-column label="插件编码" prop="code" width="150" />
      <el-table-column label="厂商" prop="vendor" width="100" />
      <el-table-column label="设备类型" prop="device_type" width="100" />
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '启用' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleViewCommands(row)">
            <el-icon><List /></el-icon>命令
          </el-button>
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
          </el-button>
          <el-button type="danger" link @click="handleDelete(row)">
            <el-icon><Delete /></el-icon>删除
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

    <!-- 命令列表对话框 -->
    <el-dialog v-model="commandDialogVisible" :title="`${currentPlugin?.name} - 命令列表`" width="800px">
      <el-table :data="commandList" border max-height="400">
        <el-table-column label="命令键" prop="command_key" width="150" />
        <el-table-column label="命令名称" prop="command_name" width="120" />
        <el-table-column label="命令内容" prop="command_text" min-width="200" show-overflow-tooltip />
        <el-table-column label="类型" width="80">
          <template #default="{ row }">
            <el-tag :type="row.command_type === 'query' ? '' : 'warning'" size="small">
              {{ row.command_type }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="超时(秒)" prop="timeout" width="80" />
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPluginList, getPluginCommands } from '@/api/network/plugin'

const queryParams = reactive({ page: 1, page_size: 10 })
const pluginList = ref([])
const total = ref(0)
const loading = ref(false)
const commandDialogVisible = ref(false)
const commandList = ref([])
const currentPlugin = ref(null)

const getList = async () => {
  loading.value = true
  try {
    const res = await getPluginList(queryParams)
    if (res.code === 200) {
      pluginList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const handleViewCommands = async (row) => {
  currentPlugin.value = row
  try {
    const res = await getPluginCommands(row.id)
    if (res.code === 200) {
      commandList.value = res.data || []
    }
  } catch (e) {
    console.error(e)
  }
  commandDialogVisible.value = true
}

const handleAdd = () => {
  // TODO: 添加插件
}

const handleEdit = (row) => {
  // TODO: 编辑插件
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该插件？', '警告', { type: 'warning' })
    // TODO: 删除插件
    getList()
  } catch (e) {
    console.error(e)
  }
}

onMounted(() => { getList() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
</style>
