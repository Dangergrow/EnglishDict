// ── Notes ──

async function openNotes() {
    document.getElementById('notesOverlay').classList.add('open');
    const r = await fetch(`/api/notes/${username}`);
    const data = await r.json();
    document.getElementById('notesText').value = data.text || '';
}

function closeNotes(e) {
    if (e && e.target !== document.getElementById('notesOverlay')) return;
    document.getElementById('notesOverlay').classList.remove('open');
}

async function saveNotes() {
    const text = document.getElementById('notesText').value;
    await fetch(`/api/notes/${username}`, {
        method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text })
    });
    document.getElementById('notesStatus').textContent = '✓ Сохранено';
    setTimeout(() => { document.getElementById('notesStatus').textContent = ''; }, 1500);
}
