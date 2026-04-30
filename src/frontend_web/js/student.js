async function renderStudentDashboard() {
    setupNavBar();
    const app = document.getElementById('app');

    app.innerHTML = `
        <div class="card">
            <div class="card-header">
                <h2>申请预约</h2>
            </div>
            <form id="reserve-form" class="form-inline">
                <div class="form-group">
                    <label>选择机房</label>
                    <select class="form-control" id="reserve-lab" style="min-width:150px"></select>
                </div>
                <div class="form-group">
                    <label>预约日期</label>
                    <input type="date" class="form-control" id="reserve-date">
                </div>
                <div class="form-group">
                    <label>时段</label>
                    <div class="radio-group">
                        <label><input type="radio" name="time-slot" value="AM" checked> 上午</label>
                        <label><input type="radio" name="time-slot" value="PM"> 下午</label>
                    </div>
                </div>
                <button type="submit" class="btn btn-primary" id="reserve-btn">提交预约</button>
            </form>
        </div>

        <div class="card">
            <div class="card-header">
                <h2>我的预约</h2>
                <button class="btn btn-outline btn-sm" id="refresh-btn">刷新</button>
            </div>
            <div class="table-container" id="my-reservations">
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

    // Setup date picker
    const dateInput = document.getElementById('reserve-date');
    const today = new Date();
    const maxDate = new Date(today);
    maxDate.setDate(maxDate.getDate() + 7);

    const todayStr = today.toISOString().split('T')[0];
    const maxStr = maxDate.toISOString().split('T')[0];
    dateInput.min = todayStr;
    dateInput.max = maxStr;
    dateInput.value = todayStr;

    // Load labs
    try {
        const labs = await apiRequest('GET', '/labs/');
        const select = document.getElementById('reserve-lab');
        select.innerHTML = labs.map(l => `<option value="${l.id}">${l.name} (容量${l.capacity}人)</option>`).join('');
    } catch (err) {
        showToast('加载机房失败: ' + err.message, 'error');
    }

    // Submit reservation
    document.getElementById('reserve-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const labId = parseInt(document.getElementById('reserve-lab').value);
        const reserveDate = document.getElementById('reserve-date').value;
        const timeSlot = document.querySelector('input[name="time-slot"]:checked').value;

        if (!reserveDate) {
            showToast('请选择日期', 'error');
            return;
        }

        // Validate weekday
        const d = new Date(reserveDate);
        if (d.getDay() === 0 || d.getDay() === 6) {
            showToast('只能预约周一至周五', 'error');
            return;
        }

        const btn = document.getElementById('reserve-btn');
        btn.disabled = true;

        try {
            await apiRequest('POST', '/reservations/', {
                lab_id: labId,
                reserve_date: reserveDate,
                time_slot: timeSlot,
            });
            showToast('预约提交成功，等待审核', 'success');
            loadMyReservations();
            loadAllReservations();
        } catch (err) {
            showToast(err.message, 'error');
        } finally {
            btn.disabled = false;
        }
    });

    document.getElementById('refresh-btn').onclick = loadMyReservations;
    document.getElementById('refresh-all-btn').onclick = loadAllReservations;

    loadMyReservations();
    loadAllReservations();
}

async function loadMyReservations() {
    const container = document.getElementById('my-reservations');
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
                            <td>${r.lab.name}</td>
                            <td>${formatDate(r.reserve_date)}</td>
                            <td>${TIME_SLOT_MAP[r.time_slot] || r.time_slot}</td>
                            <td>${statusBadge(r.status)}</td>
                            <td>${r.reviewer ? r.reviewer.name : '-'}</td>
                            <td>${r.review_comment || '-'}</td>
                            <td>${formatDateTime(r.created_at)}</td>
                            <td>
                                ${r.status === 'pending' ? `<button class="btn btn-danger btn-sm" onclick="cancelMyReservation(${r.id})">取消</button>` : ''}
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

async function loadAllReservations() {
    const container = document.getElementById('all-reservations');
    try {
        const data = await apiRequest('GET', '/reservations/?status=approved');
        if (data.reservations.length === 0) {
            container.innerHTML = '<div class="empty-state"><p>暂无已通过的预约</p></div>';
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
                    </tr>
                </thead>
                <tbody>
                    ${data.reservations.map(r => `
                        <tr>
                            <td>${r.student.name}</td>
                            <td>${r.lab.name}</td>
                            <td>${formatDate(r.reserve_date)}</td>
                            <td>${TIME_SLOT_MAP[r.time_slot] || r.time_slot}</td>
                            <td>${statusBadge(r.status)}</td>
                        </tr>
                    `).join('')}
                </tbody>
            </table>
        `;
    } catch (err) {
        container.innerHTML = `<div class="empty-state"><p>加载失败: ${err.message}</p></div>`;
    }
}

async function cancelMyReservation(id) {
    const ok = await confirmDialog('确定要取消这个预约吗？');
    if (!ok) return;
    try {
        await apiRequest('PUT', `/reservations/${id}/cancel`);
        showToast('预约已取消', 'success');
        loadMyReservations();
        loadAllReservations();
    } catch (err) {
        showToast(err.message, 'error');
    }
}
