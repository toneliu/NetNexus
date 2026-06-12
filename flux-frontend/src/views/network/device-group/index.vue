<template>
  <div class="app-container">
    <el-row :gutter="20">
      <!-- 分组树 -->
      <el-col :span="6">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>设备分组</span>
              <el-button type="primary" size="small" @click="handleAddGroup">
                <el-icon><Plus /></el-icon>
              </el-button>
            </div>
          </template>
          <el-tree
            :data="groupTree"
            :props="{ label: 'name', children: 'children' }"
            node-key="id"
            highlight-current
            default-expand-all
            @node-click="handleNodeClick"
          >
            <template #default="{ node, data }">
              <div class="tree-node">
                <span>{{ node.label }}</span>
                <span class="tree-actions">
                  <el-button type="primary" link size="small" @click.stop="handleEditGroup(data)">
                    <el-icon><Edit /></el-icon>
                  </el-button>
                  <el-button type="danger" link size="small" @click.stop="handleDeleteGroup(data)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </span>
              </div>
            </template>
          </el-tree>
        </el-card>
      </el-col>

      <!-- 分组设备 -->
      <el-col :span="18">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>{{ currentGroup ? currentGroup.name + ' - 设备列表' : '请选择分组' }}</span>
              <el-button v-if="currentGroup" type="primary" size="small" @click="handleAddDevices">
                <el-icon><Plus /></el-icon>添加设备
              </el-button>
            </div>
          </template>

          <el-table v-if="currentGroup" v-loading="loading" :data="deviceList" border>
            <el-table-column label="设备名称" prop="name" min-width="120" />
            <el-table-column label="IP地址" width="140">
              <template #default="{ row }">{{ row.ipAddress || row.ip_address || '-' }}</template>
            </el-table-column>
            <el-table-column label="设备类型" width="100">
              <template #default="{ row }">
                <el-tag>{{ row.deviceType || row.device_type }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="80" align="center">
              <template #default="{ row }">
                <el-tag :type="(row.isActive || row.is_active) ? 'success' : 'danger'" size="small">
                  {{ (row.isActive || row.is_active) ? '在线' : '离线' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="100" fixed="right">
              <template #default="{ row }">
                <el-button type="danger" link @click="handleRemoveDevice(row)">
                  <el-icon><Delete /></el-icon>移除
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-empty v-else description="请在左侧选择分组" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 添加/编辑分组对话框 -->
    <el-dialog v-model="groupDialogVisible" :title="groupDialogTitle" width="500px">
      <el-form :model="groupForm" label-width="100px">
        <el-form-item label="分组名称" required>
          <el-input v-model="groupForm.name" placeholder="请输入分组名称" />
        </el-form-item>
        <el-form-item label="分组编码" required>
          <el-input v-model="groupForm.code" placeholder="请输入分组编码" />
        </el-form-item>
        <el-form-item label="父分组">
          <el-select v-model="groupForm.parent_id" placeholder="无" clearable style="width: 100%">
            <el-option label="无" :value="0" />
            <el-option v-for="g in allGroups" :key="g.id" :label="g.name" :value="g.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="groupForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="groupDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitGroup">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加设备对话框 -->
    <el-dialog v-model="deviceDialogVisible" title="添加设备到分组" width="600px">
      <el-transfer
        v-model="selectedDeviceIds"
        :data="allDevices"
        :titles="['可选设备', '已选设备']"
        :props="{ key: 'id', label: 'name' }"
      />
      <template #footer>
        <el-button @click="deviceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAddDevices">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getGroupTree, getAllGroups, addGroup, updateGroup, deleteGroup, addDevicesToGroup, removeDeviceFromGroup, getGroupDevices } from '@/api/network/advanced'
import { getDeviceList } from '@/api/network/device'

const groupTree = ref([])
const allGroups = ref([])
const currentGroup = ref(null)
const deviceList = ref([])
const loading = ref(false)
const allDevices = ref([])
const selectedDeviceIds = ref([])

const groupDialogVisible = ref(false)
const groupDialogTitle = ref('')
const groupForm = reactive({ name: '', code: '', parent_id: 0, description: '' })
const editingGroupId = ref(null)

const deviceDialogVisible = ref(false)

const loadGroupTree = async () => {
  try {
    const res = await getGroupTree()
    if (res.code === 200) groupTree.value = res.data || []
  } catch (e) { console.error(e) }
}

const loadAllGroups = async () => {
  try {
    const res = await getAllGroups()
    if (res.code === 200) allGroups.value = res.data || []
  } catch (e) { console.error(e) }
}

const handleNodeClick = async (data) => {
  currentGroup.value = data
  await loadGroupDevices(data.id)
}

const loadGroupDevices = async (groupId) => {
  loading.value = true
  try {
    const res = await getGroupDevices(groupId, { page_size: 100 })
    if (res.code === 200) {
      deviceList.value = res.data.rows || []
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

const handleAddGroup = () => {
  groupForm.name = ''
  groupForm.code = ''
  groupForm.parent_id = 0
  groupForm.description = ''
  editingGroupId.value = null
  groupDialogTitle.value = '添加分组'
  groupDialogVisible.value = true
}

const handleEditGroup = (data) => {
  groupForm.name = data.name
  groupForm.code = data.code
  groupForm.parent_id = data.parent_id
  groupForm.description = data.description
  editingGroupId.value = data.id
  groupDialogTitle.value = '编辑分组'
  groupDialogVisible.value = true
}

const submitGroup = async () => {
  try {
    if (editingGroupId.value) {
      await updateGroup(editingGroupId.value, groupForm)
      ElMessage.success('更新成功')
    } else {
      await addGroup(groupForm)
      ElMessage.success('添加成功')
    }
    groupDialogVisible.value = false
    loadGroupTree()
    loadAllGroups()
  } catch (e) { console.error(e) }
}

const handleDeleteGroup = async (data) => {
  try {
    await ElMessageBox.confirm('确认删除该分组？', '警告', { type: 'warning' })
    await deleteGroup(data.id)
    ElMessage.success('删除成功')
    if (currentGroup.value?.id === data.id) currentGroup.value = null
    loadGroupTree()
    loadAllGroups()
  } catch (e) { console.error(e) }
}

const handleAddDevices = async () => {
  // 加载所有设备
  try {
    const res = await getDeviceList({ page_size: 100 })
    if (res.code === 200) {
      allDevices.value = (res.data.rows || []).map(d => ({
        id: d.id,
        name: `${d.name} (${d.ip_address})`
      }))
    }
  } catch (e) { console.error(e) }
  selectedDeviceIds.value = []
  deviceDialogVisible.value = true
}

const submitAddDevices = async () => {
  try {
    await addDevicesToGroup(currentGroup.value.id, { device_ids: selectedDeviceIds.value })
    ElMessage.success('添加成功')
    deviceDialogVisible.value = false
    loadGroupDevices(currentGroup.value.id)
  } catch (e) { console.error(e) }
}

const handleRemoveDevice = async (row) => {
  try {
    await ElMessageBox.confirm('确认从分组移除该设备？', '警告', { type: 'warning' })
    await removeDeviceFromGroup(currentGroup.value.id, row.id)
    ElMessage.success('移除成功')
    loadGroupDevices(currentGroup.value.id)
  } catch (e) { console.error(e) }
}

onMounted(() => {
  loadGroupTree()
  loadAllGroups()
})
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.tree-node { display: flex; justify-content: space-between; align-items: center; width: 100%; }
.tree-actions { display: none; }
.tree-node:hover .tree-actions { display: inline-flex; }
</style>
