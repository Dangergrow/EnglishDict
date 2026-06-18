// ── Translator ──

function openTranslator() {
    document.getElementById('translatorOverlay').classList.add('open');
}

function closeTranslator(e) {
    if (e && e.target !== document.getElementById('translatorOverlay')) return;
    document.getElementById('translatorOverlay').classList.remove('open');
}

async function doTranslate() {
    const text = document.getElementById('trInput').value.trim();
    const direction = document.getElementById('trDirection').value;
    if (!text) return;
    document.getElementById('trOutput').value = 'Перевожу...';
    try {
        const r = await fetch('/api/translate', {
            method: 'POST', headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ text, direction })
        });
        const data = await r.json();
        document.getElementById('trOutput').value = data.translation || 'Ошибка перевода';
    } catch (e) {
        document.getElementById('trOutput').value = 'Ошибка: ' + e;
    }
}
