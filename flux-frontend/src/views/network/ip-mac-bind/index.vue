<template>
  <div class="app-container">
    <!-- 搜索区域 -->
    <el-form :inline="true" :model="queryParams" class="search-form">
      <el-form-item label="关键字">
        <el-input v-model="queryParams.keyword" placeholder="IP/MAC/设备名" clearable @keyup.enter="getList" />
      </el-form-item>
      <el-form-item label="状态">
        <el-select v-model="queryParams.status" placeholder="请选择" clearable>
          <el-option label="启用" value="active" />
          <el-option label="禁用" value="inactive" />
        </el-select>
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

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增绑定
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" plain @click="getList">
          <el-icon><Refresh /></el-icon>刷新
        </el-button>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="bindList" border>
      <el-table-column label="IP地址" width="140">
        <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="MAC地址" width="150">
        <template #default="{ row }">{{ row.macAddress || row.mac_address || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备名称" min-width="120" show-overflow-tooltip>
        <template #default="{ row }">{{ row.deviceName || row.device_name || '-' }}</template>
      </el-table-column>
      <el-table-column label="设备位置" min-width="150" show-overflow-tooltip>
        <template #default="{ row }">{{ row.deviceLocation || row.device_location || '-' }}</template>
      </el-table-column>
      <el-table-column label="绑定类型" width="100">
        <template #default="{ row }">
          <el-tag :type="(row.bindType || row.bind_type) === 'static' ? '' : 'warning'">
            {{ (row.bindType || row.bind_type) === 'static' ? '静态' : '动态' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-switch v-model="row.status" active-value="active" inactive-value="inactive" @change="handleStatusChange(row)" />
        </template>
      </el-table-column>
      <el-table-column label="创建时间" width="160">
        <template #default="{ row }">{{ row.createTime || row.create_time || '-' }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150" fixed="right">
        <template #default="{ row }">
          <el-button type="primary" link @click="handleEdit(row)">
            <el-icon><Edit /></el-icon>编辑
          </el-button>
          <el-button type="danger" link @click="handleDelete(row)">
            <el-icon><Delete /></el-icon>删除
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

    <!-- 添加/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px" append-to-body>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item label="IP地址" prop="ip_address">
          <el-input v-model="form.ip_address" placeholder="请输入IP地址" />
        </el-form-item>
        <el-form-item label="MAC地址" prop="mac_address">
          <el-input v-model="form.mac_address" placeholder="请输入MAC地址" />
        </el-form-item>
        <el-form-item label="设备名称">
          <el-input v-model="form.device_name" placeholder="请输入设备名称" />
        </el-form-item>
        <el-form-item label="设备位置">
          <el-input v-model="form.device_location" placeholder="请输入设备位置" />
        </el-form-item>
        <el-form-item label="绑定类型">
          <el-select v-model="form.bind_type" placeholder="请选择">
            <el-option label="静态绑定" value="static" />
            <el-option label="动态绑定" value="dynamic" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取 消</el-button>
          <el-button type="primary" @click="submitForm">确 定</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getBindList, addBind, updateBind, deleteBind } from '@/api/network/ip-mac-apply'

const queryParams = reactive({
  page: 1,
  page_size: 10,
  keyword: undefined,
  status: undefined
})

const bindList = ref([])
const total = ref(0)
const loading = ref(false)
const dialogVisible = ref(false)
const dialogTitle = ref('')
const form = ref({})
const rules = {
  ip_address: [{ required: true, message: '请输入IP地址', trigger: 'blur' }],
  mac_address: [{ required: true, message: '请输入MAC地址', trigger: 'blur' }]
}

const getList = async () => {
  loading.value = true
  try {
    const res = await getBindList(queryParams)
    if (res.code === 200) {
      bindList.value = res.data.rows || []
      total.value = res.data.total || 0
    }
  } catch (error) {
    console.error('获取列表失败:', error)
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryParams.keyword = undefined
  queryParams.status = undefined
  queryParams.page = 1
  getList()
}

const handleAdd = () => {
  form.value = {
    ip_address: '',
    mac_address: '',
    device_name: '',
    device_location: '',
    bind_type: 'static',
    remark: ''
  }
  dialogTitle.value = '新增绑定'
  dialogVisible.value = true
}

const handleEdit = (row) => {
  form.value = { ...row }
  dialogTitle.value = '编辑绑定'
  dialogVisible.value = true
}

const submitForm = async () => {
  try {
    if (form.value.id) {
      await updateBind(form.value.id, form.value)
      ElMessage.success('更新成功')
    } else {
      await addBind(form.value)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    getList()
  } catch (error) {
    console.error('提交失败:', error)
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确认删除该绑定？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    await deleteBind(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    console.error('删除失败:', error)
  }
}

const handleStatusChange = async (row) => {
  try {
    await updateBind(row.id, { status: row.status })
    ElMessage.success('状态更新成功')
  } catch (error) {
    row.status = row.status === 'active' ? 'inactive' : 'active'
    console.error('更新失败:', error)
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
.dialog-footer {
  text-align: right;
}
</style>
