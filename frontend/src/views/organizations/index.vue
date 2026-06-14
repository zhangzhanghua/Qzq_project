<template>
  <div class="organizations-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>组织管理</span>
          <el-button type="primary" @click="showAddDialog">新增组织</el-button>
        </div>
      </template>
      <el-table :data="organizations" stripe border row-key="id" default-expand-all>
        <el-table-column prop="name" label="组织名称" width="200" />
        <el-table-column prop="code" label="组织编码" width="120" />
        <el-table-column prop="level" label="层级" width="80">
          <template #default="{ row }">
            <el-tag>{{ ['','集团','公司','科室','队组'][row.level] || row.level }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">{{ row.status === 1 ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑组织' : '新增组织'" width="500px">
      <el-form :model="form" label-width="80px">
        <el-form-item label="名称"><el-input v-model="form.name" /></el-form-item>
        <el-form-item label="编码"><el-input v-model="form.code" /></el-form-item>
        <el-form-item label="层级"><el-input-number v-model="form.level" :min="1" :max="4" /></el-form-item>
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
import { getOrganizations, createOrganization, updateOrganization, deleteOrganization } from '@/api/organizations'

const organizations = ref<any[]>([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ name: '', code: '', level: 4, description: '' })

onMounted(() => { fetchOrganizations() })

async function fetchOrganizations() {
  try { organizations.value = await getOrganizations({}) } catch (e) { console.error(e) }
}

function showAddDialog() { isEdit.value = false; form.value = { name: '', code: '', level: 4, description: '' }; dialogVisible.value = true }
function showEditDialog(row: any) { isEdit.value = true; form.value = { ...row }; dialogVisible.value = true }

async function handleSubmit() {
  try {
    if (isEdit.value) { await updateOrganization(form.value.id, form.value) } else { await createOrganization(form.value) }
    ElMessage.success('操作成功'); dialogVisible.value = false; fetchOrganizations()
  } catch (e) { ElMessage.error('操作失败') }
}

async function handleDelete(row: any) {
  await ElMessageBox.confirm('确定要删除吗？', '提示', { type: 'warning' })
  try { await deleteOrganization(row.id); ElMessage.success('删除成功'); fetchOrganizations() } catch (e) { ElMessage.error('删除失败') }
}
</script>

<style scoped>.card-header { display: flex; justify-content: space-between; align-items: center; }</style>
