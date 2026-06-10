<template>
  <div class="app-container">
    <!-- 搜索表单 -->
    <el-form :model="queryParams" ref="queryForm" :inline="true" class="search-form">
      <el-form-item label="名称" prop="name">
        <el-input v-model="queryParams.name" placeholder="请输入名称" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="IP" prop="ip">
        <el-input v-model="queryParams.ip" placeholder="请输入IP" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="类型" prop="type">
        <el-input v-model="queryParams.type" placeholder="请输入类型" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="位置" prop="location">
        <el-input v-model="queryParams.location" placeholder="请输入位置" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
        <el-button icon="Refresh" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" @click="handleAdd">新增交换机</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="success" :disabled="!multipleSelection.length" @click="handleBatchSendConfig">批量下发配置</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-button type="info" @click="handleExport">导出Excel</el-button>
      </el-col>
      <el-col :span="1.5">
        <el-upload :show-file-list="false" :before-upload="handleImport" accept=".xlsx,.xls">
          <el-button type="warning">导入Excel</el-button>
        </el-upload>
      </el-col>
    </el-row>

    <!-- 数据表格 -->
    <el-table v-loading="loading" :data="switchList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55"/>
      <el-table-column type="index" label="序号" width="60"/>
      <el-table-column prop="name" label="名称" sortable/>
      <el-table-column prop="ip" label="IP" sortable/>
      <el-table-column prop="type" label="类型" sortable/>
      <el-table-column prop="protocol" label="协议" sortable/>
      <el-table-column prop="location" label="位置信息" sortable/>
      <el-table-column label="操作" width="260">
        <template #default="scope">
          <el-button @click="handleEdit(scope.row)">编辑</el-button>
          <el-button @click="handleSendConfig(scope.row)">下发配置</el-button>
          <el-button type="danger" @click="handleDelete(scope.row)">删除</el-button>
          <el-button size="mini" type="primary" @click="handleSendBindingConfig(scope.row)">下发IP-MAC绑定</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件 -->
    <pagination
      v-show="total > 0"
      :total="total"
      v-model:page="queryParams.page_num"
      v-model:limit="queryParams.page_size"
      @pagination="getList"
    />

    <!-- 新增/编辑弹窗表单 -->
    <el-dialog :title="isEdit ? '编辑交换机' : '新增交换机'" v-model="dialogVisible" width="500px">
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name"/>
        </el-form-item>
        <el-form-item label="IP" prop="ip">
          <el-input v-model="form.ip"/>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="form.username"/>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="form.password" type="password"/>
        </el-form-item>
        <el-form-item label="协议" prop="protocol">
          <el-select v-model="form.protocol">
            <el-option label="SSH" value="SSH"/>
            <el-option label="Telnet" value="Telnet"/>
          </el-select>
        </el-form-item>
        <el-form-item label="类型" prop="type">
          <el-input v-model="form.type"/>
        </el-form-item>
        <el-form-item label="位置信息" prop="location">
          <el-input v-model="form.location"/>
        </el-form-item>
        <el-form-item label="备注" prop="description">
          <el-input v-model="form.description"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>

    <!-- 下发结果弹窗 -->
    <el-dialog v-model="sendDialogVisible" title="下发结果" width="600px">
      <div>
        <h4>命令：</h4>
        <pre>{{ sendResult.commands && sendResult.commands.join('\n') }}</pre>
        <h4>执行结果：</h4>
        <pre>{{ sendResult.ssh_result && sendResult.ssh_result.output }}</pre>
      </div>
      <template #footer>
        <el-button @click="sendDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import {
  getSwitchList, addSwitch, updateSwitch, deleteSwitch, sendConfig, batchSendConfig, sendBindingConfig, batchAddSwitch
} from '@/api/system/switch'

export default {
  data() {
    return {
      // 遮罩层
      loading: false,
      // 总条数
      total: 0,
      // 交换机列表
      switchList: [],
      // 选中数组
      multipleSelection: [],
      // 弹出层标题
      dialogVisible: false,
      // 是否编辑
      isEdit: false,
      // 查询参数
      queryParams: {
        page_num: 1,
        page_size: 10,
        name: undefined,
        ip: undefined,
        type: undefined,
        location: undefined
      },
      // 表单参数
      form: {
        id: null,
        name: '',
        ip: '',
        username: '',
        password: '',
        protocol: 'SSH',
        type: '',
        location: '',
        description: ''
      },
      // 表单校验
      formRules: {
        name: [{ required: true, message: '请输入名称', trigger: 'blur' }],
        ip: [
          { required: true, message: '请输入IP', trigger: 'blur' },
          { pattern: /^(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)){3}$/, message: 'IP格式不正确', trigger: 'blur' }
        ],
        username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
        password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
        protocol: [{ required: true, message: '请选择协议', trigger: 'change' }],
        type: [{ required: true, message: '请输入类型', trigger: 'blur' }],
        location: [{ required: true, message: '请输入位置信息', trigger: 'blur' }]
      },
      sendDialogVisible: false,
      sendResult: {}
    }
  },
  methods: {
    /** 查询列表 */
    getList() {
      this.loading = true
      getSwitchList(this.queryParams).then(res => {
        this.switchList = res.rows
        this.total = res.total
        this.loading = false
      })
    },
    /** 搜索按钮操作 */
    handleQuery() {
      this.queryParams.page_num = 1
      this.getList()
    },
    /** 重置按钮操作 */
    resetQuery() {
      this.$refs.queryForm.resetFields()
      this.handleQuery()
    },
    /** 分页大小改变 */
    handleSizeChange(val) {
      this.queryParams.pageSize = val
      this.getList()
    },
    /** 页码改变 */
    handleCurrentChange(val) {
      this.queryParams.pageNum = val
      this.getList()
    },
    handleSelectionChange(val) {
      this.multipleSelection = val
    },
    handleSendConfig(row) {
      this.$confirm('确定下发配置到该交换机？').then(() => {
        sendConfig(row.id).then(res => {
          this.$message.success(res.data.msg)
        })
      })
    },
    handleBatchSendConfig() {
      const ids = this.multipleSelection.map(item => item.id)
      this.$confirm('确定批量下发配置？').then(() => {
        batchSendConfig(ids).then(res => {
          this.$message.success('批量下发完成')
        })
      })
    },
    handleAdd() {
      this.isEdit = false
      this.dialogVisible = true
      this.form = {
        id: null,
        name: '',
        ip: '',
        username: '',
        password: '',
        protocol: 'SSH',
        type: '',
        location: '',
        description: ''
      }
    },
    handleEdit(row) {
      this.isEdit = true
      this.dialogVisible = true
      this.form = { ...row }
    },
    submitForm() {
      this.$refs.formRef.validate(valid => {
        if (!valid) return
        const api = this.isEdit ? updateSwitch : addSwitch
        const postData = {
          name: this.form.name,
          ip: this.form.ip,
          username: this.form.username,
          password: this.form.password,
          protocol: this.form.protocol,
          type: this.form.type,
          location: this.form.location,
          description: this.form.description
        }
        if (this.isEdit) postData.id = this.form.id
        api(postData).then(res => {
          this.$message.success('操作成功')
          this.dialogVisible = false
          this.getList()
        })
      })
    },
    handleDelete(row) {
      this.$confirm('确定删除该交换机？').then(() => {
        deleteSwitch(row.id).then(res => {
          this.$message.success('删除成功')
          this.getList()
        })
      })
    },
    async handleSendBindingConfig(row) {
      const res = await sendBindingConfig(row.id)
      this.sendResult = res.data
      this.sendDialogVisible = true
    },
    /** 导出Excel */
    handleExport() {
      this.loading = true
      // 构建查询参数，移除未定义的值
      const params = {
        page_num: 1,
        page_size: 10000  // 设置较大的页面大小以获取所有符合条件的数据
      }
      Object.keys(this.queryParams).forEach(key => {
        if (this.queryParams[key] !== undefined && this.queryParams[key] !== '' && key !== 'page_num' && key !== 'page_size') {
          params[key] = this.queryParams[key]
        }
      })

      // 先获取筛选后的数据
      getSwitchList(params).then(res => {
        const list = res.rows || []
        if (list.length === 0) {
          this.$message.warning('没有数据可导出')
          this.loading = false
          return
        }

        import('@/utils/vendor/Export2Excel').then(excel => {
          const tHeader = ['名称', 'IP', '类型', '协议', '位置信息', '备注']
          const filterVal = ['name', 'ip', 'type', 'protocol', 'location', 'description']
          const data = list.map(row => filterVal.map(k => row[k] || ''))
          excel.export_json_to_excel({
            header: tHeader,
            data,
            filename: '交换机列表',
            autoWidth: true
          })
          this.loading = false
          this.$message.success('导出成功')
        }).catch(err => {
          console.error('导出失败:', err)
          this.$message.error('导出失败')
          this.loading = false
        })
      }).catch(err => {
        console.error('获取数据失败:', err)
        this.$message.error('获取数据失败')
        this.loading = false
      })
    },
    async handleImport(file) {
      const { read, utils } = await import('xlsx')
      const reader = new FileReader()
      reader.onload = async e => {
        const wb = read(e.target.result, { type: 'array' })
        const ws = wb.Sheets[wb.SheetNames[0]]
        const json = utils.sheet_to_json(ws)
        // 字段映射：中文表头转英文
        const fieldMap = {
          '名称': 'name',
          'IP': 'ip',
          '用户名': 'username',
          '密码': 'password',
          '协议': 'protocol',
          '类型': 'type',
          '位置信息': 'location',
          '备注': 'description'
        }
        const ipPattern = /^(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)){3}$/
        const mapped = []
        const invalidIp = []
        for (const item of json) {
          const obj = {}
          for (const key in fieldMap) {
            obj[fieldMap[key]] = item[key] !== undefined ? String(item[key]) : ''
          }
          if (!ipPattern.test(obj.ip)) {
            invalidIp.push(obj.ip)
            continue
          }
          mapped.push(obj)
        }
        await this.$confirm('确定导入这些交换机信息？')
        const res = await batchAddSwitch(mapped)
        let msg = `成功导入${res.data.total}条数据。`
        if (res.data.skipped_ip && res.data.skipped_ip.length > 0) {
          msg += `\n以下IP已存在未导入：${res.data.skipped_ip.join(', ')}`
        }
        if (invalidIp.length > 0) {
          msg += `\n以下IP格式不正确未导入：${invalidIp.join(', ')}`
        }
        this.$alert(msg, '导入结果', { confirmButtonText: '确定' })
        this.getList()
      }
      reader.readAsArrayBuffer(file)
      return false
    }
  },
  mounted() {
    this.getList()
  }
}
</script>

<style scoped>
.app-container {
  padding: 20px;
}
.search-form {
  margin-top: 20px;
  background-color: #fff;
  padding: 20px;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}
.mb8 {
  margin-bottom: 8px;
}
</style> 