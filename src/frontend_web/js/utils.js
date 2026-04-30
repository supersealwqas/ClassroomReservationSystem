const STATUS_MAP = {
    pending: { text: '待审核', class: 'badge-pending' },
    approved: { text: '已通过', class: 'badge-approved' },
    rejected: { text: '已拒绝', class: 'badge-rejected' },
    cancelled: { text: '已取消', class: 'badge-cancelled' },
};

const TIME_SLOT_MAP = { AM: '上午', PM: '下午' };

function showToast(message, type = 'info') {
    let container = document.querySelector('.toast-container');
    if (!container) {
        container = document.createElement('div');
        container.className = 'toast-container';
        document.body.appendChild(container);
    }

    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transition = 'opacity 0.3s';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    const d = new Date(dateStr);
    const days = ['日', '一', '二', '三', '四', '五', '六'];
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} 周${days[d.getDay()]}`;
}

function formatDateTime(dateStr) {
    if (!dateStr) return '-';
    const d = new Date(dateStr);
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`;
}

function statusBadge(status) {
    const info = STATUS_MAP[status] || { text: status, class: '' };
    return `<span class="badge ${info.class}">${info.text}</span>`;
}

function confirmDialog(message) {
    return new Promise((resolve) => {
        const overlay = document.createElement('div');
        overlay.className = 'modal-overlay';
        overlay.innerHTML = `
            <div class="modal">
                <h3>确认操作</h3>
                <p>${message}</p>
                <div class="modal-actions">
                    <button class="btn btn-outline" id="modal-cancel">取消</button>
                    <button class="btn btn-danger" id="modal-confirm">确认</button>
                </div>
            </div>
        `;
        document.body.appendChild(overlay);

        overlay.querySelector('#modal-cancel').onclick = () => {
            overlay.remove();
            resolve(false);
        };
        overlay.querySelector('#modal-confirm').onclick = () => {
            overlay.remove();
            resolve(true);
        };
    });
}

function inputDialog(title, fields) {
    return new Promise((resolve) => {
        const overlay = document.createElement('div');
        overlay.className = 'modal-overlay';

        let fieldsHtml = fields.map(f => {
            if (f.type === 'select') {
                const options = f.options.map(o => `<option value="${o.value}">${o.label}</option>`).join('');
                return `<div class="form-group"><label>${f.label}</label><select class="form-control" data-field="${f.name}">${options}</select></div>`;
            }
            const inputType = f.type || 'text';
            const valueAttr = f.value !== undefined ? `value="${String(f.value).replace(/"/g, '&quot;')}"` : '';
            return `<div class="form-group"><label>${f.label}</label><input type="${inputType}" class="form-control" data-field="${f.name}" placeholder="${f.placeholder || ''}" ${valueAttr} ${f.required ? 'required' : ''}></div>`;
        }).join('');

        overlay.innerHTML = `
            <div class="modal">
                <h3>${title}</h3>
                ${fieldsHtml}
                <div class="modal-actions">
                    <button class="btn btn-outline" id="modal-cancel">取消</button>
                    <button class="btn btn-primary" id="modal-submit">提交</button>
                </div>
            </div>
        `;
        document.body.appendChild(overlay);

        overlay.querySelector('#modal-cancel').onclick = () => {
            overlay.remove();
            resolve(null);
        };
        overlay.querySelector('#modal-submit').onclick = () => {
            const result = {};
            fields.forEach(f => {
                const el = overlay.querySelector(`[data-field="${f.name}"]`);
                result[f.name] = el.value;
            });
            overlay.remove();
            resolve(result);
        };
    });
}
