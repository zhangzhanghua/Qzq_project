import request from '@/utils/request'

interface OrganizationParams {
  skip?: number
  limit?: number
  keyword?: string
  level?: number
  parent_id?: number
}

interface OrganizationCreateParams {
  name: string
  code: string
  parent_id?: number
  level: number
  description?: string
}

interface OrganizationUpdateParams {
  name?: string
  code?: string
  parent_id?: number
  level?: number
  description?: string
  status?: number
}

interface OrganizationInfo {
  id: number
  name: string
  code: string
  parent_id?: number
  level: number
  description?: string
  status: number
  children: OrganizationInfo[]
}

export function getOrganizationTree(): Promise<OrganizationInfo[]> {
  return request.get('/organizations/tree')
}

export function getOrganizations(params: OrganizationParams): Promise<OrganizationInfo[]> {
  return request.get('/organizations', { params })
}

export function getOrganization(id: number): Promise<OrganizationInfo> {
  return request.get(`/organizations/${id}`)
}

export function createOrganization(data: OrganizationCreateParams): Promise<OrganizationInfo> {
  return request.post('/organizations', data)
}

export function updateOrganization(id: number, data: OrganizationUpdateParams): Promise<OrganizationInfo> {
  return request.put(`/organizations/${id}`, data)
}

export function deleteOrganization(id: number): Promise<any> {
  return request.delete(`/organizations/${id}`)
}
