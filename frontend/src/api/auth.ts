import request from '@/utils/request'

interface LoginParams {
  username: string
  password: string
}

interface LoginResponse {
  access_token: string
  token_type: string
  user_info: {
    id: number
    username: string
    real_name: string
    role: {
      id: number
      name: string
      code: string
      level: number
    }
    organization: {
      id: number
      name: string
      code: string
      level: number
    }
    is_superadmin: boolean
  }
}

interface UserInfo {
  id: number
  username: string
  real_name: string
  role: {
    id: number
    name: string
    code: string
    level: number
  }
  organization: {
    id: number
    name: string
    code: string
    level: number
  }
  is_superadmin: boolean
}

export function login(data: LoginParams): Promise<LoginResponse> {
  return request.post('/auth/login', data)
}

export function logout(): Promise<any> {
  return request.post('/auth/logout')
}

export function getUserInfo(): Promise<UserInfo> {
  return request.get('/auth/me')
}
