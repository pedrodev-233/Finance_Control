(() => {
    const dataElement = document.getElementById('dashboard-data');
    if (!dataElement) {
        return;
    }

    const data = JSON.parse(dataElement.textContent);
    const transactions = data.transactions || [];
    const savings = data.savings || [];
    const goals = data.goals || [];
    const [currentYear, currentMonth] = data.as_of.split('-').map(Number);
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

    function monthKey(value) {
        const [year, month] = value.split('-').map(Number);
        return `${year}-${month}`;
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

    const totalIncome = transactions
        .filter((item) => item.kind === 'income')
        .reduce((sum, item) => sum + toCents(item.amount), 0);
    const totalExpenses = transactions
        .filter((item) => item.kind === 'expense')
        .reduce((sum, item) => sum + toCents(item.amount), 0);
    const thisMonthTransactions = transactions.filter(
        (item) => monthKey(item.date) === `${currentYear}-${currentMonth}`,
    );
    const totalAdded = savings
        .filter((movement) => movement.kind === 'deposit')
        .reduce((sum, movement) => sum + toCents(movement.value), 0);
    const totalWithdrawn = savings
        .filter((movement) => movement.kind === 'withdrawal')
        .reduce((sum, movement) => sum + toCents(movement.value), 0);
    const savingsTotal = totalAdded - totalWithdrawn;

    setText('#balance-total', formatCurrency(totalIncome - totalExpenses + savingsTotal));
    setText('#savings-added', formatCurrency(totalAdded));
    setText('#savings-withdrawn', formatCurrency(totalWithdrawn));
    setText('#savings-total', formatCurrency(savingsTotal));

    function renderFlowChart() {
        const chart = document.getElementById('flow-chart');
        const legend = document.getElementById('flow-legend');
        const monthlyTotals = new Map();

        thisMonthTransactions.forEach((item) => {
            const key = monthKey(item.date);
            const totals = monthlyTotals.get(key) || { income: 0, expenses: 0 };
            if (item.kind === 'income') {
                totals.income += toCents(item.amount);
            } else if (item.kind === 'expense') {
                totals.expenses += toCents(item.amount);
            }
            monthlyTotals.set(key, totals);
        });

        for (let offset = -5; offset <= 0; offset += 1) {
            const monthDate = new Date(currentYear, currentMonth - 1 + offset, 1);
            const key = `${monthDate.getFullYear()}-${monthDate.getMonth() + 1}`;
            if (!monthlyTotals.has(key)) {
                const monthTransactions = transactions.filter(
                    (item) => monthKey(item.date) === key,
                );
                const totals = monthTransactions.reduce((sum, item) => {
                    if (item.kind === 'income') {
                        sum.income += toCents(item.amount);
                    } else if (item.kind === 'expense') {
                        sum.expenses += toCents(item.amount);
                    }
                    return sum;
                }, { income: 0, expenses: 0 });
                monthlyTotals.set(key, totals);
            }
        }

        const flowMonths = [];
        for (let offset = -5; offset <= 0; offset += 1) {
            const monthDate = new Date(currentYear, currentMonth - 1 + offset, 1);
            const key = `${monthDate.getFullYear()}-${monthDate.getMonth() + 1}`;
            flowMonths.push({
                date: monthDate,
                ...monthlyTotals.get(key),
            });
        }

        const maximum = Math.max(
            0,
            ...flowMonths.flatMap((month) => [month.income, month.expenses]),
        );
        if (!maximum) {
            legend.hidden = true;
            showEmptyState(
                chart,
                'chart-empty-state',
                'Seu fluxo vai aparecer aqui',
                'Adicione movimentações para visualizar sua evolução.',
            );
            return;
        }

        const bars = document.createElement('div');
        bars.className = 'chart-bars';
        bars.setAttribute('role', 'img');
        bars.setAttribute('aria-label', 'Entradas e despesas dos últimos seis meses');

        flowMonths.forEach((month) => {
            const column = document.createElement('div');
            column.className = 'chart-month-column';

            const monthLabel = new Intl.DateTimeFormat('pt-BR', { month: 'short' })
                .format(month.date)
                .replace('.', '');
            column.setAttribute(
                'aria-label',
                `${monthLabel}: entradas ${formatCurrency(month.income)}, despesas ${formatCurrency(month.expenses)}`,
            );

            const pair = document.createElement('div');
            pair.className = 'chart-bars-pair';
            pair.setAttribute('aria-hidden', 'true');

            [
                ['income-bar', month.income],
                ['expense-bar', month.expenses],
            ].forEach(([className, amount]) => {
                const bar = document.createElement('span');
                bar.className = `chart-bar ${className}`;
                bar.style.height = `${amount ? Math.max(amount / maximum * 100, 2) : 0}%`;
                pair.append(bar);
            });

            const label = document.createElement('span');
            label.className = 'chart-month-label';
            label.textContent = monthLabel;
            column.append(pair, label);
            bars.append(column);
        });

        chart.replaceChildren(chart.querySelector('.chart-grid-lines'), bars);
        legend.hidden = false;
    }

    function renderCategories() {
        const container = document.getElementById('category-list');
        const categories = new Map();

        thisMonthTransactions
            .filter((item) => item.kind === 'expense')
            .forEach((item) => {
                const name = item['category__name'] || 'Sem categoria';
                categories.set(name, (categories.get(name) || 0) + toCents(item.amount));
            });

        const rows = [...categories.entries()]
            .map(([name, amount]) => ({ name, amount }))
            .sort((left, right) => right.amount - left.amount);

        const total = rows.reduce((sum, item) => sum + item.amount, 0);
        if (!total) {
            showEmptyState(
                container,
                'category-empty',
                'Nenhuma categoria ainda',
                'Quando houver despesas, você verá como elas se distribuem.',
            );
            return;
        }

        rows.forEach((item) => {
            const percentage = Math.round(item.amount / total * 100);
            const row = document.createElement('div');
            row.className = 'category-row';

            const name = document.createElement('span');
            name.className = 'category-name';
            name.title = item.name;
            name.textContent = item.name;

            const share = document.createElement('span');
            share.className = 'category-share';
            share.textContent = `${percentage}%`;

            const amount = document.createElement('span');
            amount.className = 'category-amount';
            amount.textContent = formatCurrency(item.amount);

            const track = document.createElement('span');
            track.className = 'category-track';
            track.setAttribute('aria-hidden', 'true');
            const fill = document.createElement('span');
            fill.style.width = `${percentage}%`;
            track.append(fill);
            row.append(name, share, amount, track);
            container.append(row);
        });
    }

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

    renderFlowChart();
    renderCategories();
    renderGoals();
})();
