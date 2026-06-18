var levelTestQuestions = [];
var levelTestAnswers = {};

function openLevelTest() {
    document.getElementById('levelTestOverlay').classList.add('open');
    document.getElementById('levelTestIntro').style.display = 'block';
    document.getElementById('levelTestQuestions').style.display = 'none';
    document.getElementById('levelTestResult').style.display = 'none';
    document.getElementById('btnSubmitLevelTest').style.display = 'none';
    document.getElementById('btnSubmitLevelTest').disabled = false;
    document.getElementById('btnSubmitLevelTest').textContent = 'Отправить на проверку';
    levelTestQuestions = [];
    levelTestAnswers = {};
}

function closeLevelTest(e) {
    if (e && e.target !== document.getElementById('levelTestOverlay')) return;
    document.getElementById('levelTestOverlay').classList.remove('open');
}

function startLevelTest() {
    document.getElementById('levelTestIntro').style.display = 'none';
    var container = document.getElementById('levelTestQuestions');
    container.style.display = 'block';
    container.innerHTML = '<p style="color:var(--text2);text-align:center;padding:40px;">Загружаю вопросы...</p>';

    fetch('/api/leveltest/generate', {method:'POST'}).then(function(r){
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
    }).then(function(questions){
        levelTestQuestions = questions.slice(0, 25);
        renderLevelTestQuestions();
        document.getElementById('btnSubmitLevelTest').style.display = '';
    }).catch(function(e){
        container.innerHTML = '<p style="color:var(--bad);">Ошибка: ' + e.message + '</p>';
    });
}

function renderLevelTestQuestions() {
    var container = document.getElementById('levelTestQuestions');
    container.innerHTML = '';

    levelTestQuestions.forEach(function(q, i){
        var div = document.createElement('div');
        div.className = 'level-test-q';
        div.id = 'ltq-' + i;

        var numDiv = document.createElement('div');
        numDiv.className = 'ltq-num';
        numDiv.textContent = 'Вопрос ' + (i+1) + ' / ' + levelTestQuestions.length;
        div.appendChild(numDiv);

        var textDiv = document.createElement('div');
        textDiv.className = 'ltq-text';
        textDiv.textContent = q.q;
        div.appendChild(textDiv);

        var optsDiv = document.createElement('div');
        optsDiv.className = 'tq-options';
        (q.options || []).concat(['Не знаю']).forEach(function(o){
            var btn = document.createElement('button');
            btn.className = 'tq-opt';
            btn.textContent = o;
            btn.addEventListener('click', function(){
                var questionDiv = this.parentElement.parentElement;
                var qIdx = parseInt(questionDiv.id.split('-')[1]);
                levelTestAnswers[qIdx] = this.textContent;
                var all = questionDiv.querySelectorAll('.tq-opt');
                all.forEach(function(ob){ ob.classList.remove('selected'); });
                this.classList.add('selected');
            });
            optsDiv.appendChild(btn);
        });
        div.appendChild(optsDiv);

        container.appendChild(div);
    });
}

function submitLevelTest() {
    document.getElementById('btnSubmitLevelTest').disabled = true;
    document.getElementById('btnSubmitLevelTest').textContent = 'Проверяю...';

    var answers = {};
    for (var i = 0; i < levelTestQuestions.length; i++) {
        answers[i] = levelTestAnswers[i] || '(no answer)';
    }

    fetch('/api/leveltest', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({answers: answers})
    }).then(function(r){
        if (!r.ok) throw new Error('Ошибка сервера');
        return r.json();
    }).then(function(result){
        showLevelTestResult(result);
    }).catch(function(e){
        document.getElementById('levelTestResult').innerHTML = '<p style="color:var(--bad);">Ошибка: ' + e.message + '</p>';
        document.getElementById('levelTestResult').style.display = 'block';
    });
    document.getElementById('btnSubmitLevelTest').style.display = 'none';
}

function showLevelTestResult(result) {
    document.getElementById('levelTestQuestions').style.display = 'none';
    var container = document.getElementById('levelTestResult');
    container.style.display = 'block';

    var correct = 0;
    if (result.results) {
        for (var i = 0; i < result.results.length; i++) {
            if (result.results[i].correct) correct++;
        }
    }
    var total = (result.results && result.results.length) || levelTestQuestions.length;
    var pct = Math.round((correct / total) * 100);

    var html = '<div class="level-result-header">' +
        '<div class="level-badge">' + (result.level || '?') + '</div>' +
        '<p style="margin-top:8px;font-size:16px;">' + correct + '/' + total + ' (' + pct + '%)</p>' +
        '<p style="margin-top:6px;color:var(--text);font-size:13px;">' + (result.feedback || '') + '</p>' +
        '</div><h3 style="margin-bottom:12px;">Разбор ответов:</h3>';

    if (result.results) {
        for (var j = 0; j < result.results.length; j++) {
            var r = result.results[j];
            var qNum = r.q;
            var qText = levelTestQuestions[qNum - 1] ? levelTestQuestions[qNum - 1].q : '';
            html += '<div class="level-test-q" style="border-left:4px solid ' + (r.correct ? 'var(--good)' : 'var(--bad)') + ';">' +
                '<div class="ltq-num">Вопрос ' + qNum + ' — ' + (r.correct ? '✓ Верно' : '✗ Ошибка') + '</div>' +
                '<div class="ltq-text">' + qText + '</div>' +
                (r.correct ? '' : '<div style="color:var(--good);font-size:13px;margin-top:6px;">' + (r.explanation || '') + '</div>') +
                '</div>';
        }
    }
    container.innerHTML = html;
}
