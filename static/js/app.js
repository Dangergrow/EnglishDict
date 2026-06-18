const username = localStorage.getItem('tutor_user');
if (!username) { window.location.href = '/'; }

let ws = null;
let wsFree = null;
let currentScenario = 'smalltalk';
let currentLevel = 'B1 (Intermediate)';
let isRecording = false;
let recognition = null;
let settings = {};
let settingsLoaded = false;
let currentAudio = null;
let chatMode = 'tutor';
let switchingMode = false;
let tutorMessages = [];
let freeMessages = [];

document.getElementById('currentUser').textContent = username;
document.getElementById('welcomeName').textContent = username;

// ── WebSocket ──

function connectWS() {
    if (ws) { ws.onclose = null; try { ws.close(); } catch (e) {} }
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:';
    ws = new WebSocket(`${protocol}//${location.host}/ws/chat`);

    ws.onopen = () => {
        ws.send(JSON.stringify({ type: 'init', username, scenario: currentScenario, level: currentLevel, mode: chatMode }));
    };

    ws.onmessage = (event) => {
        const msg = JSON.parse(event.data);
        if (msg.type === 'message') {
            removeTyping();
            appendMessage(msg.role, msg.content);
            if (msg.role === 'assistant' && chatMode === 'tutor' && settings.auto_speak !== false && settings.tts_enabled !== false) {
                speak(msg.content);
            }
        } else if (msg.type === 'settings') {
            applySettings(msg.settings);
        } else if (msg.type === 'ready') {
            document.getElementById('sendBtn').disabled = false;
            welcomeOff();
            restoreModeMessages();
        } else if (msg.type === 'scenario_changed') {
            addSysMsg(`📌 ${msg.name}`);
        } else if (msg.type === 'level_changed') {
            addSysMsg(`📊 Уровень: ${msg.level}`);
        } else if (msg.type === 'history_cleared') {
            document.getElementById('chatMessages').innerHTML = '<div class="sys-msg">Диалог очищен</div>';
        } else if (msg.type === 'history') {
            document.getElementById('chatMessages').innerHTML = '';
            msg.messages.forEach(m => appendMessage(m.role, m.content, false));
            welcomeOff();
        }
    };

    ws.onclose = () => { if (!switchingMode) setTimeout(connectWS, 2000); };
}

async function switchMode(mode) {
    switchingMode = true;
    // Save current messages
    const currentMsgs = [];
    document.querySelectorAll('.msg').forEach(el => {
        currentMsgs.push({role: el.classList.contains('user') ? 'user' : 'assistant', content: el.querySelector('.msg-text')?.textContent || ''});
    });
    if (chatMode === 'tutor') tutorMessages = currentMsgs; else freeMessages = currentMsgs;

    chatMode = mode;
    document.getElementById('sendBtn').disabled = true;
    document.querySelectorAll('#modeTutor, #modeFree').forEach(b => b.classList.remove('active'));
    document.getElementById(mode === 'tutor' ? 'modeTutor' : 'modeFree').classList.add('active');
    document.querySelectorAll('#levelSelect, #scenarioList').forEach(el => {
        el.closest('.sidebar-section').style.display = mode === 'tutor' ? '' : 'none';
    });
    connectWS();
    setTimeout(() => { switchingMode = false; }, 500);
}

function restoreModeMessages() {
    const msgs = chatMode === 'tutor' ? tutorMessages : freeMessages;
    if (msgs.length > 0) {
        document.getElementById('chatMessages').innerHTML = '';
        msgs.forEach(m => appendMessage(m.role, m.content, false));
    }
}

function welcomeOff() {
    const wb = document.querySelector('.welcome-block');
    if (wb) wb.style.display = 'none';
}

// ── Messages ──

function appendMessage(role, content, scroll = true) {
    const container = document.getElementById('chatMessages');
    welcomeOff();
    const div = document.createElement('div');
    div.className = `msg ${role}`;
    div.innerHTML = `<span class="msg-text">${escapeHTML(content)}</span>` +
        (role === 'assistant'
            ? `<span class="msg-actions"><button class="btn-speak" onclick="speak('${escapeAttr(content)}')" title="Озвучить">🔊</button></span>`
            : '');
    container.appendChild(div);
    if (scroll) container.scrollTop = container.scrollHeight;
    // Store in mode array
    const arr = chatMode === 'tutor' ? tutorMessages : freeMessages;
    arr.push({role, content});
}

function addSysMsg(text) {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'sys-msg';
    div.textContent = text;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
    setTimeout(() => { div.style.opacity = '0'; div.style.transition = 'opacity 0.5s'; setTimeout(() => div.remove(), 500); }, 4000);
}

function showTyping() {
    const container = document.getElementById('chatMessages');
    const div = document.createElement('div');
    div.className = 'typing';
    div.id = 'typingIndicator';
    div.innerHTML = '<span></span><span></span><span></span>';
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function removeTyping() {
    const el = document.getElementById('typingIndicator');
    if (el) el.remove();
}

// ── Chat ──

function sendMessage() {
    const input = document.getElementById('chatInput');
    const content = input.value.trim();
    if (!content) return;
    appendMessage('user', content);
    showTyping();
    input.value = '';
    input.style.height = 'auto';
    document.getElementById('sendBtn').disabled = true;
    ws.send(JSON.stringify({ type: 'chat', content }));
}

function handleKey(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
    setTimeout(() => {
        const ta = document.getElementById('chatInput');
        ta.style.height = 'auto';
        ta.style.height = Math.min(ta.scrollHeight, 120) + 'px';
    }, 0);
}

function changeScenario(id) {
    currentScenario = id;
    document.querySelectorAll('.scenario-item').forEach(b => b.classList.remove('active'));
    document.getElementById(`sc-${id}`).classList.add('active');
    ws.send(JSON.stringify({ type: 'change_scenario', scenario: id }));
}

function changeLevel() {
    currentLevel = document.getElementById('levelSelect').value;
    ws.send(JSON.stringify({ type: 'change_level', level: currentLevel }));
}

function clearHistory() {
    if (!confirm('Очистить диалог?')) return;
    ws.send(JSON.stringify({ type: 'clear_history' }));
}

function logout() {
    localStorage.removeItem('tutor_user');
    window.location.href = '/';
}

// ── TTS ──

async function speak(text) {
    if (settings.tts_enabled === false) return;
    if (/[а-яё]/i.test(text)) return;
    if (currentAudio) { currentAudio.pause(); currentAudio = null; }
    try {
        const body = { text };
        if (settings.tts_voice) body.voice = settings.tts_voice;
        if (settings.tts_speed) body.speed = settings.tts_speed;
        if (settings.tts_engine) body.engine = settings.tts_engine;
        const r = await fetch('/api/tts', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });
        if (!r.ok) return;
        const blob = await r.blob();
        currentAudio = new Audio(URL.createObjectURL(blob));
        currentAudio.play().catch(function(){});
    } catch (e) {}
}

// ── Voice ──

function toggleMic() { isRecording ? stopRecording() : startRecording(); }

function startRecording() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) { alert('Голосовой ввод не поддерживается. Используйте Chrome.'); return; }
    recognition = new SR();
    recognition.lang = 'en-GB';
    recognition.interimResults = false;
    recognition.continuous = false;
    recognition.onresult = (e) => { document.getElementById('chatInput').value = e.results[0][0].transcript; stopRecording(); };
    recognition.onerror = () => stopRecording();
    recognition.onend = () => stopRecording();
    recognition.start();
    document.getElementById('micBtn').classList.add('recording');
    isRecording = true;
}

function stopRecording() {
    if (recognition) { try { recognition.stop(); } catch (e) {}; recognition = null; }
    document.getElementById('micBtn').classList.remove('recording');
    isRecording = false;
}

// ── Settings ──

async function applySettings(st) {
    settings = st;
    if (!settingsLoaded) {
        settingsLoaded = true;
        populateSettingsForm();
    }
}

function populateSettingsForm() {
    document.getElementById('setTtsEnabled').checked = settings.tts_enabled !== false;
    document.getElementById('setAutoSpeak').checked = settings.auto_speak !== false;
    document.getElementById('setAllowRussian').checked = settings.allow_russian !== false;
    document.getElementById('setVoice').value = settings.tts_voice || 'bf_emma';
    document.getElementById('setSpeed').value = settings.tts_speed || 1.0;
    document.getElementById('speedLabel').textContent = (settings.tts_speed || 1.0).toFixed(1);
    document.getElementById('setEngineTTS').value = settings.tts_engine || 'kokoro';
    document.getElementById('setSystemPrompt').value = settings.system_prompt || '';
    document.getElementById('setRussianAllowed').value = settings.russian_rule_allowed || '';
    document.getElementById('setRussianForbidden').value = settings.russian_rule_forbidden || '';
}

async function onSettingChange() {
    const data = {
        tts_enabled: document.getElementById('setTtsEnabled').checked,
        auto_speak: document.getElementById('setAutoSpeak').checked,
        allow_russian: document.getElementById('setAllowRussian').checked,
        tts_voice: document.getElementById('setVoice').value,
        tts_speed: parseFloat(document.getElementById('setSpeed').value),
        tts_engine: document.getElementById('setEngineTTS').value,
        engine: document.getElementById('setEngineTTS').value,
        model: document.getElementById('setModel').value,
        free_chat_model: document.getElementById('setFreeChatModel').value,
        system_prompt: document.getElementById('setSystemPrompt').value,
        russian_rule_allowed: document.getElementById('setRussianAllowed').value,
        russian_rule_forbidden: document.getElementById('setRussianForbidden').value,
    };
    Object.assign(settings, data);
    try {
        const r = await fetch(`/api/settings/${username}`, {
            method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
        });
        if (r.ok) {
            document.getElementById('settingsStatus').textContent = '✓ Сохранено';
            setTimeout(() => { document.getElementById('settingsStatus').textContent = ''; }, 1500);
        }
    } catch (e) {}
}

function onSpeedChange() {
    document.getElementById('speedLabel').textContent = parseFloat(document.getElementById('setSpeed').value).toFixed(1);
}

async function resetSettings() {
    if (!confirm('Сбросить все настройки на значения по умолчанию?')) return;
    const r = await fetch(`/api/settings/${username}/reset`, { method: 'POST' });
    if (r.ok) {
        const data = await r.json();
        applySettings(data.settings);
        populateSettingsForm();
    }
}

async function openSettings() {
    document.getElementById('settingsOverlay').classList.add('open');
    await scanModels();
}

async function scanModels() {
    try {
        const r = await fetch('/api/models');
        const models = await r.json();
        ['setModel', 'setFreeChatModel'].forEach(selId => {
            const sel = document.getElementById(selId);
            const current = selId === 'setModel' ? (settings.model || 'qwen2.5:14b') : (settings.free_chat_model || 'qwen2.5:14b');
            sel.innerHTML = '';
            models.forEach(m => {
                const o = document.createElement('option');
                o.value = m.id;
                o.textContent = `${m.name} (${m.size_gb} GB)`;
                if (m.id === current) o.selected = true;
                sel.appendChild(o);
            });
        });
    } catch (e) {}
}

function closeSettings(e) {
    if (e && e.target !== document.getElementById('settingsOverlay')) return;
    document.getElementById('settingsOverlay').classList.remove('open');
}

// ── Init ──

async function loadScenarios() {
    const r = await fetch('/api/scenarios');
    const list = await r.json();
    const container = document.getElementById('scenarioList');
    list.forEach(s => {
        const btn = document.createElement('button');
        btn.className = 'scenario-item';
        btn.id = `sc-${s.id}`;
        btn.innerHTML = `<span>${s.emoji}</span> ${s.name}`;
        btn.onclick = () => changeScenario(s.id);
        container.appendChild(btn);
        if (s.id === currentScenario) btn.classList.add('active');
    });
}

async function loadLevels() {
    const r = await fetch('/api/levels');
    const list = await r.json();
    const sel = document.getElementById('levelSelect');
    list.forEach(l => {
        const o = document.createElement('option');
        o.value = l; o.textContent = l;
        if (l === currentLevel) o.selected = true;
        sel.appendChild(o);
    });
}

async function loadVoices() {
    const r = await fetch('/api/voices');
    const list = await r.json();
    const sel = document.getElementById('setVoice');
    list.forEach(v => {
        const o = document.createElement('option');
        o.value = v.id; o.textContent = v.name;
        sel.appendChild(o);
    });
}

// ── Utils ──

function escapeHTML(s) { const d = document.createElement('div'); d.textContent = s; return d.innerHTML; }
function escapeAttr(s) { return s.replace(/'/g, "\\'").replace(/"/g, '&quot;').replace(/</g, '&lt;'); }

// ── Logs ──

let logsSeen = 0;
let logsAutoScroll = true;
let logsPoll = null;

async function openLogs() {
    document.getElementById('logsOverlay').classList.add('open');
    await fetchLogs();
    logsPoll = setInterval(fetchLogs, 2000);
}

function closeLogs(e) {
    if (e && e.target !== document.getElementById('logsOverlay')) return;
    document.getElementById('logsOverlay').classList.remove('open');
    clearInterval(logsPoll);
}

async function fetchLogs() {
    try {
        const r = await fetch(`/api/logs?since=${logsSeen}`);
        if (!r.ok) return;
        const data = await r.json();
        if (data.logs.length === 0) return;
        const body = document.getElementById('logsBody');
        for (const e of data.logs) {
            const div = document.createElement('div');
            div.className = 'log-entry';
            div.innerHTML = `<span class="log-time">${e.ts}</span><span class="log-lvl ${e.level}">${e.level}</span><span class="log-src">[${e.logger}]</span><span class="log-txt">${e.msg}</span>`;
            body.appendChild(div);
        }
        logsSeen = data.total;
        document.getElementById('logsCount').textContent = `${data.total} записей`;
        if (logsAutoScroll) body.scrollTop = body.scrollHeight;
    } catch (e) {}
}

function toggleLogAutoScroll() {
    logsAutoScroll = !logsAutoScroll;
    document.getElementById('btnAutoScroll').classList.toggle('on', logsAutoScroll);
}

function clearLogs() {
    document.getElementById('logsBody').innerHTML = '';
    logsSeen = 0;
    document.getElementById('logsCount').textContent = '0 записей';
}

// ── Start ──

loadScenarios();
loadLevels();
loadVoices();
connectWS();
