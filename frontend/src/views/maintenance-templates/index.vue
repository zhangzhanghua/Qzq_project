<template>
  <div class="templates-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>检修模板</span>
          <el-button type="primary" @click="showAddDialog">新增模板</el-button>
        </div>
      </template>
      <el-form :inline="true" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="搜索模板名称/编码" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchTemplates">搜索</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="templates" stripe border v-loading="loading">
        <el-table-column prop="name" label="模板名称" width="150" />
        <el-table-column prop="code" label="模板编码" width="120" />
        <el-table-column prop="device_type" label="设备类型" width="100" />
        <el-table-column prop="description" label="描述" min-width="150" show-overflow-tooltip />
        <el-table-column prop="is_default" label="默认模板" width="90">
          <template #default="{ row }">
            <el-tag :type="row.is_default ? 'success' : 'info'">{{ row.is_default ? '是' : '否' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="items.length" label="检修项数" width="90" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">{{ row.status === 1 ? '正常' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="170" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑模板' : '新增模板'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="模板名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="模板编码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="设备类型"><el-input v-model="form.device_type" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" :rows="3" /></el-form-item>
        <el-form-item label="默认模板"><el-switch v-model="form.is_default" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getTemplates, createTemplate, updateTemplate, deleteTemplate } from '@/api/maintenance-templates'

const templates = ref<any[]>([])
const loading = ref(false)
const searchKeyword = ref('')
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ name: '', code: '', device_type: '', description: '', is_default: false })
const editingId = ref<number | null>(null)

onMounted(() => { fetchTemplates() })

async function fetchTemplates() {
  loading.value = true
  try { templates.value = await getTemplates({ keyword: searchKeyword.value }) } catch (e) { console.error(e) } finally { loading.value = false }
}

function showAddDialog() {
  isEdit.value = false
  editingId.value = null
  form.value = { name: '', code: '', device_type: '', description: '', is_default: false }
  dialogVisible.value = true
}

function showEditDialog(row: any) {
  isEdit.value = true
  editingId.value = row.id
  form.value = { name: row.name, code: row.code, device_type: row.device_type || '', description: row.description || '', is_default: row.is_default }
  dialogVisible.value = true
}

async function handleSubmit() {
  try {
    if (isEdit.value && editingId.value) {
      await updateTemplate(editingId.value, form.value)
    } else {
      await createTemplate(form.value)
    }
    ElMessage.success('操作成功')
    dialogVisible.value = false
    fetchTemplates()
  } catch (e) { ElMessage.error('操作失败') }
}

async function handleDelete(row: any) {
  await ElMessageBox.confirm('确定要删除该模板吗？', '提示', { type: 'warning' })
  try {
    await deleteTemplate(row.id)
    ElMessage.success('删除成功')
    fetchTemplates()
  } catch (e) { ElMessage.error('删除失败') }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
