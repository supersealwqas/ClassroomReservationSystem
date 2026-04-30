async function renderTeacherDashboard() {
    setupNavBar();
    const app = document.getElementById('app');

    app.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2>审核预约</h2>
                <button class="btn btn-outline btn-sm" id="refresh-pending-btn">刷新</button>
            </div>
            <div class="table-container" id="pending-reservations">
                <div class="empty-state"><p>加载中...</p></div>
            </div>
        </div>

        <div class="card">
            <div class="card-header">
                <h2>所有预约</h2>
                <button class="btn btn-outline btn-sm" id="refresh-all-btn">刷新</button>
            </div>
            <div class="table-container" id="all-reservations">
                <div class="empty-state"><p>加载中...</p></div>
            </div>
        </div>
    `;

    document.getElementById('refresh-pending-btn').onclick = loadPendingReservations;
    document.getElementById('refresh-all-btn').onclick = loadAllReservationsForTeacher;

    loadPendingReservations();
    loadAllReservationsForTeacher();
}

async function loadPendingReservations() {
    const container = document.getElementById('pending-reservations');
    try {
        const data = await apiRequest('GET', '/reservations/?status=pending');
        if (data.reservations.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>暂无待审核的预约</p></div>';
            return;
        }
        container.innerHTML = `
            <table>
                <thead>
                    <tr>
                        <th>学生</th>
                        <th>机房</th>
                        <th>日期</th>
                        <th>时段</th>
                        <th>提交时间</th>
                        <th>操作</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.reservations.map(r => `
                        <tr>
                            <td>${r.student.name} (${r.student.username})</td>
                            <td>${r.lab.name}</td>
                            <td>${formatDate(r.reserve_date)}</td>
                            <td>${TIME_SLOT_MAP[r.time_slot] || r.time_slot}</td>
                            <td>${formatDateTime(r.created_at)}</td>
                            <td>
                                <button class="btn btn-success btn-sm" onclick="approveReservation(${r.id})">通过</button>
                                <button class="btn btn-danger btn-sm" onclick="rejectReservation(${r.id})">拒绝</button>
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

async function loadAllReservationsForTeacher() {
    const container = document.getElementById('all-reservations');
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
                        <th>学生</th>
                        <th>机房</th>
                        <th>日期</th>
                        <th>时段</th>
                        <th>状态</th>
                        <th>审核人</th>
                        <th>备注</th>
                        <th>提交时间</th>
                    </tr>
                </thead>
                <tbody>
                    ${data.reservations.map(r => `
                        <tr>
                            <td>${r.student.name} (${r.student.username})</td>
                            <td>${r.lab.name}</td>
                            <td>${formatDate(r.reserve_date)}</td>
                            <td>${TIME_SLOT_MAP[r.time_slot] || r.time_slot}</td>
                            <td>${statusBadge(r.status)}</td>
                            <td>${r.reviewer ? r.reviewer.name : '-'}</td>
                            <td>${r.review_comment || '-'}</td>
                            <td>${formatDateTime(r.created_at)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        container.innerHTML = `<div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    }
}

async function approveReservation(id) {
    const result = await inputDialog('审核通过', [
        { name: 'comment', label: '备注（可选）', placeholder: '输入审核备注' },
    ]);
    if (result === null) return;
    try {
        await apiRequest('PUT', `/reservations/${id}/approve`, { comment: result.comment || null });
        showToast('已通过', 'success');
        loadPendingReservations();
        loadAllReservationsForTeacher();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

async function rejectReservation(id) {
    const result = await inputDialog('审核拒绝', [
        { name: 'comment', label: '备注（可选）', placeholder: '输入拒绝原因' },
    ]);
    if (result === null) return;
    try {
        await apiRequest('PUT', `/reservations/${id}/reject`, { comment: result.comment || null });
        showToast('已拒绝', 'success');
        loadPendingReservations();
        loadAllReservationsForTeacher();
    } catch (err) {
        showToast(err.message, 'error');
    }
}
