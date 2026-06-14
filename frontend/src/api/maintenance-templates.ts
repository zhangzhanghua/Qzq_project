import request from '@/utils/request'

interface TemplateParams {
  skip?: number
  limit?: number
  keyword?: string
  device_type?: string
  status?: number
}

interface MaintenanceItemCreateParams {
  name: string
  code: string
  description?: string
  cycle_type: string
  cycle_days?: number
  sort_order?: number
  is_required?: boolean
  form_config?: Record<string, any>
}

interface TemplateCreateParams {
  name: string
  code: string
  description?: string
  device_type?: string
  is_default?: boolean
  items?: MaintenanceItemCreateParams[]
}

interface TemplateUpdateParams {
  name?: string
  code?: string
  description?: string
  device_type?: string
  is_default?: boolean
  status?: number
}

interface MaintenanceItemInfo {
  id: number
  name: string
  code: string
  description?: string
  cycle_type: string
  cycle_days?: number
  sort_order: number
  is_required: boolean
  form_config?: Record<string, any>
  status: number
}

interface TemplateInfo {
  id: number
  name: string
  code: string
  description?: string
  device_type?: string
  is_default: boolean
  status: number
  items: MaintenanceItemInfo[]
  created_at: string
}

export function getTemplates(params: TemplateParams): Promise<TemplateInfo[]> {
  return request.get('/maintenance-templates', { params })
}

export function getTemplate(id: number): Promise<TemplateInfo> {
  return request.get(`/maintenance-templates/${id}`)
}

export function createTemplate(data: TemplateCreateParams): Promise<TemplateInfo> {
  return request.post('/maintenance-templates', data)
}

export function updateTemplate(id: number, data: TemplateUpdateParams): Promise<TemplateInfo> {
  return request.put(`/maintenance-templates/${id}`, data)
}

export function deleteTemplate(id: number): Promise<any> {
  return request.delete(`/maintenance-templates/${id}`)
}

export function addTemplateItem(templateId: number, data: MaintenanceItemCreateParams): Promise<MaintenanceItemInfo> {
  return request.post(`/maintenance-templates/${templateId}/items`, data)
}

export function updateTemplateItem(templateId: number, itemId: number, data: Partial<MaintenanceItemCreateParams>): Promise<MaintenanceItemInfo> {
  return request.put(`/maintenance-templates/${templateId}/items/${itemId}`, data)
}

export function deleteTemplateItem(templateId: number, itemId: number): Promise<any> {
  return request.delete(`/maintenance-templates/${templateId}/items/${itemId}`)
}
