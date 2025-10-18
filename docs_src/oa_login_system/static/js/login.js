document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('loginForm');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const rememberMeCheckbox = document.getElementById('rememberMe');
    const loginButton = document.getElementById('loginButton');
    const togglePasswordButton = document.getElementById('togglePassword');
    const alertMessage = document.getElementById('alertMessage');
    const usernameError = document.getElementById('usernameError');
    const passwordError = document.getElementById('passwordError');

    let isSubmitting = false;

    function validateUsername(username) {
        if (!username || username.trim().length === 0) {
            return '用户名/邮箱不能为空';
        }
        return null;
    }

    function validatePassword(password) {
        if (!password || password.length === 0) {
            return '密码不能为空';
        }
        if (password.length < 6) {
            return '密码长度至少为6个字符';
        }
        return null;
    }

    function showError(element, message) {
        if (element && message) {
            element.textContent = message;
            element.style.display = 'block';
        }
    }

    function hideError(element) {
        if (element) {
            element.textContent = '';
            element.style.display = 'none';
        }
    }

    function showAlert(message, type = 'error') {
        alertMessage.textContent = message;
        alertMessage.className = `alert alert-${type}`;
        alertMessage.classList.remove('hidden');
        
        setTimeout(() => {
            alertMessage.classList.add('hidden');
        }, 5000);
    }

    function hideAlert() {
        alertMessage.classList.add('hidden');
    }

    function setLoading(loading) {
        isSubmitting = loading;
        const buttonText = loginButton.querySelector('.button-text');
        const spinner = loginButton.querySelector('.spinner');

        if (loading) {
            loginButton.disabled = true;
            buttonText.classList.add('hidden');
            spinner.classList.remove('hidden');
        } else {
            loginButton.disabled = false;
            buttonText.classList.remove('hidden');
            spinner.classList.add('hidden');
        }
    }

    togglePasswordButton.addEventListener('click', function() {
        const eyeIcon = this.querySelector('.eye-icon');
        const eyeOffIcon = this.querySelector('.eye-off-icon');
        
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            eyeIcon.classList.add('hidden');
            eyeOffIcon.classList.remove('hidden');
        } else {
            passwordInput.type = 'password';
            eyeIcon.classList.remove('hidden');
            eyeOffIcon.classList.add('hidden');
        }
    });

    usernameInput.addEventListener('input', function() {
        hideError(usernameError);
        hideAlert();
    });

    passwordInput.addEventListener('input', function() {
        hideError(passwordError);
        hideAlert();
    });

    usernameInput.addEventListener('blur', function() {
        const error = validateUsername(this.value);
        if (error) {
            showError(usernameError, error);
        }
    });

    passwordInput.addEventListener('blur', function() {
        const error = validatePassword(this.value);
        if (error) {
            showError(passwordError, error);
        }
    });

    loginForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        if (isSubmitting) {
            return;
        }

        hideAlert();
        hideError(usernameError);
        hideError(passwordError);

        const username = usernameInput.value.trim();
        const password = passwordInput.value;
        const rememberMe = rememberMeCheckbox.checked;

        const usernameValidationError = validateUsername(username);
        const passwordValidationError = validatePassword(password);

        let hasError = false;

        if (usernameValidationError) {
            showError(usernameError, usernameValidationError);
            hasError = true;
        }

        if (passwordValidationError) {
            showError(passwordError, passwordValidationError);
            hasError = true;
        }

        if (hasError) {
            return;
        }

        setLoading(true);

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

            const data = await response.json();

            if (response.ok) {
                localStorage.setItem('access_token', data.access_token);
                localStorage.setItem('token_type', data.token_type);
                
                showAlert('登录成功！正在跳转...', 'success');
                
                setTimeout(() => {
                    window.location.href = '/dashboard';
                }, 1000);
            } else {
                let errorMessage = '登录失败，请重试';
                
                if (response.status === 401) {
                    errorMessage = '用户名或密码错误';
                } else if (response.status === 403) {
                    errorMessage = '用户账户已被禁用';
                } else if (response.status === 429) {
                    errorMessage = '登录尝试次数过多，请稍后再试';
                } else if (data.detail) {
                    errorMessage = data.detail;
                }
                
                showAlert(errorMessage, 'error');
                setLoading(false);
            }
        } catch (error) {
            console.error('Login error:', error);
            showAlert('网络错误，请检查您的连接', 'error');
            setLoading(false);
        }
    });

    passwordInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            loginForm.dispatchEvent(new Event('submit'));
        }
    });
});
