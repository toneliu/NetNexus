<template>
  <div class="app-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>Word导出组件使用示例</span>
        </div>
      </template>
      
      <el-alert
        title="使用说明"
        type="info"
        :closable="false"
        show-icon
      >
        <p>1. 在页面中引入 WordExport 组件</p>
        <p>2. 传入 tableName 参数指定表名</p>
        <p>3. 可选择传入 defaultData 默认数据</p>
        <p>4. 监听导出成功和失败事件</p>
      </el-alert>

      <el-divider />

      <el-row :gutter="20">
        <el-col :span="12">
          <el-card>
            <template #header>
              <span>基础用法</span>
            </template>
            
            <WordExport
              table-name="sys_user"
              button-text="导出用户信息"
              @export-success="handleExportSuccess"
              @export-error="handleExportError"
            />
            
            <el-divider />
            
            <p>代码示例：</p>
            <el-input
              type="textarea"
              :rows="8"
              readonly
              :model-value="basicExampleCode"
            />
          </el-col>

        <el-col :span="12">
          <el-card>
            <template #header>
              <span>带默认数据</span>
            </template>
            
            <WordExport
              table-name="sys_user"
              button-text="导出指定数据"
              :default-data="defaultData"
              @export-success="handleExportSuccess"
              @export-error="handleExportError"
            />
            
            <el-divider />
            
            <p>代码示例：</p>
            <el-input
              type="textarea"
              :rows="8"
              readonly
              :model-value="defaultDataExampleCode"
            />
          </el-col>
      </el-row>

      <el-divider />

      <el-card>
        <template #header>
          <span>测试数据</span>
        </template>
        
        <el-button @click="generateTestData">生成测试数据</el-button>
        <el-button @click="clearTestData">清空测试数据</el-button>
        
        <el-divider />
        
        <el-table :data="testData" border style="width: 100%">
          <el-table-column prop="name" label="姓名" />
          <el-table-column prop="age" label="年龄" />
          <el-table-column prop="email" label="邮箱" />
          <el-table-column prop="phone" label="电话" />
        </el-table>
      </el-card>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import WordExport from '@/components/WordExport/index.vue'

const testData = ref([])

const defaultData = ref([
  {
    "user_name": "张三",
    "age": 25,
    "email": "zhangsan@example.com",
    "phonenumber": "13800138000"
  },
  {
    "user_name": "李四",
    "age": 30,
    "email": "lisi@example.com",
    "phonenumber": "13800138001"
  }
])

const basicExampleCode = `<template>
  <WordExport
    table-name="sys_user"
    button-text="导出用户信息"
    @export-success="handleExportSuccess"
    @export-error="handleExportError"
  />
</template>

<script setup>
import WordExport from '@/components/WordExport/index.vue'

const handleExportSuccess = (result) => {
  console.log('导出成功:', result)
}

const handleExportError = (error) => {
  console.error('导出失败:', error)
}
<\/script>`

const defaultDataExampleCode = `<template>
  <WordExport
    table-name="sys_user"
    button-text="导出指定数据"
    :default-data="defaultData"
    @export-success="handleExportSuccess"
    @export-error="handleExportError"
  />
</template>

<script setup>
import WordExport from '@/components/WordExport/index.vue'

const defaultData = [
  {
    "user_name": "张三",
    "age": 25,
    "email": "zhangsan@example.com",
    "phonenumber": "13800138000"
  }
]

const handleExportSuccess = (result) => {
  console.log('导出成功:', result)
}

const handleExportError = (error) => {
  console.error('导出失败:', error)
}
<\/script>`

const generateTestData = () => {
  testData.value = [
    {
      name: '张三',
      age: 25,
      email: 'zhangsan@example.com',
      phone: '13800138000'
    },
    {
      name: '李四',
      age: 30,
      email: 'lisi@example.com',
      phone: '13800138001'
    },
    {
      name: '王五',
      age: 28,
      email: 'wangwu@example.com',
      phone: '13800138002'
    }
  ]
}

const clearTestData = () => {
  testData.value = []
}

const handleExportSuccess = (result) => {
  ElMessage.success(`导出成功: ${result.fileName}`)
}

const handleExportError = (error) => {
  ElMessage.error(`导出失败: ${error.message || '未知错误'}`)
}
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-divider {
  margin: 20px 0;
}
</style> 