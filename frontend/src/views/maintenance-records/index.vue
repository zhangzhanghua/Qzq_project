<template>
  <div class="records-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>检修记录</span>
        </div>
      </template>
      <el-form :inline="true" class="search-form">
        <el-form-item label="关键词">
          <el-input v-model="searchKeyword" placeholder="搜索设备/检修项" clearable />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="fetchRecords">搜索</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="records" stripe border v-loading="loading">
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="任务编号" width="150">
          <template #default="{ row }">
            {{ row.task?.task_no }}
          </template>
        </el-table-column>
        <el-table-column label="设备" width="150">
          <template #default="{ row }">
            {{ row.device?.device_name }}
          </template>
        </el-table-column>
        <el-table-column label="检修项" width="130">
          <template #default="{ row }">
            {{ row.maintenance_item?.name }}
          </template>
        </el-table-column>
        <el-table-column label="操作人" width="100">
          <template #default="{ row }">
            {{ row.user?.real_name }}
          </template>
        </el-table-column>
        <el-table-column prop="content" label="检修内容" min-width="150" show-overflow-tooltip />
        <el-table-column label="图片" width="70">
          <template #default="{ row }">
            <el-tag v-if="row.images?.length" size="small">{{ row.images.length }}张</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="视频" width="70">
          <template #default="{ row }">
            <el-tag v-if="row.videos?.length" size="small" type="warning">{{ row.videos.length }}个</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="completed_at" label="完成时间" width="170" />
        <el-table-column label="操作" width="80" fixed="right">
          <template #default="{ row }">
            <el-button size="small" type="primary" @click="showDetail(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog v-model="detailVisible" title="检修记录详情" width="700px">
      <el-descriptions :column="2" border>
        <el-descriptions-item label="任务编号">{{ detailData.task?.task_no }}</el-descriptions-item>
        <el-descriptions-item label="设备">{{ detailData.device?.device_name }}</el-descriptions-item>
        <el-descriptions-item label="检修项">{{ detailData.maintenance_item?.name }}</el-descriptions-item>
        <el-descriptions-item label="操作人">{{ detailData.user?.real_name }}</el-descriptions-item>
        <el-descriptions-item label="完成时间" :span="2">{{ detailData.completed_at }}</el-descriptions-item>
        <el-descriptions-item label="检修内容" :span="2">{{ detailData.content || '-' }}</el-descriptions-item>
        <el-descriptions-item label="备注" :span="2">{{ detailData.remark || '-' }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getRecords } from '@/api/maintenance-records'

const records = ref<any[]>([])
const loading = ref(false)
const searchKeyword = ref('')
const detailVisible = ref(false)
const detailData = ref<any>({})

onMounted(() => { fetchRecords() })

async function fetchRecords() {
  loading.value = true
  try { records.value = await getRecords({ keyword: searchKeyword.value }) } catch (e) { console.error(e) } finally { loading.value = false }
}

function showDetail(row: any) {
  detailData.value = row
  detailVisible.value = true
}
</script>

<style scoped>
.card-header { display: flex; justify-content: space-between; align-items: center; }
.search-form { margin-bottom: 16px; }
</style>
