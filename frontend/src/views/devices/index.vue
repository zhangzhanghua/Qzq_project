<template>
  <div class="devices-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>设备管理</span>
          <el-button type="primary" @click="showAddDialog">新增设备</el-button>
        </div>
      </template>
      <el-form :inline="true" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="搜索设备编号/名称" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchDevices">搜索</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="devices" stripe border v-loading="loading">
        <el-table-column prop="device_no" label="设备编号" width="130" />
        <el-table-column prop="device_name" label="设备名称" width="150" />
        <el-table-column prop="device_type" label="设备类型" width="100" />
        <el-table-column prop="organization.name" label="所属组织" width="130" />
        <el-table-column prop="template.name" label="检修模板" width="130" />
        <el-table-column prop="location" label="安装位置" width="150" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">{{ row.status === 1 ? '正常' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="showEditDialog(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑设备' : '新增设备'" width="600px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="设备编号"><el-input v-model="form.device_no" /></el-form-item>
        <el-form-item label="设备名称"><el-input v-model="form.device_name" /></el-form-item>
        <el-form-item label="设备类型"><el-input v-model="form.device_type" /></el-form-item>
        <el-form-item label="设备型号"><el-input v-model="form.model" /></el-form-item>
        <el-form-item label="安装位置"><el-input v-model="form.location" /></el-form-item>
        <el-form-item label="所属组织"><el-input-number v-model="form.organization_id" :min="1" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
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
import { getDevices, createDevice, updateDevice, deleteDevice } from '@/api/devices'

const devices = ref<any[]>([])
const loading = ref(false)
const searchKeyword = ref('')
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({ device_no: '', device_name: '', device_type: '', model: '', location: '', organization_id: 1, description: '' })

onMounted(() => { fetchDevices() })

async function fetchDevices() {
  loading.value = true
  try { devices.value = await getDevices({ keyword: searchKeyword.value }) } catch (e) { console.error(e) } finally { loading.value = false }
}

function showAddDialog() { isEdit.value = false; form.value = { device_no: '', device_name: '', device_type: '', model: '', location: '', organization_id: 1, description: '' }; dialogVisible.value = true }
function showEditDialog(row: any) { isEdit.value = true; form.value = { ...row }; dialogVisible.value = true }

async function handleSubmit() {
  try {
    if (isEdit.value) { await updateDevice(form.value.id, form.value) } else { await createDevice(form.value) }
    ElMessage.success('操作成功'); dialogVisible.value = false; fetchDevices()
  } catch (e) { ElMessage.error('操作失败') }
}

async function handleDelete(row: any) {
  await ElMessageBox.confirm('确定要删除吗？', '提示', { type: 'warning' })
  try { await deleteDevice(row.id); ElMessage.success('删除成功'); fetchDevices() } catch (e) { ElMessage.error('删除失败') }
}
</script>

<style scoped>.card-header { display: flex; justify-content: space-between; align-items: center; } .search-form { margin-bottom: 16px; }</style>
