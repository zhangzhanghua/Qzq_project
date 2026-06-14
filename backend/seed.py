"""初始化种子数据 - 组织、角色、超级管理员用户"""
import sys
sys.path.insert(0, "/app")

from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models import Base, Organization, Role, Permission, User
from app.core.database import sync_engine

# 创建所有表
Base.metadata.create_all(bind=sync_engine)

db = SessionLocal()
try:
    # 检查是否已有数据
    if db.query(User).first():
        print("数据库已有用户数据，跳过初始化")
        sys.exit(0)

    # 1. 创建组织
    org = Organization(
        name="晋北煤业",
        code="JBCO",
        level=1,
        description="晋北煤业集团",
        status=1,
    )
    db.add(org)
    db.flush()
    print(f"创建组织: {org.name} (ID={org.id})")

    # 创建子组织
    org_dept = Organization(
        name="机电科",
        code="JDK",
        parent_id=org.id,
        level=3,
        description="机电设备管理科",
        status=1,
    )
    db.add(org_dept)
    db.flush()
    print(f"创建组织: {org_dept.name} (ID={org_dept.id})")

    # 2. 创建权限
    permissions_data = [
        ("用户列表", "user:list", "用户管理"),
        ("创建用户", "user:create", "用户管理"),
        ("编辑用户", "user:update", "用户管理"),
        ("删除用户", "user:delete", "用户管理"),
        ("重置密码", "user:reset_password", "用户管理"),
        ("设备列表", "device:list", "设备管理"),
        ("创建设备", "device:create", "设备管理"),
        ("编辑设备", "device:update", "设备管理"),
        ("删除设备", "device:delete", "设备管理"),
        ("模板列表", "template:list", "模板管理"),
        ("创建模板", "template:create", "模板管理"),
        ("编辑模板", "template:update", "模板管理"),
        ("删除模板", "template:delete", "模板管理"),
        ("任务列表", "task:list", "任务管理"),
        ("创建任务", "task:create", "任务管理"),
        ("完成任务", "task:complete", "任务管理"),
        ("记录列表", "record:list", "记录管理"),
        ("创建记录", "record:create", "记录管理"),
        ("查看统计", "statistics:view", "数据统计"),
    ]
    perm_map = {}
    for name, code, module in permissions_data:
        perm = Permission(name=name, code=code, module=module)
        db.add(perm)
        db.flush()
        perm_map[code] = perm
        print(f"创建权限: {name} ({code})")

    # 3. 创建角色
    # 超级管理员 - 所有权限
    role_superadmin = Role(
        name="超级管理员",
        code="superadmin",
        level=1,
        description="系统最高管理者，拥有所有权限",
        status=1,
    )
    role_superadmin.permissions = list(perm_map.values())
    db.add(role_superadmin)
    db.flush()
    print(f"创建角色: {role_superadmin.name}")

    # 管理员
    role_admin = Role(
        name="管理员",
        code="admin",
        level=2,
        description="矿长/科室主任",
        status=1,
    )
    role_admin.permissions = [perm_map[c] for c in [
        "user:list", "device:list", "device:create", "device:update",
        "template:list", "template:create", "template:update",
        "task:list", "task:create",
        "record:list", "statistics:view",
    ]]
    db.add(role_admin)
    db.flush()
    print(f"创建角色: {role_admin.name}")

    # 队长
    role_leader = Role(
        name="队长",
        code="leader",
        level=3,
        description="队组负责人",
        status=1,
    )
    role_leader.permissions = [perm_map[c] for c in [
        "device:list", "device:update",
        "task:list", "task:complete",
        "record:list", "record:create",
    ]]
    db.add(role_leader)
    db.flush()
    print(f"创建角色: {role_leader.name}")

    # 维护人员
    role_maintainer = Role(
        name="维护人员",
        code="maintainer",
        level=4,
        description="设备维护人员",
        status=1,
    )
    role_maintainer.permissions = [perm_map[c] for c in [
        "device:list",
        "task:list", "task:complete",
        "record:list", "record:create",
    ]]
    db.add(role_maintainer)
    db.flush()
    print(f"创建角色: {role_maintainer.name}")

    # 4. 创建超级管理员用户
    admin_user = User(
        username="admin",
        password_hash=get_password_hash("admin123"),
        real_name="系统管理员",
        phone="13800138000",
        email="admin@jico.com",
        role_id=role_superadmin.id,
        organization_id=org.id,
        is_superadmin=True,
        status=1,
    )
    db.add(admin_user)
    print(f"创建用户: admin (密码: admin123)")

    db.commit()
    print("\n✅ 种子数据初始化完成!")
    print("   账号: admin")
    print("   密码: admin123")

except Exception as e:
    db.rollback()
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
finally:
    db.close()
