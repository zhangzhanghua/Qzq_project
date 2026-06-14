import pytest
from fastapi.testclient import TestClient


def test_login_success(client: TestClient):
    """测试登录成功"""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "user_info" in data


def test_login_wrong_password(client: TestClient):
    """测试登录密码错误"""
    response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "wrong_password",
    })
    assert response.status_code == 401


def test_login_wrong_username(client: TestClient):
    """测试登录用户名错误"""
    response = client.post("/api/auth/login", json={
        "username": "nonexistent",
        "password": "123456",
    })
    assert response.status_code == 401


def test_get_current_user(client: TestClient):
    """测试获取当前用户信息"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 使用token获取用户信息
    response = client.get("/api/auth/me", headers={
        "Authorization": f"Bearer {token}",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "admin"


def test_get_current_user_without_token(client: TestClient):
    """测试未登录获取用户信息"""
    response = client.get("/api/auth/me")
    assert response.status_code == 401


def test_logout(client: TestClient):
    """测试登出"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 使用token登出
    response = client.post("/api/auth/logout", headers={
        "Authorization": f"Bearer {token}",
    })
    assert response.status_code == 200
