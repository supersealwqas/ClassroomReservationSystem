function isLoggedIn() {
    const token = localStorage.getItem('token');
    if (!token) return false;
    try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        return payload.exp * 1000 > Date.now();
    } catch {
        return false;
    }
}

function getCurrentUser() {
    return {
        token: localStorage.getItem('token'),
        role: localStorage.getItem('role'),
        name: localStorage.getItem('name'),
        userId: parseInt(localStorage.getItem('userId')),
    };
}

async function login(username, password) {
    const data = await apiRequest('POST', '/auth/login', { username, password });
    localStorage.setItem('token', data.access_token);
    localStorage.setItem('role', data.role);
    localStorage.setItem('name', data.name);
    localStorage.setItem('userId', data.user_id);
    return data;
}

function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    localStorage.removeItem('name');
    localStorage.removeItem('userId');
    route();
}

function renderLoginPage() {
    const app = document.getElementById('app');
    const navBar = document.getElementById('nav-bar');
    if (navBar) navBar.style.display = 'none';

    app.innerHTML = `
        <div class="login-container">
            <div class="card">
                <h2>机房预约系统</h2>
                <form id="login-form">
                    <div class="form-group">
                        <label>登录身份</label>
                        <select class="form-control" id="login-role">
                            <option value="student">学生</option>
                            <option value="teacher">教师</option>
                            <option value="admin">管理员</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>用户名</label>
                        <input type="text" class="form-control" id="login-username" placeholder="学号/职工号/管理员账号" required>
                    </div>
                    <div class="form-group">
                        <label>密码</label>
                        <input type="password" class="form-control" id="login-password" placeholder="请输入密码" required>
                    </div>
                    <button type="submit" class="btn btn-primary" id="login-btn">登录</button>
                </form>
            </div>
        </div>
    `;

    // Dynamic placeholder based on selected role
    document.getElementById('login-role').addEventListener('change', function() {
        const placeholders = { student: '请输入学号', teacher: '请输入职工号', admin: '请输入管理员账号' };
        document.getElementById('login-username').placeholder = placeholders[this.value] || '请输入用户名';
    });

    document.getElementById('login-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = document.getElementById('login-btn');
        const role = document.getElementById('login-role').value;
        const username = document.getElementById('login-username').value.trim();
        const password = document.getElementById('login-password').value;

        if (!username || !password) {
            showToast('请输入用户名和密码', 'error');
            return;
        }

        btn.disabled = true;
        btn.textContent = '登录中...';

        try {
            const data = await login(username, password);
            if (data.role !== role) {
                const roleNames = { student: '学生', teacher: '教师', admin: '管理员' };
                showToast(`您的账号身份是"${roleNames[data.role]}"，请重新选择登录身份`, 'error');
                logout();
                btn.disabled = false;
                btn.textContent = '登录';
                return;
            }
            showToast('登录成功', 'success');
            route();
        } catch (err) {
            showToast(err.message, 'error');
            btn.disabled = false;
            btn.textContent = '登录';
        }
    });
}

function setupNavBar() {
    const navBar = document.getElementById('nav-bar');
    const user = getCurrentUser();
    const roleNames = { student: '学生', teacher: '教师', admin: '管理员' };

    navBar.style.display = 'flex';
    document.getElementById('user-info').textContent = `${user.name} (${roleNames[user.role] || user.role})`;

    document.getElementById('btn-logout').onclick = () => {
        logout();
    };
}
