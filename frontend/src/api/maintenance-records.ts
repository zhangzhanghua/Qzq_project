import request from '@/utils/request'

interface RecordParams {
  skip?: number
  limit?: number
  keyword?: string
  device_id?: number
  maintenance_item_id?: number
  user_id?: number
  start_date?: string
  end_date?: string
}

interface RecordCreateParams {
  task_id: number
  content?: string
  form_data?: Record<string, any>
  remark?: string
}

interface RecordInfo {
  id: number
  task: {
    id: number
    task_no: string
  }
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
  user: {
    id: number
    username: string
    real_name: string
  }
  content?: string
  form_data?: Record<string, any>
  images?: string[]
  videos?: string[]
  attachments?: string[]
  remark?: string
  completed_at: string
  created_at: string
}

export function getRecords(params: RecordParams): Promise<RecordInfo[]> {
  return request.get('/maintenance-records', { params })
}

export function getRecord(id: number): Promise<RecordInfo> {
  return request.get(`/maintenance-records/${id}`)
}

export function createRecord(data: RecordCreateParams): Promise<RecordInfo> {
  return request.post('/maintenance-records', data)
}

export function uploadImages(recordId: number, files: File[]): Promise<any> {
  const formData = new FormData()
  files.forEach((file) => {
    formData.append('files', file)
  })
  return request.post(`/maintenance-records/${recordId}/upload-images`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function uploadVideos(recordId: number, files: File[]): Promise<any> {
  const formData = new FormData()
  files.forEach((file) => {
    formData.append('files', file)
  })
  return request.post(`/maintenance-records/${recordId}/upload-videos`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function uploadAttachments(recordId: number, files: File[]): Promise<any> {
  const formData = new FormData()
  files.forEach((file) => {
    formData.append('files', file)
  })
  return request.post(`/maintenance-records/${recordId}/upload-attachments`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}
