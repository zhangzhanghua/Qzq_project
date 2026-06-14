import request from '@/utils/request'

interface TaskParams {
  skip?: number
  limit?: number
  keyword?: string
  device_id?: number
  assignee_id?: number
  status?: number
  start_date?: string
  end_date?: string
}

interface TaskInfo {
  id: number
  task_no: string
  device: {
    id: number
    device_no: string
    device_name: string
  }
  maintenance_item: {
    id: number
    name: string
    code: string
  }
  assignee: {
    id: number
    username: string
    real_name: string
  }
  due_date: string
  status: number
  started_at?: string
  completed_at?: string
  created_at: string
}

export function getTasks(params: TaskParams): Promise<TaskInfo[]> {
  return request.get('/maintenance-tasks', { params })
}

export function getTask(id: number): Promise<TaskInfo> {
  return request.get(`/maintenance-tasks/${id}`)
}

export function startTask(id: number): Promise<any> {
  return request.put(`/maintenance-tasks/${id}/start`)
}

export function completeTask(id: number): Promise<any> {
  return request.put(`/maintenance-tasks/${id}/complete`)
}
