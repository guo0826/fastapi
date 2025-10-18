# 企业OA系统登录页面 (Enterprise OA System Login Page)

这是一个使用 FastAPI 构建的完整企业办公自动化(OA)系统登录解决方案。

## 功能特性

### 前端功能
- ✅ 美观现代的登录界面设计
- ✅ 响应式布局，支持PC端和移动端
- ✅ 用户名/邮箱输入
- ✅ 密码输入（带显示/隐藏切换功能）
- ✅ "记住我"选项
- ✅ 客户端表单验证
- ✅ 实时错误提示
- ✅ 加载状态动画
- ✅ 优雅的动画效果

### 后端功能
- ✅ JWT 令牌生成和验证
- ✅ 密码加密验证（使用 bcrypt）
- ✅ 用户认证逻辑
- ✅ 登录频率限制（防止暴力破解）
- ✅ 会话管理
- ✅ 详细的错误消息
- ✅ RESTful API 设计

## 技术栈

- **后端框架**: FastAPI
- **模板引擎**: Jinja2
- **数据验证**: Pydantic
- **认证**: JWT (JSON Web Tokens)
- **密码哈希**: Passlib with bcrypt
- **前端**: HTML5, CSS3, Vanilla JavaScript

## 安装依赖

```bash
pip install fastapi
pip install "uvicorn[standard]"
pip install python-jose[cryptography]
pip install passlib[bcrypt]
pip install jinja2
pip install python-multipart
```

或者使用 requirements.txt:

```bash
pip install -r requirements.txt
```

## 运行应用

1. 导航到项目目录：
```bash
cd docs_src/oa_login_system
```

2. 运行 FastAPI 应用：
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

3. 在浏览器中访问：
```
http://localhost:8000
```

## API 端点

### 1. 获取登录页面
- **URL**: `/`
- **方法**: GET
- **描述**: 返回登录页面 HTML

### 2. 用户登录
- **URL**: `/api/login`
- **方法**: POST
- **请求体**:
```json
{
    "username": "admin@company.com",
    "password": "secret",
    "remember_me": false
}
```
- **成功响应** (200):
```json
{
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "token_type": "bearer",
    "expires_in": 1800
}
```
- **错误响应**:
  - 401: 用户名或密码错误
  - 403: 用户账户已禁用
  - 429: 登录尝试次数过多

### 3. 获取当前用户信息
- **URL**: `/api/me`
- **方法**: GET
- **认证**: Bearer Token
- **响应** (200):
```json
{
    "username": "admin",
    "email": "admin@company.com",
    "full_name": "Admin User",
    "disabled": false
}
```

### 4. 仪表板页面
- **URL**: `/dashboard`
- **方法**: GET
- **认证**: Bearer Token
- **描述**: 用户登录后的仪表板页面

## 测试账户

系统预配置了以下测试账户：

### 账户 1
- **邮箱**: admin@company.com
- **用户名**: admin
- **密码**: secret
- **状态**: 启用

### 账户 2
- **邮箱**: user@company.com
- **用户名**: user
- **密码**: secret
- **状态**: 启用

## 安全特性

### 1. 密码加密
- 使用 bcrypt 算法对密码进行哈希处理
- 密码不以明文形式存储

### 2. JWT 令牌
- 令牌包含过期时间
- 使用 HMAC-SHA256 算法签名
- 支持"记住我"功能（延长令牌有效期）

### 3. 登录频率限制
- 每个IP地址在5分钟内最多尝试5次登录
- 超过限制后返回 429 状态码
- 防止暴力破解攻击

### 4. 输入验证
- 客户端和服务端双重验证
- 防止 SQL 注入和 XSS 攻击
- 使用 Pydantic 模型验证

## 自定义配置

### 修改 JWT 密钥

在 `main.py` 中修改 `SECRET_KEY`：

```python
# 生成新的密钥
# openssl rand -hex 32
SECRET_KEY = "your-secret-key-here"
```

### 修改令牌过期时间

```python
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # 默认 30 分钟
```

### 修改登录限制

```python
MAX_LOGIN_ATTEMPTS = 5  # 最大尝试次数
RATE_LIMIT_WINDOW = 300  # 时间窗口（秒）
```

### 添加新用户

在 `fake_users_db` 字典中添加：

```python
fake_users_db["newuser@company.com"] = {
    "username": "newuser",
    "email": "newuser@company.com",
    "full_name": "New User",
    "hashed_password": pwd_context.hash("password"),
    "disabled": False,
}
```

## 生产部署建议

1. **使用环境变量**
   - 将 SECRET_KEY 移至环境变量
   - 使用 python-dotenv 管理配置

2. **数据库集成**
   - 替换 `fake_users_db` 为真实数据库
   - 使用 SQLAlchemy 或其他 ORM

3. **使用 Redis**
   - 替换内存登录限制为 Redis
   - 实现分布式速率限制

4. **HTTPS**
   - 生产环境必须使用 HTTPS
   - 配置 SSL 证书

5. **日志记录**
   - 添加详细的登录日志
   - 记录失败的登录尝试

6. **Session 存储**
   - 使用 Redis 或数据库存储 session
   - 实现 token 刷新机制

## 项目结构

```
oa_login_system/
├── main.py                 # FastAPI 应用主文件
├── templates/
│   └── login.html         # 登录页面模板
├── static/
│   ├── css/
│   │   └── login.css      # 样式文件
│   └── js/
│       └── login.js       # 客户端脚本
└── README.md              # 项目文档
```

## 浏览器支持

- Chrome (最新版本)
- Firefox (最新版本)
- Safari (最新版本)
- Edge (最新版本)
- 移动浏览器（iOS Safari, Chrome Mobile）

## 许可证

MIT License

## 贡献

欢迎提交问题和拉取请求！

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系。
