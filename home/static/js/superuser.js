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
    const dateFormatter = new Intl.DateTimeFormat('pt-BR');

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

    const tableBody = document.getElementById('admin-users-list');
    const emptyState = document.getElementById('admin-users-empty');
    const csrfToken = document.querySelector('#admin-csrf-token [name="csrfmiddlewaretoken"]').value;
    if (!users.length) {
        emptyState.hidden = false;
        return;
    }

    users.forEach((user) => {
        const row = document.createElement('tr');

        const usernameCell = document.createElement('td');
        const username = document.createElement('span');
        username.className = 'account-username';
        username.textContent = user.username;
        usernameCell.append(username);
        if (user.is_superuser) {
            const role = document.createElement('span');
            role.className = 'account-role';
            role.textContent = 'Admin';
            usernameCell.append(role);
        }

        const emailCell = document.createElement('td');
        const email = document.createElement('span');
        email.className = 'account-email';
        email.textContent = user.email || '—';
        emailCell.append(email);

        const joinedCell = document.createElement('td');
        joinedCell.textContent = dateFormatter.format(new Date(user.date_joined));

        const statusCell = document.createElement('td');
        const status = document.createElement('span');
        status.className = `account-status${user.is_active ? '' : ' is-inactive'}`;
        status.textContent = user.is_active ? 'Ativa' : 'Inativa';
        statusCell.append(status);

        const actionCell = document.createElement('td');
        if (user.id !== data.current_user_id) {
            const form = document.createElement('form');
            form.method = 'post';
            form.action = tableBody.dataset.deleteUrl;
            form.className = 'user-delete-form';
            form.addEventListener('submit', (event) => {
                if (!window.confirm(`Excluir a conta "${user.username}"? Esta ação não pode ser desfeita.`)) {
                    event.preventDefault();
                }
            });

            const csrfInput = document.createElement('input');
            csrfInput.type = 'hidden';
            csrfInput.name = 'csrfmiddlewaretoken';
            csrfInput.value = csrfToken;

            const userIdInput = document.createElement('input');
            userIdInput.type = 'hidden';
            userIdInput.name = 'user_id';
            userIdInput.value = user.id;

            const deleteButton = document.createElement('button');
            deleteButton.type = 'submit';
            deleteButton.className = 'user-delete-button';
            deleteButton.textContent = 'Excluir';
            form.append(csrfInput, userIdInput, deleteButton);
            actionCell.append(form);
        } else {
            actionCell.textContent = '—';
        }

        row.append(usernameCell, emailCell, joinedCell, statusCell, actionCell);
        tableBody.append(row);
    });
})();
