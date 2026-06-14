import request from '@/utils/request'

interface DeviceParams {
  skip?: number
  limit?: number
  keyword?: string
  device_type?: string
  organization_id?: number
  template_id?: number
  status?: number
}

interface DeviceCreateParams {
  device_no: string
  device_name: string
  device_type?: string
  model?: string
  serial_number?: string
  manufacturer?: string
  organization_id: number
  template_id?: number
  install_date?: string
  location?: string
  description?: string
}

interface DeviceUpdateParams {
  device_name?: string
  device_type?: string
  model?: string
  serial_number?: string
  manufacturer?: string
  organization_id?: number
  template_id?: number
  install_date?: string
  location?: string
  description?: string
  status?: number
}

interface DeviceInfo {
  id: number
  device_no: string
  device_name: string
  device_type?: string
  model?: string
  serial_number?: string
  manufacturer?: string
  organization: {
    id: number
    name: string
    code: string
  }
  template?: {
    id: number
    name: string
    code: string
  }
  install_date?: string
  location?: string
  description?: string
  status: number
  created_at: string
}

export function getDevices(params: DeviceParams): Promise<DeviceInfo[]> {
  return request.get('/devices', { params })
}

export function getDevice(id: number): Promise<DeviceInfo> {
  return request.get(`/devices/${id}`)
}

export function createDevice(data: DeviceCreateParams): Promise<DeviceInfo> {
  return request.post('/devices', data)
}

export function updateDevice(id: number, data: DeviceUpdateParams): Promise<DeviceInfo> {
  return request.put(`/devices/${id}`, data)
}

export function deleteDevice(id: number): Promise<any> {
  return request.delete(`/devices/${id}`)
}
