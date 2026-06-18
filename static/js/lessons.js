var lessonsData = [];
var progressData = {};
var lessonLevel = 'A1 (Beginner)';
var currentLessonId = null;

function openLessons() {
    var overlay = document.getElementById('lessonsOverlay');
    overlay.classList.add('open');
    if (lessonsData.length === 0) {
        fetch('/api/lessons').then(function(r){return r.json()}).then(function(d){lessonsData=d; loadLessonsList()});
    } else {
        loadLessonsList();
    }
}

function loadLessonsList() {
    fetch('/api/progress/' + encodeURIComponent(username)).then(function(r){return r.json()}).then(function(pd){
        progressData = pd.progress;
        var stats = document.getElementById('lessonsStats');
        stats.textContent = 'Пройдено: ' + pd.stats.completed + '/' + pd.stats.total + ' | Тестов сдано: ' + pd.stats.tests_passed + '/5';
        buildLevelTabs();
        renderLessonCards();
    });
}

function buildLevelTabs() {
    var levels = ['A1 (Beginner)', 'A2 (Elementary)', 'B1 (Intermediate)', 'B2 (Upper-Intermediate)', 'C1 (Advanced)'];
    var container = document.getElementById('levelTabs');
    container.innerHTML = '';
    levels.forEach(function(l){
        var btn = document.createElement('button');
        btn.className = 'level-tab' + (l === lessonLevel ? ' active' : '');
        btn.textContent = l.split(' ')[0];
        btn.onclick = function(){ lessonLevel = l; buildLevelTabs(); renderLessonCards(); };
        container.appendChild(btn);
    });
}

function renderLessonCards() {
    var grid = document.getElementById('lessonsGrid');
    grid.innerHTML = '';
    var levelLessons = lessonsData.filter(function(l){return l.level === lessonLevel}).sort(function(a,b){return a.order - b.order});
    var completed = progressData.completed_lessons || [];

    levelLessons.forEach(function(l){
        var isDone = completed.indexOf(l.id) !== -1;
        var card = document.createElement('div');
        card.className = 'lesson-card' + (isDone ? ' completed' : '');
        card.innerHTML = '<div class="lc-num">Урок ' + l.order + '</div>' +
            '<div class="lc-title">' + l.title_en + '</div>' +
            '<div class="lc-title-ru">' + l.title_ru + '</div>' +
            '<div class="lc-status ' + (isDone ? 'done' : 'pending') + '">' + (isDone ? '✓ Пройден' : '○ Не начат') + '</div>';
        card.setAttribute('data-lesson-id', l.id);
        card.addEventListener('click', function(){ showLessonContent(l.id); });
        grid.appendChild(card);
    });

    var allDone = levelLessons.every(function(l){return completed.indexOf(l.id) !== -1});
    if (allDone && levelLessons.length > 0) {
        var testCard = document.createElement('div');
        testCard.className = 'lesson-card';
        testCard.style.cssText = 'border:2px solid var(--accent);background:var(--accent-bg);';
        testCard.innerHTML = '<div class="lc-num" style="color:var(--accent);">ТЕСТ</div>' +
            '<div class="lc-title">Final Test — ' + lessonLevel.split(' ')[0] + '</div>' +
            '<div class="lc-title-ru">Итоговый тест по уровню</div>';
        testCard.addEventListener('click', function(){ openTest(lessonLevel); });
        grid.appendChild(testCard);
    }
}

function closeLessons(e) {
    if (e && e.target !== document.getElementById('lessonsOverlay')) return;
    document.getElementById('lessonsOverlay').classList.remove('open');
}

function showLessonContent(id) {
    currentLessonId = id;
    var lesson = null;
    for (var i = 0; i < lessonsData.length; i++) {
        if (lessonsData[i].id === id) { lesson = lessonsData[i]; break; }
    }
    if (!lesson) return;

    var grid = document.getElementById('lessonsGrid');
    grid.innerHTML = '';

    var backBtn = document.createElement('button');
    backBtn.className = 'btn btn-outline';
    backBtn.style.cssText = 'width:auto;padding:6px 14px;margin-bottom:12px;';
    backBtn.textContent = '← Назад к списку';
    backBtn.onclick = function(){ renderLessonCards(); };
    grid.appendChild(backBtn);

    var content = document.createElement('div');
    content.className = 'lesson-content';
    content.style.cssText = 'grid-column:1/-1;';

    var theory = document.createElement('div');
    theory.className = 'theory-block';
    theory.innerHTML = lesson.theory || '';
    content.appendChild(theory);

    var h3e = document.createElement('h3');
    h3e.textContent = 'Примеры';
    content.appendChild(h3e);

    (lesson.examples || []).forEach(function(e){
        var row = document.createElement('div');
        row.className = 'example-item';
        row.innerHTML = '<span class="example-en">' + e[0] + '</span><span class="example-ru">' + e[1] + '</span>';
        content.appendChild(row);
    });

    var h3p = document.createElement('h3');
    h3p.textContent = 'Практика';
    content.appendChild(h3p);

    var scoreDiv = document.createElement('div');
    scoreDiv.id = 'practiceScore';
    scoreDiv.style.cssText = 'display:none;text-align:center;padding:10px;background:var(--surface);border-radius:8px;margin-bottom:10px;font-weight:600;';
    content.appendChild(scoreDiv);

    (lesson.practice || []).forEach(function(p, i){
        var item = document.createElement('div');
        item.className = 'practice-item';
        item.id = 'pi-' + i;

        var qdiv = document.createElement('div');
        qdiv.className = 'practice-q';
        qdiv.textContent = (i+1) + '. ' + p[0];
        item.appendChild(qdiv);

        var input = document.createElement('input');
        input.className = 'practice-input';
        input.id = 'pinput-' + i;
        input.placeholder = 'Ваш ответ...';
        item.appendChild(input);

        var result = document.createElement('div');
        result.className = 'practice-result';
        result.id = 'presult-' + i;
        result.style.display = 'none';
        item.appendChild(result);

        var btn = document.createElement('button');
        btn.className = 'btn-check';
        btn.textContent = 'Проверить';
        btn.setAttribute('data-answer', p[1]);
        (function(idx, answer){
            btn.addEventListener('click', function(){
                checkAnswer(idx, answer);
            });
        })(i, p[1]);
        item.appendChild(btn);

        content.appendChild(item);
    });

    if (lesson.tips) {
        var tipsDiv = document.createElement('div');
        tipsDiv.className = 'tips-block';
        tipsDiv.innerHTML = '<strong>Советы:</strong><ul style="margin:6px 0 0 18px;">' +
            lesson.tips.map(function(t){return '<li>' + t + '</li>'}).join('') + '</ul>';
        content.appendChild(tipsDiv);
    }

    grid.appendChild(content);

    var navDiv = document.createElement('div');
    navDiv.style.cssText = 'display:flex;gap:8px;margin-top:12px;grid-column:1/-1;justify-content:space-between;';

    var levelLessons = lessonsData.filter(function(l){return l.level === lesson.level}).sort(function(a,b){return a.order - b.order});
    var idx = -1;
    for (var j = 0; j < levelLessons.length; j++) { if (levelLessons[j].id === id) { idx = j; break; } }

    var prevBtn = document.createElement('button');
    prevBtn.className = 'btn btn-outline';
    prevBtn.style.cssText = 'width:auto;padding:6px 14px;';
    prevBtn.textContent = '← Назад';
    prevBtn.style.display = idx > 0 ? '' : 'none';
    prevBtn.onclick = function(){ showLessonContent(levelLessons[idx-1].id); };
    navDiv.appendChild(prevBtn);

    var completeBtn = document.createElement('button');
    completeBtn.className = 'btn btn-primary';
    completeBtn.style.cssText = 'width:auto;padding:6px 24px;';
    completeBtn.textContent = (progressData.completed_lessons || []).indexOf(id) !== -1 ? '✓ Пройден' : 'Завершить урок ✓';
    completeBtn.disabled = (progressData.completed_lessons || []).indexOf(id) !== -1;
    completeBtn.onclick = function(){
        fetch('/api/progress/' + encodeURIComponent(username) + '/complete/' + id, {method:'POST'});
        if (!progressData.completed_lessons) progressData.completed_lessons = [];
        progressData.completed_lessons.push(id);
        completeBtn.textContent = '✓ Пройден';
        completeBtn.disabled = true;
    };
    navDiv.appendChild(completeBtn);

    var nextBtn = document.createElement('button');
    nextBtn.className = 'btn btn-outline';
    nextBtn.style.cssText = 'width:auto;padding:6px 14px;';
    nextBtn.textContent = 'Вперёд →';
    nextBtn.style.display = idx < levelLessons.length - 1 ? '' : 'none';
    nextBtn.onclick = function(){ showLessonContent(levelLessons[idx+1].id); };
    navDiv.appendChild(nextBtn);

    grid.appendChild(navDiv);
}

function normalizeAnswer(s) {
    return (s||'').trim().toLowerCase().replace(/\s+/g, ' ').replace(/[.!?]+$/, '');
}

function checkAnswer(idx, correctText) {
    var input = document.getElementById('pinput-' + idx);
    var resultDiv = document.getElementById('presult-' + idx);
    var userAnswer = normalizeAnswer(input.value);
    var correctNorm = normalizeAnswer(correctText);

    resultDiv.style.display = 'block';
    if (userAnswer === correctNorm || userAnswer === correctText.toLowerCase().trim()) {
        resultDiv.innerHTML = '<span style="color:var(--good);">✓ Правильно!</span>';
        resultDiv.className = 'practice-result correct';
        input.style.borderColor = 'var(--good)';
    } else {
        resultDiv.innerHTML = '<span style="color:var(--bad);">✗ Неверно. Правильно: </span><span style="color:var(--good);">' + correctText + '</span>';
        resultDiv.className = 'practice-result wrong';
        input.style.borderColor = 'var(--bad)';
    }
    var total = document.querySelectorAll('.practice-item').length;
    var correct = document.querySelectorAll('.practice-result.correct').length;
    var scoreDiv = document.getElementById('practiceScore');
    if (correct >= total) {
        scoreDiv.style.display = 'block';
        scoreDiv.style.color = 'var(--good)';
        scoreDiv.textContent = 'Все задания выполнены верно! ' + correct + '/' + total;
    } else if (correct > 0) {
        scoreDiv.style.display = 'block';
        scoreDiv.style.color = 'var(--accent)';
        scoreDiv.textContent = 'Выполнено: ' + correct + '/' + total;
    }
}

var testLevel = '';
var testData = [];
var testAnswers = {};

function openTest(level) {
    testLevel = level;
    fetch('/api/lessons/test/' + encodeURIComponent(level)).then(function(r){return r.json()}).then(function(data){
        testData = data;
        document.getElementById('testTitle').textContent = 'Тест — ' + level;
        var body = document.getElementById('testBody');
        body.innerHTML = '';
        testData.forEach(function(q, i){
            var div = document.createElement('div');
            div.className = 'test-question';
            div.id = 'tq-' + i;
            div.innerHTML = '<div class="tq-num">Вопрос ' + (i+1) + ' / ' + testData.length + '</div>' +
                '<div class="tq-text">' + q.q + '</div>';
            var optsDiv = document.createElement('div');
            optsDiv.className = 'tq-options';
            (q.options || []).concat(['Не знаю']).forEach(function(o){
                var btn = document.createElement('button');
                btn.className = 'tq-opt';
                btn.textContent = o;
                btn.addEventListener('click', function(){
                    var questionDiv = this.parentElement.parentElement;
                    var qIdx = parseInt(questionDiv.id.split('-')[1]);
                    testAnswers[qIdx] = this.textContent;
                    var allOpts = questionDiv.querySelectorAll('.tq-opt');
                    allOpts.forEach(function(oo){ oo.classList.remove('selected'); });
                    this.classList.add('selected');
                });
                optsDiv.appendChild(btn);
            });
            div.appendChild(optsDiv);
            body.appendChild(div);
        });
        document.getElementById('testResult').textContent = '';
        document.getElementById('btnSubmitTest').style.display = '';
        document.getElementById('testOverlay').classList.add('open');
    });
}

function closeTest(e) {
    if (e && e.target !== document.getElementById('testOverlay')) return;
    document.getElementById('testOverlay').classList.remove('open');
    testData = [];
}

function submitTest() {
    var score = 0;
    testData.forEach(function(q, i){
        var userAnswer = (testAnswers[i] || 'Не знаю').trim();
        var correct = q.a.trim();
        var div = document.getElementById('tq-' + i);
        if (userAnswer === correct) {
            score++;
            div.classList.add('result-correct');
        } else {
            div.classList.add('result-wrong');
            var ce = document.createElement('div');
            ce.style.cssText = 'color:var(--good);font-size:12px;margin-top:4px;';
            ce.textContent = 'Правильно: ' + q.a;
            div.appendChild(ce);
        }
    });
    var pct = Math.round((score / testData.length) * 100);
    var passed = pct >= 70;
    fetch('/api/progress/' + encodeURIComponent(username) + '/test/' + encodeURIComponent(testLevel), {
        method: 'POST', headers: {'Content-Type':'application/json'},
        body: JSON.stringify({score:pct})
    });
    document.getElementById('testResult').innerHTML = '<div class="test-result-header">' +
        '<div class="tr-score ' + (passed ? 'pass' : 'fail') + '">' + score + '/' + testData.length + '</div>' +
        '<div style="font-size:16px;margin-top:4px;">' + pct + '% — ' + (passed ? 'Сдано! ✓' : 'Не сдано. Попробуйте ещё раз.') + '</div></div>';
    document.getElementById('btnSubmitTest').style.display = 'none';
    testAnswers = {};
}
