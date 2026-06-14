import request from '@/utils/request'

interface DashboardParams {
  start_date?: string
  end_date?: string
}

interface DashboardInfo {
  device_count: number
  today_pending_count: number
  today_completed_count: number
  overdue_count: number
  completion_rate: number
  fault_ranking: Array<{
    type: string
    count: number
  }>
  team_ranking: Array<{
    organization_id: number
    total: number
    completed: number
    rate: number
  }>
  completion_trend: Array<{
    date: string
    total: number
    completed: number
    rate: number
  }>
}

interface DeviceStatusInfo {
  status_list: Array<{
    status: number
    count: number
  }>
}

interface MaintenanceCycleInfo {
  cycle_list: Array<{
    cycle_type: string
    count: number
  }>
}

export function getDashboard(params?: DashboardParams): Promise<DashboardInfo> {
  return request.get('/statistics/dashboard', { params })
}

export function getDeviceStatus(): Promise<DeviceStatusInfo> {
  return request.get('/statistics/device-status')
}

export function getMaintenanceCycle(): Promise<MaintenanceCycleInfo> {
  return request.get('/statistics/maintenance-cycle')
}
