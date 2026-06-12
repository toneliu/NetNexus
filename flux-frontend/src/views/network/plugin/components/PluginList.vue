<template>
  <div>
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" plain @click="handleAdd">
          <el-icon><Plus /></el-icon>新增插件
        </el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="warning" plain @click="handleSeed" :loading="seeding">
          <el-icon><Download /></el-icon>初始化默认插件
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
      <el-table-column label="操作" width="250" fixed="right">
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

    <!-- 插件表单对话框 -->
    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px" append-to-body>
      <el-form ref="pluginFormRef" :model="pluginForm" :rules="pluginRules" label-width="100px">
        <el-form-item label="插件名称" prop="name">
          <el-input v-model="pluginForm.name" placeholder="请输入插件名称" />
        </el-form-item>
        <el-form-item label="插件编码" prop="code">
          <el-input v-model="pluginForm.code" placeholder="请输入插件编码（唯一）" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="厂商" prop="vendor">
          <el-input v-model="pluginForm.vendor" placeholder="请输入厂商名称" />
        </el-form-item>
        <el-form-item label="设备类型" prop="device_type">
          <el-select v-model="pluginForm.device_type" placeholder="请选择设备类型" style="width: 100%">
            <el-option label="交换机" value="switch" />
            <el-option label="路由器" value="router" />
            <el-option label="防火墙" value="firewall" />
            <el-option label="无线AP" value="ap" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="型号匹配" prop="model_pattern">
          <el-input v-model="pluginForm.model_pattern" placeholder="正则表达式，如 S[0-9]+.*" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="pluginForm.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
        <el-form-item label="状态" prop="is_active">
          <el-switch v-model="pluginForm.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitPlugin" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>

    <!-- 命令列表对话框 -->
    <el-dialog v-model="commandDialogVisible" :title="`${currentPlugin?.name} - 命令列表`" width="900px">
      <el-row :gutter="10" class="mb8">
        <el-col :span="1.5">
          <el-button type="primary" plain size="small" @click="handleAddCommand">
            <el-icon><Plus /></el-icon>新增命令
          </el-button>
        </el-col>
      </el-row>
      <el-table :data="commandList" border max-height="400">
        <el-table-column label="命令键" prop="command_key" width="130" />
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
        <el-table-column label="操作" width="130" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEditCommand(row)">
              <el-icon><Edit /></el-icon>编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDeleteCommand(row)">
              <el-icon><Delete /></el-icon>删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-dialog>

    <!-- 命令表单对话框 -->
    <el-dialog v-model="commandFormVisible" :title="commandDialogTitle" width="600px" append-to-body>
      <el-form ref="commandFormRef" :model="commandForm" :rules="commandRules" label-width="100px">
        <el-form-item label="命令键" prop="command_key">
          <el-input v-model="commandForm.command_key" placeholder="如 show_version" />
        </el-form-item>
        <el-form-item label="命令名称" prop="command_name">
          <el-input v-model="commandForm.command_name" placeholder="如 查看版本" />
        </el-form-item>
        <el-form-item label="命令内容" prop="command_text">
          <el-input v-model="commandForm.command_text" type="textarea" :rows="3" placeholder="如 display version" />
        </el-form-item>
        <el-form-item label="命令类型" prop="command_type">
          <el-select v-model="commandForm.command_type" style="width: 100%">
            <el-option label="查询(query)" value="query" />
            <el-option label="配置(config)" value="config" />
          </el-select>
        </el-form-item>
        <el-form-item label="超时时间" prop="timeout">
          <el-input-number v-model="commandForm.timeout" :min="5" :max="300" />
          <span style="margin-left: 8px; color: #909399">秒</span>
        </el-form-item>
        <el-form-item label="排序" prop="sort_order">
          <el-input-number v-model="commandForm.sort_order" :min="0" :max="999" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="commandFormVisible = false">取消</el-button>
        <el-button type="primary" @click="submitCommand" :loading="submitting">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getPluginList, addPlugin, updatePlugin, deletePlugin,
  getPluginCommands, addPluginCommand, updatePluginCommand, deletePluginCommand,
  seedDefaultPlugins
} from '@/api/network/plugin'

const queryParams = reactive({ page: 1, page_size: 10 })
const pluginList = ref([])
const total = ref(0)
const loading = ref(false)
const seeding = ref(false)
const submitting = ref(false)

// 插件表单
const dialogVisible = ref(false)
const dialogTitle = ref('')
const isEdit = ref(false)
const pluginFormRef = ref(null)
const pluginForm = reactive({
  id: null,
  name: '',
  code: '',
  vendor: '',
  device_type: 'switch',
  model_pattern: '',
  description: '',
  is_active: true
})
const pluginRules = {
  name: [{ required: true, message: '请输入插件名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入插件编码', trigger: 'blur' }]
}

// 命令相关
const commandDialogVisible = ref(false)
const commandList = ref([])
const currentPlugin = ref(null)

// 命令表单
const commandFormVisible = ref(false)
const commandDialogTitle = ref('')
const commandFormRef = ref(null)
const isEditCommand = ref(false)
const currentCommandId = ref(null)
const commandForm = reactive({
  command_key: '',
  command_name: '',
  command_text: '',
  command_type: 'query',
  timeout: 30,
  sort_order: 0
})
const commandRules = {
  command_key: [{ required: true, message: '请输入命令键', trigger: 'blur' }],
  command_name: [{ required: true, message: '请输入命令名称', trigger: 'blur' }],
  command_text: [{ required: true, message: '请输入命令内容', trigger: 'blur' }]
}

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

const handleAdd = () => {
  isEdit.value = false
  dialogTitle.value = '新增插件'
  Object.assign(pluginForm, {
    id: null, name: '', code: '', vendor: '',
    device_type: 'switch', model_pattern: '', description: '', is_active: true
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  dialogTitle.value = '编辑插件'
  Object.assign(pluginForm, {
    id: row.id, name: row.name, code: row.code, vendor: row.vendor,
    device_type: row.device_type, model_pattern: row.model_pattern,
    description: row.description, is_active: row.is_active
  })
  dialogVisible.value = true
}

const submitPlugin = async () => {
  try {
    await pluginFormRef.value.validate()
    submitting.value = true
    const data = { ...pluginForm }
    delete data.id

    if (isEdit.value) {
      await updatePlugin(pluginForm.id, data)
      ElMessage.success('更新成功')
    } else {
      await addPlugin(data)
      ElMessage.success('添加成功')
    }
    dialogVisible.value = false
    getList()
  } catch (e) {
    if (e !== false) console.error(e)
  } finally {
    submitting.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确认删除插件「${row.name}」？关联的命令模板和设备绑定也将被删除。`, '警告', { type: 'warning' })
    await deletePlugin(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

const handleSeed = async () => {
  try {
    await ElMessageBox.confirm('将初始化华为/H3C/Cisco/锐捷等默认插件和命令模板，已有数据不会被覆盖。确认继续？', '初始化默认插件', { type: 'info' })
    seeding.value = true
    const res = await seedDefaultPlugins()
    if (res.code === 200) {
      ElMessage.success(res.data?.message || '初始化成功')
      getList()
    } else {
      ElMessage.error(res.msg || '初始化失败')
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  } finally {
    seeding.value = false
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

const handleAddCommand = () => {
  isEditCommand.value = false
  commandDialogTitle.value = '新增命令'
  currentCommandId.value = null
  Object.assign(commandForm, {
    command_key: '', command_name: '', command_text: '',
    command_type: 'query', timeout: 30, sort_order: 0
  })
  commandFormVisible.value = true
}

const handleEditCommand = (row) => {
  isEditCommand.value = true
  commandDialogTitle.value = '编辑命令'
  currentCommandId.value = row.id
  Object.assign(commandForm, {
    command_key: row.command_key, command_name: row.command_name,
    command_text: row.command_text, command_type: row.command_type,
    timeout: row.timeout, sort_order: row.sort_order
  })
  commandFormVisible.value = true
}

const submitCommand = async () => {
  try {
    await commandFormRef.value.validate()
    submitting.value = true

    if (isEditCommand.value) {
      await updatePluginCommand(currentCommandId.value, { ...commandForm })
      ElMessage.success('更新成功')
    } else {
      await addPluginCommand(currentPlugin.value.id, { ...commandForm })
      ElMessage.success('添加成功')
    }
    commandFormVisible.value = false
    // 刷新命令列表
    const res = await getPluginCommands(currentPlugin.value.id)
    if (res.code === 200) {
      commandList.value = res.data || []
    }
  } catch (e) {
    if (e !== false) console.error(e)
  } finally {
    submitting.value = false
  }
}

const handleDeleteCommand = async (row) => {
  try {
    await ElMessageBox.confirm(`确认删除命令「${row.command_name}」？`, '警告', { type: 'warning' })
    await deletePluginCommand(row.id)
    ElMessage.success('删除成功')
    const res = await getPluginCommands(currentPlugin.value.id)
    if (res.code === 200) {
      commandList.value = res.data || []
    }
  } catch (e) {
    if (e !== 'cancel') console.error(e)
  }
}

onMounted(() => { getList() })
</script>

<style scoped>
.mb8 { margin-bottom: 8px; }
</style>
