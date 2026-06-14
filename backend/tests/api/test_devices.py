import pytest
from fastapi.testclient import TestClient


def test_get_devices(client: TestClient):
    """测试获取设备列表"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 获取设备列表
    response = client.get("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    })
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_device(client: TestClient):
    """测试创建设备"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 创建设备
    response = client.post("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_no": "TEST001",
        "device_name": "测试设备",
        "device_type": "采煤机",
        "organization_id": 1,
    })
    assert response.status_code == 200
    data = response.json()
    assert data["device_no"] == "TEST001"
    assert data["device_name"] == "测试设备"


def test_create_duplicate_device(client: TestClient):
    """测试创建重复设备"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 创建第一个设备
    client.post("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_no": "TEST002",
        "device_name": "测试设备",
        "device_type": "采煤机",
        "organization_id": 1,
    })
    
    # 创建重复设备
    response = client.post("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_no": "TEST002",
        "device_name": "测试设备2",
        "device_type": "采煤机",
        "organization_id": 1,
    })
    assert response.status_code == 400


def test_update_device(client: TestClient):
    """测试更新设备"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 创建设备
    create_response = client.post("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_no": "TEST003",
        "device_name": "测试设备",
        "device_type": "采煤机",
        "organization_id": 1,
    })
    device_id = create_response.json()["id"]
    
    # 更新设备
    response = client.put(f"/api/devices/{device_id}", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_name": "更新后的设备",
    })
    assert response.status_code == 200
    data = response.json()
    assert data["device_name"] == "更新后的设备"


def test_delete_device(client: TestClient):
    """测试删除设备"""
    # 先登录获取token
    login_response = client.post("/api/auth/login", json={
        "username": "admin",
        "password": "123456",
    })
    token = login_response.json()["access_token"]
    
    # 创建设备
    create_response = client.post("/api/devices", headers={
        "Authorization": f"Bearer {token}",
    }, json={
        "device_no": "TEST004",
        "device_name": "测试设备",
        "device_type": "采煤机",
        "organization_id": 1,
    })
    device_id = create_response.json()["id"]
    
    # 删除设备
    response = client.delete(f"/api/devices/{device_id}", headers={
        "Authorization": f"Bearer {token}",
    })
    assert response.status_code == 200
