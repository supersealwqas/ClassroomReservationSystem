async function renderAdminDashboard() {
    setupNavBar();
    const app = document.getElementById('app');

    app.innerHTML = `
        <div class="card">
            <div class="tabs">
                <button class="tab active" data-tab="users">账号管理</button>
                <button class="tab" data-tab="labs">机房信息</button>
                <button class="tab" data-tab="reservations">预约管理</button>
            </div>

            <div class="tab-content active" id="tab-users">
                <div class="card-header">
                    <h2>账号列表</h2>
                    <div>
                        <select class="form-control" id="user-role-filter" style="display:inline-block;width:auto;margin-right:8px">
                            <option value="">全部</option>
                            <option value="student">学生</option>
                            <option value="teacher">教师</option>
                            <option value="admin">管理员</option>
                        </select>
                        <button class="btn btn-primary btn-sm" id="add-user-btn">添加账号</button>
                    </div>
                </div>
                <div class="table-container" id="users-table">
                    <div class="empty-state"><p>加载中...</p></div>
                </div>
            </div>

            <div class="tab-content" id="tab-labs">
                <div class="card-header">
                    <h2>机房信息</h2>
                    <button class="btn btn-outline btn-sm" id="refresh-labs-btn">刷新</button>
                </div>
                <div class="table-container" id="labs-table">
                    <div class="empty-state"><p>加载中...</p></div>
                </div>
            </div>

            <div class="tab-content" id="tab-reservations">
                <div class="card-header">
                    <h2>预约记录</h2>
                    <div>
                        <button class="btn btn-outline btn-sm" id="refresh-reservations-btn" style="margin-right:8px">刷新</button>
                        <button class="btn btn-danger btn-sm" id="clear-reservations-btn">清空所有预约</button>
                    </div>
                </div>
                <div class="table-container" id="reservations-table">
                    <div class="empty-state"><p>加载中...</p></div>
                </div>
            </div>
        </div>
    `;

    // Tab switching
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`tab-${tab.dataset.tab}`).classList.add('active');
        });
    });

    // User management
    document.getElementById('add-user-btn').onclick = showAddUserDialog;
    document.getElementById('user-role-filter').onchange = loadUsers;

    // Lab management
    document.getElementById('refresh-labs-btn').onclick = loadLabs;

    // Reservations
    document.getElementById('refresh-reservations-btn').onclick = loadAllReservationsForAdmin;
    document.getElementById('clear-reservations-btn').onclick = clearAllReservations;

    loadUsers();
    loadLabs();
    loadAllReservationsForAdmin();
}

async function loadUsers() {
    const container = document.getElementById('users-table');
    const roleFilter = document.getElementById('user-role-filter').value;
    try {
        const params = roleFilter ? `?role=${roleFilter}` : '';
        const data = await apiRequest('GET', `/users/${params}`);
        if (data.users.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>暂无账号</p></div>';
            return;
        }
        const roleNames = { student: '学生', teacher: '教师', admin: '管理员' };
        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>用户名</th>
                        <th>姓名</th>
                        <th>密码</th>
                        <th>角色</th>
                        <th>创建时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.users.map(u => `
                        <tr>
                            <td>${u.id}</td>
                            <td>${u.username}</td>
                            <td>${u.name}</td>
                            <td>${u.password}</td>
                            <td>${roleNames[u.role] || u.role}</td>
                            <td>${formatDateTime(u.created_at)}</td>
                            <td>
                                <button class="btn btn-danger btn-sm" onclick="deleteUser(${u.id}, '${u.name}')">删除</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        container.innerHTML = `<div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    }
}

async function showAddUserDialog() {
    const result = await inputDialog('添加账号', [
        { name: 'username', label: '用户名（学号/职工号）', placeholder: '输入用户名', required: true },
        { name: 'password', label: '密码', placeholder: '输入密码', type: 'password', required: true },
        { name: 'role', label: '角色', type: 'select', options: [
            { value: 'student', label: '学生' },
            { value: 'teacher', label: '教师' },
            { value: 'admin', label: '管理员' },
        ]},
        { name: 'name', label: '姓名', placeholder: '输入姓名', required: true },
    ]);
    if (!result) return;

    try {
        await apiRequest('POST', '/users/', {
            username: result.username,
            password: result.password,
            role: result.role,
            name: result.name,
        });
        showToast('账号创建成功', 'success');
        loadUsers();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function deleteUser(id, name) {
    const ok = await confirmDialog(`确定要删除账号"${name}"吗？`);
    if (!ok) return;
    try {
        await apiRequest('DELETE', `/users/${id}`);
        showToast('账号已删除', 'success');
        loadUsers();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function loadLabs() {
    const container = document.getElementById('labs-table');
    try {
        const labs = await apiRequest('GET', '/labs/');
        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>名称</th>
                        <th>容量</th>
                        <th>说明</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${labs.map(l => `
                        <tr>
                            <td>${l.id}</td>
                            <td>${l.name}</td>
                            <td>${l.capacity}人</td>
                            <td>${l.description || '-'}</td>
                            <td>
                                <button class="btn btn-primary btn-sm" onclick="editLab(${l.id}, '${l.name}', ${l.capacity}, '${(l.description || '').replace(/'/g, "\\'")}')">编辑</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        container.innerHTML = `<div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    }
}

async function editLab(labId, labName, currentCapacity, currentDesc) {
    const result = await inputDialog(`编辑 ${labName}`, [
        { name: 'capacity', label: '容量（人数）', placeholder: String(currentCapacity), type: 'number', required: true },
        { name: 'description', label: '说明', placeholder: '输入说明', value: currentDesc },
    ]);
    if (!result) return;

    const capacity = parseInt(result.capacity);
    if (isNaN(capacity) || capacity < 1) {
        showToast('容量必须是大于0的整数', 'error');
        return;
    }

    try {
        await apiRequest('PUT', `/labs/${labId}`, { capacity, description: result.description || null });
        showToast(`${labName} 已更新`, 'success');
        loadLabs();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function loadAllReservationsForAdmin() {
    const container = document.getElementById('reservations-table');
    try {
        const data = await apiRequest('GET', '/reservations/');
        if (data.reservations.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>暂无预约记录</p></div>';
            return;
        }
        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>学生</th>
                        <th>机房</th>
                        <th>日期</th>
                        <th>时段</th>
                        <th>状态</th>
                        <th>审核人</th>
                        <th>备注</th>
                        <th>提交时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.reservations.map(r => `
                        <tr>
                            <td>${r.id}</td>
                            <td>${r.student.name} (${r.student.username})</td>
                            <td>${r.lab.name}</td>
                            <td>${formatDate(r.reserve_date)}</td>
                            <td>${TIME_SLOT_MAP[r.time_slot] || r.time_slot}</td>
                            <td>${statusBadge(r.status)}</td>
                            <td>${r.reviewer ? r.reviewer.name : '-'}</td>
                            <td>${r.review_comment || '-'}</td>
                            <td>${formatDateTime(r.created_at)}</td>
                            <td>
                                <button class="btn btn-danger btn-sm" onclick="deleteSingleReservation(${r.id})">删除</button>
                            </td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        container.innerHTML = `<div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    }
}

async function deleteSingleReservation(id) {
    const ok = await confirmDialog(`确定要删除预约记录 #${id} 吗？`);
    if (!ok) return;
    try {
        await apiRequest('DELETE', `/reservations/${id}`);
        showToast('预约记录已删除', 'success');
        loadAllReservationsForAdmin();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function clearAllReservations() {
    const ok = await confirmDialog('确定要清空所有预约记录吗？此操作不可恢复！');
    if (!ok) return;
    try {
        await apiRequest('DELETE', '/reservations/all');
        showToast('所有预约已清空', 'success');
        loadAllReservationsForAdmin();
    } catch (err) {
        showToast(err.message, 'error');
    }
}
