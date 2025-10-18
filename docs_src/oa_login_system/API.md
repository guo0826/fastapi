# API 文档

## 基本信息

- **API 版本**: 1.0.0
- **基础 URL**: `http://localhost:8000`
- **认证方式**: JWT Bearer Token

## 端点列表

### 1. 获取登录页面

获取企业OA系统的登录页面HTML。

**端点**: `GET /`

**请求参数**: 无

**响应**:
- **状态码**: 200 OK
- **Content-Type**: text/html
- **响应体**: HTML页面

**示例请求**:
```bash
curl http://localhost:8000/
```

---

### 2. 用户登录

验证用户凭据并返回JWT访问令牌。

**端点**: `POST /api/login`

**Content-Type**: `application/json`

**请求体**:
```json
{
  "username": "string",     // 用户名或邮箱 (必需, 最少1字符)
  "password": "string",     // 密码 (必需, 最少6字符)
  "remember_me": boolean    // 记住我 (可选, 默认false)
}
```

**成功响应**:
- **状态码**: 200 OK
- **响应体**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

**错误响应**:

1. **401 Unauthorized** - 用户名或密码错误
```json
{
  "detail": "Incorrect username or password"
}
```

2. **403 Forbidden** - 用户账户已禁用
```json
{
  "detail": "User account is disabled"
}
```

3. **422 Unprocessable Entity** - 数据验证失败
```json
{
  "detail": [
    {
      "loc": ["body", "password"],
      "msg": "ensure this value has at least 6 characters",
      "type": "value_error.any_str.min_length"
    }
  ]
}
```

4. **429 Too Many Requests** - 登录尝试次数过多
```json
{
  "detail": "Too many login attempts. Please try again later."
}
```

**示例请求**:

使用curl:
```bash
curl -X POST "http://localhost:8000/api/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@company.com",
    "password": "secret",
    "remember_me": false
  }'
```

使用Python requests:
```python
import requests

response = requests.post(
    "http://localhost:8000/api/login",
    json={
        "username": "admin@company.com",
        "password": "secret",
        "remember_me": False
    }
)

if response.status_code == 200:
    data = response.json()
    access_token = data["access_token"]
    print(f"Token: {access_token}")
```

使用JavaScript fetch:
```javascript
fetch('http://localhost:8000/api/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'admin@company.com',
    password: 'secret',
    remember_me: false
  })
})
.then(response => response.json())
.then(data => {
  console.log('Token:', data.access_token);
});
```

---

### 3. 获取当前用户信息

获取已认证用户的详细信息。

**端点**: `GET /api/me`

**认证**: 需要 Bearer Token

**请求头**:
```
Authorization: Bearer {access_token}
```

**成功响应**:
- **状态码**: 200 OK
- **响应体**:
```json
{
  "username": "admin",
  "email": "admin@company.com",
  "full_name": "Admin User",
  "disabled": false
}
```

**错误响应**:

1. **401 Unauthorized** - Token无效或已过期
```json
{
  "detail": "Could not validate credentials"
}
```

**示例请求**:

使用curl:
```bash
curl -X GET "http://localhost:8000/api/me" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

使用Python requests:
```python
import requests

token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

response = requests.get(
    "http://localhost:8000/api/me",
    headers={"Authorization": f"Bearer {token}"}
)

if response.status_code == 200:
    user = response.json()
    print(f"User: {user['full_name']}")
```

使用JavaScript fetch:
```javascript
const token = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...';

fetch('http://localhost:8000/api/me', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
})
.then(response => response.json())
.then(user => {
  console.log('User:', user);
});
```

---

### 4. 访问仪表板

访问用户仪表板页面（需要认证）。

**端点**: `GET /dashboard`

**认证**: 需要 Bearer Token

**请求头**:
```
Authorization: Bearer {access_token}
```

**成功响应**:
- **状态码**: 200 OK
- **Content-Type**: text/html
- **响应体**: 仪表板HTML页面

**错误响应**:

1. **401 Unauthorized** - Token无效或未提供
```json
{
  "detail": "Not authenticated"
}
```

**示例请求**:
```bash
curl -X GET "http://localhost:8000/dashboard" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## 数据模型

### LoginRequest

用户登录请求模型。

```json
{
  "username": "string",     // 最少1字符
  "password": "string",     // 最少6字符
  "remember_me": boolean    // 默认false
}
```

**字段说明**:
- `username`: 用户名或邮箱地址
- `password`: 用户密码
- `remember_me`: 是否记住登录状态（勾选后token有效期为30天）

### Token

认证令牌响应模型。

```json
{
  "access_token": "string",
  "token_type": "string",
  "expires_in": integer
}
```

**字段说明**:
- `access_token`: JWT访问令牌
- `token_type`: 令牌类型（固定为"bearer"）
- `expires_in`: 令牌过期时间（秒）

### User

用户信息模型。

```json
{
  "username": "string",
  "email": "string | null",
  "full_name": "string | null",
  "disabled": "boolean | null"
}
```

**字段说明**:
- `username`: 用户名
- `email`: 邮箱地址
- `full_name`: 用户全名
- `disabled`: 账户是否被禁用

---

## 认证流程

### 标准认证流程

1. **用户登录**
   ```
   POST /api/login
   {
     "username": "admin@company.com",
     "password": "secret",
     "remember_me": false
   }
   ```

2. **接收Token**
   ```
   {
     "access_token": "eyJ...",
     "token_type": "bearer",
     "expires_in": 1800
   }
   ```

3. **保存Token**
   ```javascript
   localStorage.setItem('access_token', token);
   ```

4. **使用Token访问受保护资源**
   ```
   GET /api/me
   Authorization: Bearer eyJ...
   ```

5. **Token过期**
   - 正常登录：30分钟后过期
   - 记住我：30天后过期
   - 过期后需要重新登录

### 前端实现示例

```javascript
class AuthService {
  constructor() {
    this.baseURL = 'http://localhost:8000';
  }

  async login(username, password, rememberMe = false) {
    const response = await fetch(`${this.baseURL}/api/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username,
        password,
        remember_me: rememberMe
      })
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail);
    }

    const data = await response.json();
    this.setToken(data.access_token);
    return data;
  }

  setToken(token) {
    localStorage.setItem('access_token', token);
  }

  getToken() {
    return localStorage.getItem('access_token');
  }

  removeToken() {
    localStorage.removeItem('access_token');
  }

  async getCurrentUser() {
    const token = this.getToken();
    if (!token) {
      throw new Error('No token found');
    }

    const response = await fetch(`${this.baseURL}/api/me`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    });

    if (!response.ok) {
      throw new Error('Failed to get user info');
    }

    return await response.json();
  }

  logout() {
    this.removeToken();
    window.location.href = '/';
  }
}

// 使用示例
const auth = new AuthService();

// 登录
auth.login('admin@company.com', 'secret', false)
  .then(data => {
    console.log('Login successful:', data);
  })
  .catch(error => {
    console.error('Login failed:', error);
  });

// 获取用户信息
auth.getCurrentUser()
  .then(user => {
    console.log('User:', user);
  })
  .catch(error => {
    console.error('Failed to get user:', error);
  });

// 登出
auth.logout();
```

---

## 错误码说明

| 状态码 | 说明 | 解决方案 |
|--------|------|---------|
| 200 | 成功 | - |
| 401 | 未授权 | 检查用户名和密码是否正确 |
| 403 | 禁止访问 | 用户账户已被禁用 |
| 422 | 数据验证失败 | 检查请求数据格式 |
| 429 | 请求过多 | 等待5分钟后重试 |
| 500 | 服务器错误 | 联系管理员 |

---

## 安全建议

### 1. HTTPS
生产环境必须使用HTTPS，避免token在传输过程中被截获。

```bash
uvicorn main:app --host 0.0.0.0 --port 443 \
  --ssl-keyfile=key.pem \
  --ssl-certfile=cert.pem
```

### 2. Token存储
- 推荐使用httpOnly cookie存储token
- 避免使用localStorage（容易受XSS攻击）

### 3. CORS配置
生产环境应该限制CORS白名单：

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 4. 密钥管理
- 使用环境变量存储SECRET_KEY
- 定期更换密钥
- 不要在代码中硬编码

---

## 测试

### 使用Postman测试

1. **创建登录请求**
   - Method: POST
   - URL: http://localhost:8000/api/login
   - Body: JSON
   ```json
   {
     "username": "admin@company.com",
     "password": "secret",
     "remember_me": false
   }
   ```

2. **保存返回的Token**
   - 复制response中的access_token

3. **测试受保护端点**
   - Method: GET
   - URL: http://localhost:8000/api/me
   - Headers:
     - Key: Authorization
     - Value: Bearer {your_token}

### 使用Pytest测试

运行单元测试：

```bash
cd docs_src/oa_login_system
pytest test_main.py -v
```

---

## 常见问题

### Q1: Token过期后怎么办？

A: Token过期后需要重新登录获取新token。未来版本将支持refresh token功能。

### Q2: 如何实现登出？

A: 前端删除保存的token即可：

```javascript
localStorage.removeItem('access_token');
window.location.href = '/';
```

### Q3: 如何修改token有效期？

A: 在main.py中修改ACCESS_TOKEN_EXPIRE_MINUTES常量。

### Q4: 支持多设备同时登录吗？

A: 支持。JWT是无状态的，同一用户可以在多个设备上获取不同的token。

### Q5: 如何添加新用户？

A: 当前使用fake_users_db。生产环境应该连接数据库并提供用户注册功能。

---

## 联系支持

如有问题或建议，请通过以下方式联系：

- GitHub Issues
- Email: support@example.com
- 文档: README.md
