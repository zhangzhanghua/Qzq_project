import request from '@/utils/request'

interface UserParams {
  skip?: number
  limit?: number
  keyword?: string
  role_id?: number
  organization_id?: number
}

interface UserCreateParams {
  username: string
  password: string
  real_name: string
  phone?: string
  email?: string
  role_id: number
  organization_id: number
}

interface UserUpdateParams {
  real_name?: string
  phone?: string
  email?: string
  role_id?: number
  organization_id?: number
  status?: number
}

interface UserInfo {
  id: number
  username: string
  real_name: string
  phone?: string
  email?: string
  role: {
    id: number
    name: string
    code: string
  }
  organization: {
    id: number
    name: string
    code: string
  }
  status: number
  created_at: string
}

export function getUsers(params: UserParams): Promise<UserInfo[]> {
  return request.get('/users', { params })
}

export function getUser(id: number): Promise<UserInfo> {
  return request.get(`/users/${id}`)
}

export function createUser(data: UserCreateParams): Promise<UserInfo> {
  return request.post('/users', data)
}

export function updateUser(id: number, data: UserUpdateParams): Promise<UserInfo> {
  return request.put(`/users/${id}`, data)
}

export function deleteUser(id: number): Promise<any> {
  return request.delete(`/users/${id}`)
}

export function resetPassword(id: number, newPassword?: string): Promise<any> {
  return request.post(`/users/${id}/reset-password`, null, {
    params: { new_password: newPassword },
  })
}
