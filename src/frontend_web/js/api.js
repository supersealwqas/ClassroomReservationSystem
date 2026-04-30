const API_BASE = '/api';

async function apiRequest(method, path, body = null) {
    const headers = { 'Content-Type': 'application/json' };
    const token = localStorage.getItem('token');
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    const opts = { method, headers };
    if (body !== null) {
        opts.body = JSON.stringify(body);
    }

    const res = await fetch(`${API_BASE}${path}`, opts);

    if (res.status === 401) {
        logout();
        throw new Error('登录已过期，请重新登录');
    }

    if (res.status === 204) {
        return null;
    }

    if (!res.ok) {
        let detail = '请求失败';
        try {
            const err = await res.json();
            detail = err.detail || detail;
        } catch {}
        throw new Error(detail);
    }

    return res.json();
}
