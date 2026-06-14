<template>
  <div class="tasks-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>检修任务</span>
        </div>
      </template>
      <el-form :inline="true" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="搜索任务编号" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchStatus" placeholder="全部" clearable>
            <el-option label="待执行" :value="0" />
            <el-option label="进行中" :value="1" />
            <el-option label="已完成" :value="2" />
            <el-option label="已超期" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchTasks">搜索</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tasks" stripe border v-loading="loading">
        <el-table-column prop="task_no" label="任务编号" width="150" />
        <el-table-column label="设备" width="150">
          <template #default="{ row }">
            {{ row.device?.device_name }} ({{ row.device?.device_no }})
          </template>
        </el-table-column>
        <el-table-column label="检修项" width="130">
          <template #default="{ row }">
            {{ row.maintenance_item?.name }}
          </template>
        </el-table-column>
        <el-table-column label="负责人" width="100">
          <template #default="{ row }">
            {{ row.assignee?.real_name }}
          </template>
        </el-table-column>
        <el-table-column prop="due_date" label="计划日期" width="120" />
        <el-table-column prop="status" label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="statusTagType(row.status)">{{ statusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="started_at" label="开始时间" width="170" />
        <el-table-column prop="completed_at" label="完成时间" width="170" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button v-if="row.status === 0" size="small" type="warning" @click="handleStart(row)">开始</el-button>
            <el-button v-if="row.status === 1" size="small" type="success" @click="handleComplete(row)">完成</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getTasks, startTask, completeTask } from '@/api/maintenance-tasks'

const tasks = ref<any[]>([])
const loading = ref(false)
const searchKeyword = ref('')
const searchStatus = ref<number | undefined>(undefined)

onMounted(() => { fetchTasks() })

async function fetchTasks() {
  loading.value = true
  try {
    const params: any = { keyword: searchKeyword.value }
    if (searchStatus.value !== undefined && searchStatus.value !== null) params.status = searchStatus.value
    tasks.value = await getTasks(params)
  } catch (e) { console.error(e) } finally { loading.value = false }
}

function statusText(status: number) {
  const map: Record<number, string> = { 0: '待执行', 1: '进行中', 2: '已完成', 3: '已超期' }
  return map[status] || '未知'
}

function statusTagType(status: number) {
  const map: Record<number, string> = { 0: 'info', 1: 'warning', 2: 'success', 3: 'danger' }
  return map[status] || 'info'
}

async function handleStart(row: any) {
  await ElMessageBox.confirm('确定要开始该任务吗？', '提示', { type: 'info' })
  try { await startTask(row.id); ElMessage.success('任务已开始'); fetchTasks() } catch (e) { ElMessage.error('操作失败') }
}

async function handleComplete(row: any) {
  await ElMessageBox.confirm('确定要完成该任务吗？', '提示', { type: 'success' })
  try { await completeTask(row.id); ElMessage.success('任务已完成'); fetchTasks() } catch (e) { ElMessage.error('操作失败') }
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
