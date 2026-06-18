// ── Dictionary ──

async function openDictionary() {
    document.getElementById('dictOverlay').classList.add('open');
    switchDictTab('daily');
}

function closeDict(e) {
    if (e && e.target !== document.getElementById('dictOverlay')) return;
    document.getElementById('dictOverlay').classList.remove('open');
}

function switchDictTab(tab) {
    document.querySelectorAll('.dict-tab').forEach(t => t.classList.remove('active'));
    const clickedTab = Array.from(document.querySelectorAll('.dict-tab')).find(
        t => t.textContent.includes(tab === 'daily' ? 'На сегодня' : tab === 'learned' ? 'Выученные' : 'Добавить')
    );
    if (clickedTab) clickedTab.classList.add('active');
    document.getElementById('dictDailyTab').style.display = tab === 'daily' ? 'block' : 'none';
    document.getElementById('dictLearnedTab').style.display = tab === 'learned' ? 'block' : 'none';
    document.getElementById('dictManualTab').style.display = tab === 'manual' ? 'block' : 'none';
    if (tab === 'learned') loadLearnedWords();
    if (tab === 'manual') loadManualWords();
}

async function generateDailyWords() {
    const count = parseInt(document.getElementById('dictWordCount').value) || 10;
    const r = await fetch(`/api/dictionary/${username}/generate`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ count })
    });
    const data = await r.json();
    const list = document.getElementById('dictDailyList');
    list.innerHTML = data.words.map(w => `
        <div class="dict-word-card">
            <div><span class="dict-word-en">${w.en}</span> — <span class="dict-word-ru">${w.ru}</span></div>
            <div class="dict-word-actions">
                <button class="btn-dict good" onclick="markLearned('${w.en}')">✓ Выучил</button>
            </div>
        </div>
    `).join('');
}

async function markLearned(wordEn) {
    await fetch(`/api/dictionary/${username}/learn/${encodeURIComponent(wordEn)}`, { method: 'POST' });
    await generateDailyWords();
}

async function loadLearnedWords() {
    const r = await fetch(`/api/dictionary/${username}`);
    const data = await r.json();
    const list = document.getElementById('dictLearnedList');
    if (data.learned.length === 0) {
        list.innerHTML = '<p style="color:var(--text2);">Нет выученных слов.</p>';
        return;
    }
    list.innerHTML = data.learned.map(w => `
        <div class="dict-word-card">
            <div><span class="dict-word-en">${w.en}</span> — <span class="dict-word-ru">${w.ru}</span></div>
            <div class="dict-word-actions">
                <button class="btn-dict bad" onclick="markUnlearned('${w.en}')">✕ Забыл</button>
            </div>
        </div>
    `).join('');
}

async function markUnlearned(wordEn) {
    await fetch(`/api/dictionary/${username}/unlearn/${encodeURIComponent(wordEn)}`, { method: 'POST' });
    await loadLearnedWords();
}

async function addManualWord() {
    const en = document.getElementById('dictManualEn').value.trim();
    const ru = document.getElementById('dictManualRu').value.trim();
    if (!en || !ru) return;
    await fetch(`/api/dictionary/${username}/add`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ en, ru })
    });
    document.getElementById('dictManualEn').value = '';
    document.getElementById('dictManualRu').value = '';
    loadManualWords();
}

async function loadManualWords() {
    const r = await fetch(`/api/dictionary/${username}`);
    const data = await r.json();
    const list = document.getElementById('dictManualList');
    if (!data.manual || data.manual.length === 0) {
        list.innerHTML = '<p style="color:var(--text2);">Нет своих слов.</p>';
        return;
    }
    list.innerHTML = data.manual.map(w => `
        <div class="dict-word-card">
            <div><span class="dict-word-en">${w.en}</span> — <span class="dict-word-ru">${w.ru}</span></div>
            <div class="dict-word-actions">
                <button class="btn-dict bad" onclick="removeManualWord('${w.en}')">✕</button>
            </div>
        </div>
    `).join('');
}

async function removeManualWord(wordEn) {
    await fetch(`/api/dictionary/${username}/manual/${encodeURIComponent(wordEn)}`, { method: 'DELETE' });
    loadManualWords();
}
