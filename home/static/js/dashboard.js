(() => {
    const dataElement = document.getElementById('dashboard-data');
    if (!dataElement) {
        return;
    }

    const data = JSON.parse(dataElement.textContent);
    const savings = data.savings || [];
    const goals = data.goals || [];
    const currency = new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL',
    });
    const dateFormatter = new Intl.DateTimeFormat('pt-BR');

    function toCents(value) {
        const [whole = '0', fraction = ''] = String(value).split('.');
        return Number(whole) * 100 + Number(fraction.padEnd(2, '0').slice(0, 2));
    }

    function formatCurrency(cents) {
        return currency.format(cents / 100);
    }

    function formatDate(value) {
        if (!value) {
            return '';
        }
        const [year, month, day] = value.split('-').map(Number);
        return dateFormatter.format(new Date(year, month - 1, day));
    }

    function setText(selector, value) {
        document.querySelector(selector).textContent = value;
    }

    function showEmptyState(container, className, title, description) {
        const state = document.createElement('div');
        state.className = className;

        const heading = document.createElement('strong');
        heading.textContent = title;
        const message = document.createElement('span');
        message.textContent = description;
        state.append(heading, message);
        container.replaceChildren(state);
    }

    const totalAdded = savings
        .filter((movement) => movement.kind === 'deposit')
        .reduce((sum, movement) => sum + toCents(movement.value), 0);
    const totalWithdrawn = savings
        .filter((movement) => movement.kind === 'withdrawal')
        .reduce((sum, movement) => sum + toCents(movement.value), 0);
    const savingsTotal = totalAdded - totalWithdrawn;

    setText('#balance-total', formatCurrency(savingsTotal));
    setText('#savings-added', formatCurrency(totalAdded));
    setText('#savings-withdrawn', formatCurrency(totalWithdrawn));
    setText('#savings-total', formatCurrency(savingsTotal));

    function renderGoals() {
        const container = document.getElementById('goal-list');
        if (!goals.length) {
            showEmptyState(
                container,
                'goal-empty',
                'Seus planos merecem espaço',
                'Suas metas e o progresso de cada uma poderão ser acompanhados por aqui.',
            );
            return;
        }

        goals.forEach((goal) => {
            const target = toCents(goal.target_amount);
            const saved = toCents(goal.saved_amount);
            const progress = target > 0
                ? Math.min(Math.round(saved / target * 100), 100)
                : 0;
            const entry = document.createElement('div');
            entry.className = 'goal-entry';

            const heading = document.createElement('div');
            heading.className = 'goal-entry-heading';
            const title = document.createElement('strong');
            title.textContent = goal.title;
            const percent = document.createElement('span');
            percent.textContent = `${progress}%`;
            heading.append(title, percent);

            const track = document.createElement('div');
            track.className = 'goal-progress-track';
            track.setAttribute('aria-label', `Progresso: ${progress}%`);
            const fill = document.createElement('span');
            fill.style.width = `${progress}%`;
            track.append(fill);

            const details = document.createElement('div');
            details.className = 'goal-entry-details';
            const savedAmount = document.createElement('span');
            savedAmount.textContent = `${formatCurrency(saved)} de ${formatCurrency(target)}`;
            details.append(savedAmount);
            if (goal.deadline) {
                const deadline = document.createElement('span');
                deadline.textContent = `Até ${formatDate(goal.deadline)}`;
                details.append(deadline);
            }

            entry.append(heading, track, details);
            container.append(entry);
        });
    }

    renderGoals();

    const todayDate = document.getElementById('today-date');
    if (todayDate) {
        todayDate.textContent = new Intl.DateTimeFormat('pt-BR', {
            weekday: 'long',
            day: 'numeric',
            month: 'short',
        }).format(new Date());
    }

    const dateKey = new Date().toISOString().slice(0, 10);
    const habitStorageKey = `lifehub-habits-${dateKey}`;
    const intentionStorageKey = `lifehub-intention-${dateKey}`;
    const habitInputs = Array.from(document.querySelectorAll('[data-habit]'));
    const todayProgress = document.getElementById('today-progress');

    function updateHabitProgress() {
        const completed = habitInputs.filter((input) => input.checked).length;
        const progress = habitInputs.length
            ? Math.round(completed / habitInputs.length * 100)
            : 0;
        if (todayProgress) {
            todayProgress.textContent = `${progress}% concluído`;
        }
        localStorage.setItem(habitStorageKey, JSON.stringify(
            habitInputs.reduce((state, input) => {
                state[input.dataset.habit] = input.checked;
                return state;
            }, {}),
        ));
    }

    let savedHabits = {};
    try {
        savedHabits = JSON.parse(localStorage.getItem(habitStorageKey) || '{}');
    } catch (error) {
        savedHabits = {};
    }

    habitInputs.forEach((input) => {
        input.checked = Boolean(savedHabits[input.dataset.habit]);
        input.addEventListener('change', updateHabitProgress);
    });
    updateHabitProgress();

    const intention = document.getElementById('daily-intention');
    const intentionCount = document.getElementById('intention-count');
    const saveIntention = document.getElementById('save-intention');

    function updateIntentionCount() {
        if (intentionCount && intention) {
            intentionCount.textContent = `${intention.value.length} / 180`;
        }
    }

    if (intention) {
        intention.value = localStorage.getItem(intentionStorageKey) || '';
        updateIntentionCount();
        intention.addEventListener('input', updateIntentionCount);
    }

    if (saveIntention && intention) {
        saveIntention.addEventListener('click', () => {
            localStorage.setItem(intentionStorageKey, intention.value.trim());
            const originalText = saveIntention.textContent;
            saveIntention.textContent = 'Intenção salva';
            window.setTimeout(() => {
                saveIntention.textContent = originalText;
            }, 1400);
        });
    }

    const navLinks = Array.from(document.querySelectorAll('.dashboard-nav-link'));
    navLinks.forEach((link) => {
        link.addEventListener('click', () => {
            navLinks.forEach((item) => {
                item.classList.remove('is-active');
                item.removeAttribute('aria-current');
            });
            link.classList.add('is-active');
            link.setAttribute('aria-current', 'page');
        });
    });
})();
