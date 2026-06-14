<template>
  <div class="dashboard-container">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #409eff">
              <el-icon :size="24"><Monitor /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.device_count }}</div>
              <div class="stat-label">设备总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #e6a23c">
              <el-icon :size="24"><Clock /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.today_pending_count }}</div>
              <div class="stat-label">今日待检修</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #67c23a">
              <el-icon :size="24"><CircleCheck /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.today_completed_count }}</div>
              <div class="stat-label">今日已完成</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <div class="stat-content">
            <div class="stat-icon" style="background-color: #f56c6c">
              <el-icon :size="24"><Warning /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.overdue_count }}</div>
              <div class="stat-label">超期检修</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-row">
      <el-col :span="16">
        <el-card shadow="hover">
          <template #header>
            <span>完成率趋势</span>
          </template>
          <div ref="completionTrendChart" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <el-col :span="8">
        <el-card shadow="hover">
          <template #header>
            <span>故障排行</span>
          </template>
          <div ref="faultRankingChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>队组完成率排行</span>
          </template>
          <div ref="teamRankingChart" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card shadow="hover">
          <template #header>
            <span>完成率统计</span>
          </template>
          <div class="completion-rate">
            <el-progress
              type="dashboard"
              :percentage="dashboard.completion_rate"
              :color="completionRateColor"
            >
              <template #default>
                <span class="percentage-text">{{ dashboard.completion_rate.toFixed(1) }}%</span>
              </template>
            </el-progress>
            <div class="rate-label">今日完成率</div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import * as echarts from 'echarts'
import { getDashboard } from '@/api/statistics'

const completionTrendChart = ref<HTMLElement>()
const faultRankingChart = ref<HTMLElement>()
const teamRankingChart = ref<HTMLElement>()

const dashboard = reactive({
  device_count: 0,
  today_pending_count: 0,
  today_completed_count: 0,
  overdue_count: 0,
  completion_rate: 0,
  fault_ranking: [],
  team_ranking: [],
  completion_trend: [],
})

const completionRateColor = [
  { color: '#f56c6c', percentage: 20 },
  { color: '#e6a23c', percentage: 40 },
  { color: '#5cb87a', percentage: 60 },
  { color: '#1989fa', percentage: 80 },
  { color: '#6f7ad3', percentage: 100 },
]

let completionTrendChartInstance: echarts.ECharts | null = null
let faultRankingChartInstance: echarts.ECharts | null = null
let teamRankingChartInstance: echarts.ECharts | null = null

onMounted(async () => {
  await fetchDashboard()
  initCharts()
  window.addEventListener('resize', handleResize)
})

async function fetchDashboard() {
  try {
    const data = await getDashboard()
    Object.assign(dashboard, data)
  } catch (error) {
    console.error('获取仪表盘数据失败:', error)
  }
}

function initCharts() {
  // 完成率趋势图
  if (completionTrendChart.value) {
    completionTrendChartInstance = echarts.init(completionTrendChart.value)
    completionTrendChartInstance.setOption({
      tooltip: {
        trigger: 'axis',
      },
      legend: {
        data: ['总任务', '已完成', '完成率'],
      },
      xAxis: {
        type: 'category',
        data: dashboard.completion_trend.map(item => item.date),
      },
      yAxis: [
        {
          type: 'value',
          name: '任务数',
        },
        {
          type: 'value',
          name: '完成率',
          axisLabel: {
            formatter: '{value}%',
          },
        },
      ],
      series: [
        {
          name: '总任务',
          type: 'bar',
          data: dashboard.completion_trend.map(item => item.total),
        },
        {
          name: '已完成',
          type: 'bar',
          data: dashboard.completion_trend.map(item => item.completed),
        },
        {
          name: '完成率',
          type: 'line',
          yAxisIndex: 1,
          data: dashboard.completion_trend.map(item => item.rate),
          itemStyle: {
            color: '#67c23a',
          },
        },
      ],
    })
  }
  
  // 故障排行图
  if (faultRankingChart.value) {
    faultRankingChartInstance = echarts.init(faultRankingChart.value)
    faultRankingChartInstance.setOption({
      tooltip: {
        trigger: 'item',
      },
      series: [
        {
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: {
            borderRadius: 10,
            borderColor: '#fff',
            borderWidth: 2,
          },
          label: {
            show: false,
            position: 'center',
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 14,
              fontWeight: 'bold',
            },
          },
          labelLine: {
            show: false,
          },
          data: dashboard.fault_ranking.map(item => ({
            value: item.count,
            name: item.type,
          })),
        },
      ],
    })
  }
  
  // 队组排行图
  if (teamRankingChart.value) {
    teamRankingChartInstance = echarts.init(teamRankingChart.value)
    teamRankingChartInstance.setOption({
      tooltip: {
        trigger: 'axis',
      },
      xAxis: {
        type: 'value',
        axisLabel: {
          formatter: '{value}%',
        },
      },
      yAxis: {
        type: 'category',
        data: dashboard.team_ranking.map((item, index) => `队组${index + 1}`),
      },
      series: [
        {
          type: 'bar',
          data: dashboard.team_ranking.map(item => ({
            value: item.rate,
            itemStyle: {
              color: item.rate >= 80 ? '#67c23a' : item.rate >= 60 ? '#e6a23c' : '#f56c6c',
            },
          })),
        },
      ],
    })
  }
}

function handleResize() {
  completionTrendChartInstance?.resize()
  faultRankingChartInstance?.resize()
  teamRankingChartInstance?.resize()
}
</script>

<style scoped lang="scss">
.dashboard-container {
  .stat-cards {
    margin-bottom: 20px;
    
    .stat-card {
      .stat-content {
        display: flex;
        align-items: center;
        
        .stat-icon {
          width: 48px;
          height: 48px;
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          color: white;
          margin-right: 16px;
        }
        
        .stat-info {
          .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #303133;
          }
          
          .stat-label {
            font-size: 14px;
            color: #909399;
          }
        }
      }
    }
  }
  
  .chart-row {
    margin-bottom: 20px;
    
    .chart-container {
      height: 300px;
    }
    
    .completion-rate {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      height: 300px;
      
      .percentage-text {
        font-size: 20px;
        font-weight: bold;
      }
      
      .rate-label {
        margin-top: 16px;
        font-size: 14px;
        color: #909399;
      }
    }
  }
}
</style>
