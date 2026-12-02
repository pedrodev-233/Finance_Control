(() => {
    const dataElement = document.getElementById('admin-dashboard-data');
    if (!dataElement) {
        return;
    }

    const data = JSON.parse(dataElement.textContent);
    const users = data.users || [];
    const transactions = data.transactions || [];
    const savings = data.savings || [];
    const goals = data.goals || [];
    const currency = new Intl.NumberFormat('pt-BR', {
        style: 'currency',
        currency: 'BRL',
    });

    function toCents(value) {
        const [whole = '0', fraction = ''] = String(value).split('.');
        return Number(whole) * 100 + Number(fraction.padEnd(2, '0').slice(0, 2));
    }

    function formatCurrency(cents) {
        return currency.format(cents / 100);
    }

    document.getElementById('admin-user-count').textContent = users.length;
    document.getElementById('admin-active-count').textContent = users
        .filter((user) => user.is_active).length;
    document.getElementById('admin-transaction-count').textContent = transactions.length;

    const savingsTotal = savings.reduce((sum, movement) => {
        const amount = toCents(movement.value);
        return sum + (movement.kind === 'withdrawal' ? -amount : amount);
    }, 0);
    document.getElementById('admin-savings-total').textContent = formatCurrency(savingsTotal);

    document.getElementById('admin-goal-count').textContent = goals.length;

    const netFlow = transactions.reduce((sum, item) => {
        const amount = toCents(item.amount);
        return sum + (item.kind === 'income' ? amount : -amount);
    }, 0);
    document.getElementById('admin-net-flow').textContent = formatCurrency(netFlow);

    document.querySelectorAll('.user-action-form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            if (!window.confirm(form.dataset.confirm)) {
                event.preventDefault();
            }
        });
    });
})();
