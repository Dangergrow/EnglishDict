let isRegister = false;

function toggleMode() {
    isRegister = !isRegister;
    document.getElementById('loginForm').style.display = isRegister ? 'none' : 'block';
    document.getElementById('registerForm').style.display = isRegister ? 'block' : 'none';
    hideError();
}

function showError(msg) {
    const el = document.getElementById('error');
    el.textContent = msg;
    el.classList.add('show');
}

function hideError() {
    document.getElementById('error').classList.remove('show');
}

async function doLogin() {
    hideError();
    const username = document.getElementById('loginUser').value.trim();
    const password = document.getElementById('loginPass').value.trim();
    if (!username || !password) { showError('Заполните все поля'); return; }
    try {
        const r = await fetch('/api/login', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        if (!r.ok) { const e = await r.json(); showError(e.detail); return; }
        localStorage.setItem('tutor_user', username);
        window.location.href = '/app';
    } catch (e) {
        showError('Ошибка соединения с сервером');
    }
}

async function doRegister() {
    hideError();
    const username = document.getElementById('regUser').value.trim();
    const password = document.getElementById('regPass').value.trim();
    if (!username || !password) { showError('Заполните все поля'); return; }
    if (password.length < 3) { showError('Пароль должен быть не менее 3 символов'); return; }
    try {
        const r = await fetch('/api/register', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({username, password})
        });
        if (!r.ok) { const e = await r.json(); showError(e.detail); return; }
        localStorage.setItem('tutor_user', username);
        window.location.href = '/app';
    } catch (e) {
        showError('Ошибка соединения с сервером');
    }
}

document.getElementById('loginPass').addEventListener('keydown', e => { if (e.key === 'Enter') doLogin(); });
document.getElementById('regPass').addEventListener('keydown', e => { if (e.key === 'Enter') doRegister(); });
