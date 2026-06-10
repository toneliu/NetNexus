<template>
  <div class="app-container">
    <!-- 搜索表单 -->
    <el-form :model="queryParams" ref="queryForm" :inline="true" class="search-form">
      <el-form-item label="IP地址" prop="ip">
        <el-input v-model="queryParams.ip" placeholder="请输入IP地址" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="MAC地址" prop="mac">
        <el-input v-model="queryParams.mac" placeholder="请输入MAC地址" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="使用人" prop="user">
        <el-input v-model="queryParams.user" placeholder="请输入使用人" clearable @keyup.enter="handleQuery"/>
      </el-form-item>
      <el-form-item label="部门" prop="dept_name">
        <el-select
          v-model="queryParams.dept_name"
          placeholder="请选择部门"
          clearable
          filterable
          style="width: 240px"
          @change="handleDeptChange"
        >
          <el-option
            v-for="item in deptOptions"
            :key="item"
            :label="item"
            :value="item"
          />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" icon="Search" @click="handleQuery">搜索</el-button>
        <el-button icon="Refresh" @click="resetQuery">重置</el-button>
      </el-form-item>
    </el-form>

    <!-- 操作按钮 -->
    <el-row :gutter="10" class="mb8">
      <el-col :span="1.5">
        <el-button type="primary" @click="handleAdd">新增绑定</el-button>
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
    <el-table v-loading="loading" :data="bindingList" @selection-change="handleSelectionChange">
      <el-table-column type="selection" width="55"/>
      <el-table-column type="index" label="序号" width="60"/>
      <el-table-column prop="ip" label="IP地址" sortable/>
      <el-table-column label="MAC地址" sortable>
        <template #default="scope">
          {{ formatMac(scope.row.mac) }}
        </template>
      </el-table-column>
      <el-table-column prop="user" label="使用人" sortable/>
      <el-table-column prop="deptName" label="部门" sortable/>
      <el-table-column label="操作">
        <template #default="scope">
          <el-button @click="handleEdit(scope.row)">编辑</el-button>
          <el-button type="danger" @click="handleDelete(scope.row)">删除</el-button>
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
    <el-dialog :title="isEdit ? '编辑绑定' : '新增绑定'" v-model="dialogVisible" width="500px">
      <el-form :model="form" :rules="formRules" ref="formRef" label-width="100px">
        <el-form-item label="IP地址" prop="ip">
          <el-input v-model="form.ip"/>
        </el-form-item>
        <el-form-item label="MAC地址" prop="mac">
          <el-input v-model="form.mac"/>
        </el-form-item>
        <el-form-item label="使用人" prop="user">
          <el-input v-model="form.user"/>
        </el-form-item>
        <el-form-item label="部门" prop="deptName">
          <el-select
            v-model="form.deptName"
            placeholder="请选择部门"
            filterable
            style="width: 100%"
            @change="handleFormDeptChange"
          >
            <el-option
              v-for="item in deptOptions"
              :key="item"
              :label="item"
              :value="item"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import {
  getBindingList, addBinding, updateBinding, deleteBinding, batchAddBinding
} from '@/api/system/switch'
import { listDept } from '@/api/system/dept'

export default {
  data() {
    return {
      // 遮罩层
      loading: false,
      // 总条数
      total: 0,
      // 绑定列表
      bindingList: [],
      // 部门选项
      deptOptions: [],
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
        ip: undefined,
        mac: undefined,
        user: undefined,
        dept_name: undefined
      },
      // 表单参数
      form: {
        id: null,
        ip: '',
        mac: '',
        user: '',
        deptName: '',
        description: ''
      },
      // 表单校验
      formRules: {
        ip: [
          { required: true, message: '请输入IP地址', trigger: 'blur' },
          { pattern: /^(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)){3}$/, message: 'IP地址格式不正确', trigger: 'blur' }
        ],
        mac: [
          { required: true, message: '请输入MAC地址', trigger: 'blur' },
          { pattern: /^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$/, message: 'MAC地址格式不正确', trigger: 'blur' }
        ],
        user: [
          { required: true, message: '请输入使用人', trigger: 'blur' }
        ],
        deptName: [
          { required: true, message: '请选择部门', trigger: 'change' }
        ]
      }
    }
  },
  created() {
    this.getList()
    this.getDeptOptions()
  },
  methods: {
    /** 查询列表 */
    getList() {
      this.loading = true
      // 构建查询参数，移除未定义的值
      const params = {}
      Object.keys(this.queryParams).forEach(key => {
        if (this.queryParams[key] !== undefined && this.queryParams[key] !== '') {
          params[key] = this.queryParams[key]
        }
      })
      getBindingList(params).then(res => {
        this.bindingList = res.rows
        this.total = res.total
        this.loading = false
      })
    },
    /** 获取部门选项 */
    getDeptOptions() {
      console.log('开始获取部门列表...')
      listDept().then(res => {
        console.log('部门API响应:', res)
        if (!res.data) {
          console.error('部门数据为空')
          return
        }
        // 从部门树状数据中提取所有部门名称
        const extractDeptNames = (depts) => {
          let names = []
          if (!Array.isArray(depts)) {
            console.error('部门数据不是数组:', depts)
            return names
          }
          depts.forEach(dept => {
            if (dept.deptName) {
              names.push(dept.deptName)
            }
            if (dept.children && Array.isArray(dept.children) && dept.children.length > 0) {
              names = names.concat(extractDeptNames(dept.children))
            }
          })
          return names
        }
        const deptNames = extractDeptNames(res.data)
        console.log('提取的部门列表:', deptNames)
        // 去重并排序
        this.deptOptions = Array.from(new Set(deptNames)).sort()
        console.log('初始化后的部门选项:', this.deptOptions)
      }).catch(error => {
        console.error('获取部门列表失败:', error)
      })
    },
    /** 处理部门选择变化 */
    handleDeptChange(value) {
      console.log('部门选择变化:', value)
      this.queryParams.dept_name = value
    },
    /** 处理表单部门选择变化 */
    handleFormDeptChange(value) {
      console.log('表单部门选择变化:', value)
      this.form.deptName = value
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
      this.queryParams.page_size = val
      this.getList()
    },
    /** 页码改变 */
    handleCurrentChange(val) {
      this.queryParams.page_num = val
      this.getList()
    },
    handleSelectionChange(val) {
      this.multipleSelection = val
    },
    handleAdd() {
      this.isEdit = false
      this.dialogVisible = true
      this.form = {
        id: null,
        ip: '',
        mac: '',
        user: '',
        deptName: '',
        description: ''
      }
    },
    handleEdit(row) {
      this.isEdit = true
      this.dialogVisible = true
      // 确保复制所有字段，包括deptName
      this.form = {
        id: row.id,
        ip: row.ip,
        mac: row.mac,
        user: row.user,
        deptName: row.deptName,
        description: row.description
      }
    },
    submitForm() {
      this.$refs.formRef.validate(valid => {
        if (!valid) return
        const api = this.isEdit ? updateBinding : addBinding
        const { ip, mac, user, deptName, id, description } = this.form
        const postData = this.isEdit ? 
          { id, ip, mac, user, deptName, description } : 
          { ip, mac, user, deptName, description }
        api(postData).then(res => {
          this.$message.success('操作成功')
          this.dialogVisible = false
          this.getList()
        }).catch(error => {
          this.$message.error(error.message || '操作失败')
        })
      })
    },
    handleDelete(row) {
      this.$confirm('确定删除该绑定？').then(() => {
        deleteBinding(row.id).then(res => {
          this.$message.success('删除成功')
          this.getList()
        })
      })
    },
    formatMac(mac) {
      if (!mac) return ''
      const m = mac.replace(/[^A-Fa-f0-9]/g, '').toUpperCase()
      return m.match(/.{1,2}/g)?.join(':') || mac
    },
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
      getBindingList(params).then(res => {
        const list = res.rows || []
        if (list.length === 0) {
          this.$message.warning('没有数据可导出')
          this.loading = false
          return
        }

        import('@/utils/vendor/Export2Excel').then(excel => {
          const tHeader = ['IP地址', 'MAC地址', '使用人', '部门']
          const filterVal = ['ip', 'mac', 'user', 'deptName']
          const data = list.map(row => filterVal.map(k => {
            if (k === 'mac') {
              return this.formatMac(row[k])
            }
            return row[k]
          }))
          excel.export_json_to_excel({
            header: tHeader,
            data,
            filename: 'IP-MAC绑定',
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
        // 字段映射
        const fieldMap = {
          'IP地址': 'ip',
          'MAC地址': 'mac',
          '使用人': 'user',
          '部门': 'deptName'
        }
        const ipPattern = /^(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d{2}|[1-9]?\d)){3}$/
        const macPattern = /^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$|^[0-9A-Fa-f]{12}$/
        const mapped = []
        const invalidIp = []
        const invalidMac = []
        for (const item of json) {
          const obj = {}
          for (const key in fieldMap) {
            obj[fieldMap[key]] = item[key] !== undefined ? String(item[key]) : ''
          }
          if (!ipPattern.test(obj.ip)) {
            invalidIp.push(obj.ip)
            continue
          }
          if (!macPattern.test(obj.mac)) {
            invalidMac.push(obj.mac)
            continue
          }
          mapped.push(obj)
        }
        await this.$confirm('确定导入这些IP-MAC绑定信息？')
        const res = await batchAddBinding(mapped)
        let msg = `成功导入${res.data.total}条数据。`
        if (res.data.skipped_ip && res.data.skipped_ip.length > 0) {
          msg += `\n以下IP已存在未导入：${res.data.skipped_ip.join(', ')}`
        }
        if (res.data.invalid_ip && res.data.invalid_ip.length > 0) {
          msg += `\n以下IP格式不正确未导入：${res.data.invalid_ip.join(', ')}`
        }
        if (res.data.invalid_mac && res.data.invalid_mac.length > 0) {
          msg += `\n以下MAC格式不正确未导入：${res.data.invalid_mac.join(', ')}`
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