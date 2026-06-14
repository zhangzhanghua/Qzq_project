<template>
  <div class="statistics-container">
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value">{{ dashboard.device_count || 0 }}</div>
            <div class="stat-label">设备总数</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #e6a23c">{{ dashboard.today_pending_count || 0 }}</div>
            <div class="stat-label">今日待执行</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #67c23a">{{ dashboard.today_completed_count || 0 }}</div>
            <div class="stat-label">今日已完成</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-value" style="color: #f56c6c">{{ dashboard.overdue_count || 0 }}</div>
            <div class="stat-label">超期任务</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>设备状态分布</span>
          </template>
          <div class="chart-placeholder">
            <el-table :data="deviceStatusList" stripe border size="small">
              <el-table-column prop="status" label="状态">
                <template #default="{ row }">
                  {{ row.status === 1 ? '正常' : '禁用' }}
                </template>
              </el-table-column>
              <el-table-column prop="count" label="数量" />
            </el-table>
          </div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
            <span>故障排行</span>
          </template>
          <div class="chart-placeholder">
            <el-table :data="dashboard.fault_ranking || []" stripe border size="small">
              <el-table-column prop="type" label="故障类型" />
              <el-table-column prop="count" label="次数" />
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <span>检修完成趋势</span>
          </template>
          <div class="chart-placeholder">
            <el-table :data="dashboard.completion_trend || []" stripe border size="small">
              <el-table-column prop="date" label="日期" width="120" />
              <el-table-column prop="total" label="计划" />
              <el-table-column prop="completed" label="完成" />
              <el-table-column prop="rate" label="完成率">
                <template #default="{ row }">
                  {{ (row.rate * 100).toFixed(1) }}%
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { getDashboard, getDeviceStatus } from '@/api/statistics'

const dashboard = ref<any>({})
const deviceStatusList = ref<any[]>([])

onMounted(() => {
  fetchDashboard()
  fetchDeviceStatus()
})

async function fetchDashboard() {
  try { dashboard.value = await getDashboard() } catch (e) { console.error(e) }
}

async function fetchDeviceStatus() {
  try {
    const res = await getDeviceStatus()
    deviceStatusList.value = res.status_list || []
  } catch (e) { console.error(e) }
}
</script>

<style scoped>
.stat-cards .el-card { text-align: center; }
.stat-card { padding: 10px 0; }
.stat-value { font-size: 32px; font-weight: bold; color: #303133; }
.stat-label { font-size: 14px; color: #909399; margin-top: 8px; }
.chart-placeholder { min-height: 200px; display: flex; align-items: center; justify-content: center; }
</style>
