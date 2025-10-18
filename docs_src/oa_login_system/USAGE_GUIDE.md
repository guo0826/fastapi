# 企业OA系统登录页面 - 使用指南

## 快速开始

### 1. 安装依赖

确保您已经安装了 Python 3.8 或更高版本，然后安装所需的依赖包：

```bash
pip install fastapi uvicorn python-jose[cryptography] passlib[bcrypt] jinja2 python-multipart
```

### 2. 启动应用

在项目目录中运行：

```bash
cd docs_src/oa_login_system
uvicorn main:app --reload
```

应用将在 `http://127.0.0.1:8000` 启动。

### 3. 访问登录页面

在浏览器中打开 `http://127.0.0.1:8000`，您将看到美观的登录页面。

## 使用测试账户登录

系统预置了两个测试账户供您测试：

### 管理员账户
- **邮箱**: admin@company.com
- **用户名**: admin
- **密码**: secret

### 普通用户账户
- **邮箱**: user@company.com
- **用户名**: user
- **密码**: secret

您可以使用邮箱或用户名登录。

## 功能说明

### 1. 密码显示/隐藏

点击密码输入框右侧的眼睛图标，可以切换密码的显示和隐藏状态。

### 2. 记住我功能

勾选"记住我"复选框后：
- **不勾选**: JWT token 有效期为 30 分钟
- **勾选**: JWT token 有效期延长至 30 天

### 3. 表单验证

系统提供客户端和服务端双重验证：

#### 客户端验证
- 用户名/邮箱：不能为空
- 密码：不能为空，最少 6 个字符

#### 服务端验证
- 使用 Pydantic 模型验证数据格式
- 验证用户凭据是否正确
- 检查用户账户状态

### 4. 登录频率限制

为防止暴力破解，系统实施了登录频率限制：
- 每个 IP 地址 5 分钟内最多尝试 5 次登录
- 超过限制后需等待 5 分钟才能再次尝试

### 5. 错误提示

系统会显示详细的错误提示：
- 用户名或密码错误
- 账户被禁用
- 登录尝试次数过多
- 网络连接错误

## API 使用说明

### 登录 API

**端点**: `POST /api/login`

**请求示例**:
```bash
curl -X POST "http://127.0.0.1:8000/api/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin@company.com",
    "password": "secret",
    "remember_me": false
  }'
```

**成功响应**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 获取当前用户信息

**端点**: `GET /api/me`

**请求示例**:
```bash
curl -X GET "http://127.0.0.1:8000/api/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**响应示例**:
```json
{
  "username": "admin",
  "email": "admin@company.com",
  "full_name": "Admin User",
  "disabled": false
}
```

## 与前端集成

### JavaScript 示例

```javascript
async function login(username, password, rememberMe) {
  try {
    const response = await fetch('/api/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username: username,
        password: password,
        remember_me: rememberMe
      })
    });

    if (response.ok) {
      const data = await response.json();
      
      // 保存 token
      localStorage.setItem('access_token', data.access_token);
      localStorage.setItem('token_type', data.token_type);
      
      // 跳转到仪表板
      window.location.href = '/dashboard';
    } else {
      const error = await response.json();
      console.error('Login failed:', error.detail);
    }
  } catch (error) {
    console.error('Network error:', error);
  }
}

// 使用 token 访问受保护的端点
async function fetchProtectedResource() {
  const token = localStorage.getItem('access_token');
  const tokenType = localStorage.getItem('token_type');
  
  const response = await fetch('/api/me', {
    headers: {
      'Authorization': `${tokenType} ${token}`
    }
  });
  
  if (response.ok) {
    const data = await response.json();
    console.log('User data:', data);
  }
}
```

### React 示例

```jsx
import { useState } from 'react';

function LoginForm() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [rememberMe, setRememberMe] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    try {
      const response = await fetch('/api/login', {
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

      if (response.ok) {
        const data = await response.json();
        localStorage.setItem('access_token', data.access_token);
        // 跳转或更新状态
      }
    } catch (error) {
      console.error('Login error:', error);
    }
  };

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        placeholder="用户名"
      />
      <input
        type="password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        placeholder="密码"
      />
      <label>
        <input
          type="checkbox"
          checked={rememberMe}
          onChange={(e) => setRememberMe(e.target.checked)}
        />
        记住我
      </label>
      <button type="submit">登录</button>
    </form>
  );
}
```

## 自定义配置

### 修改公司Logo和标题

编辑 `templates/login.html` 文件：

```html
<h1 class="company-title">您的公司名称</h1>
<p class="company-subtitle">Your Company Tagline</p>
```

### 修改颜色主题

编辑 `static/css/login.css` 中的 CSS 变量：

```css
:root {
    --primary-color: #4f46e5;  /* 主色调 */
    --primary-hover: #4338ca;  /* 悬停颜色 */
    --secondary-color: #6366f1; /* 次要颜色 */
}
```

### 添加公司Logo图片

1. 将logo图片放在 `static/images/` 目录
2. 修改 `templates/login.html` 中的 logo 部分：

```html
<div class="logo-circle">
    <img src="/static/images/company-logo.png" alt="Company Logo">
</div>
```

## 安全建议

### 1. 更改默认密钥

在生产环境中，务必更改 `SECRET_KEY`：

```bash
# 生成新的安全密钥
openssl rand -hex 32
```

将生成的密钥替换 `main.py` 中的 `SECRET_KEY`。

### 2. 使用环境变量

不要在代码中硬编码敏感信息：

```python
import os

SECRET_KEY = os.getenv("SECRET_KEY")
```

### 3. 启用 HTTPS

在生产环境中，必须使用 HTTPS：

```bash
uvicorn main:app --host 0.0.0.0 --port 443 --ssl-keyfile key.pem --ssl-certfile cert.pem
```

### 4. 使用真实数据库

替换 `fake_users_db` 为真实的数据库系统（PostgreSQL, MySQL 等）。

### 5. 实现Token刷新

实现 refresh token 机制，避免长期有效的 access token。

## 故障排除

### 问题 1: 导入错误

**错误**: `ModuleNotFoundError: No module named 'fastapi'`

**解决方案**: 安装缺失的依赖
```bash
pip install fastapi uvicorn
```

### 问题 2: 模板未找到

**错误**: `jinja2.exceptions.TemplateNotFound: login.html`

**解决方案**: 确保从正确的目录运行应用
```bash
cd docs_src/oa_login_system
uvicorn main:app --reload
```

### 问题 3: 静态文件404

**错误**: CSS/JS 文件返回 404

**解决方案**: 确保 `static` 目录存在且包含相应文件。

### 问题 4: CORS 错误

**错误**: `Access to fetch has been blocked by CORS policy`

**解决方案**: 添加 CORS 中间件
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 性能优化

### 1. 使用 Redis 缓存

将用户会话和速率限制数据存储在 Redis 中：

```python
import redis

redis_client = redis.Redis(host='localhost', port=6379, db=0)
```

### 2. 启用 Gzip 压缩

```python
from fastapi.middleware.gzip import GZipMiddleware

app.add_middleware(GZipMiddleware, minimum_size=1000)
```

### 3. 使用连接池

对于数据库连接，使用连接池提高性能。

## 扩展功能建议

1. **双因素认证 (2FA)**
   - 集成 Google Authenticator
   - 短信验证码

2. **社交登录**
   - Google OAuth2
   - Microsoft Azure AD
   - GitHub

3. **密码重置**
   - 邮件验证
   - 安全问题

4. **用户注册**
   - 邮箱验证
   - 图形验证码

5. **审计日志**
   - 登录历史
   - IP 地址追踪
   - 设备信息

## 技术支持

如有问题，请查看：
- [FastAPI 官方文档](https://fastapi.tiangolo.com/)
- [GitHub Issues](https://github.com/tiangolo/fastapi/issues)

## 贡献

欢迎提交 Pull Request 改进此系统！
