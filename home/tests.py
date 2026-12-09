from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Category, FinancialGoal, Mysavings, Transaction


class AuthenticationViewTests(TestCase):
    def test_get_displays_authentication_page(self):
        response = self.client.get(reverse('authentication'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/authentication.html')

    def test_get_displays_registration_page(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/register.html')
        self.assertEqual(User.objects.count(), 0)

    def test_valid_registration_creates_user_and_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'nova-conta',
                'email': 'nova@example.com',
                'password': 'Qx9!vW2#kLm7',
            },
        )

        self.assertRedirects(response, reverse('dashboard'))
        user = User.objects.get(username='nova-conta')
        self.assertEqual(user.email, 'nova@example.com')
        self.assertTrue(user.check_password('Qx9!vW2#kLm7'))
        self.assertEqual(int(self.client.session['_auth_user_id']), user.pk)

    def test_invalid_registration_does_not_create_user(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'nova-conta',
                'email': 'nova@example.com',
                'password': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/register.html')
        self.assertEqual(User.objects.count(), 0)

    def test_invalid_credentials_display_authentication_page(self):
        response = self.client.post(
            reverse('authentication'),
            {'username': 'usuario-invalido', 'password': 'senha-invalida'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/authentication.html')

    def test_valid_credentials_redirect_to_dashboard(self):
        User.objects.create_user(
            username='usuario',
            password='senha-valida',
        )

        response = self.client.post(
            reverse('authentication'),
            {'username': 'usuario', 'password': 'senha-valida'},
        )

        self.assertRedirects(response, reverse('dashboard'))

    def test_superuser_credentials_redirect_to_superuser_dashboard(self):
        User.objects.create_superuser(
            username='administrador',
            email='admin@example.com',
            password='senha-superusuario',
        )

        response = self.client.post(
            reverse('authentication'),
            {
                'username': 'administrador',
                'password': 'senha-superusuario',
            },
        )

        self.assertRedirects(response, reverse('superuser_dashboard'))


class SuperuserDashboardTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username='administrador',
            email='admin@example.com',
            password='senha-superusuario',
        )
        self.client.force_login(self.admin)

    def test_superuser_can_open_admin_dashboard(self):
        user = User.objects.create_user(username='cliente', password='senha')

        response = self.client.get(reverse('superuser_dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/superuser_dashboard.html')
        self.assertEqual(
            {item['id'] for item in response.context['admin_data']['users']},
            {user.pk, self.admin.pk},
        )
        self.assertEqual(response.context['admin_data']['current_user_id'], self.admin.pk)
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, f'action="{reverse("set_user_active_status")}"')
        self.assertContains(response, 'Bloquear')
        self.assertContains(response, 'Excluir')
        self.assertContains(response, 'user-status-button" disabled')
        self.assertContains(response, 'user-delete-button" disabled')
        self.assertNotContains(response, '/admin/')

    def test_regular_user_cannot_open_admin_dashboard(self):
        user = User.objects.create_user(username='cliente', password='senha')
        self.client.force_login(user)

        response = self.client.get(reverse('superuser_dashboard'))

        self.assertRedirects(response, reverse('dashboard'))

    def test_superuser_can_delete_another_user(self):
        user = User.objects.create_user(username='cliente', password='senha')

        response = self.client.post(
            reverse('delete_user'),
            {'user_id': user.pk},
        )

        self.assertRedirects(response, reverse('superuser_dashboard'))
        self.assertFalse(User.objects.filter(pk=user.pk).exists())
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_superuser_cannot_delete_own_account(self):
        response = self.client.post(
            reverse('delete_user'),
            {'user_id': self.admin.pk},
        )

        self.assertRedirects(response, reverse('superuser_dashboard'))
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_regular_user_cannot_delete_an_account(self):
        user = User.objects.create_user(username='cliente', password='senha')
        self.client.force_login(user)

        response = self.client.post(
            reverse('delete_user'),
            {'user_id': self.admin.pk},
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(pk=self.admin.pk).exists())

    def test_superuser_can_block_and_reactivate_another_user(self):
        user = User.objects.create_user(username='cliente', password='senha')

        blocked_response = self.client.post(
            reverse('set_user_active_status'),
            {'user_id': user.pk, 'is_active': '0'},
        )

        self.assertRedirects(blocked_response, reverse('superuser_dashboard'))
        user.refresh_from_db()
        self.assertFalse(user.is_active)

        reactivated_response = self.client.post(
            reverse('set_user_active_status'),
            {'user_id': user.pk, 'is_active': '1'},
        )

        self.assertRedirects(reactivated_response, reverse('superuser_dashboard'))
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_superuser_cannot_block_own_account(self):
        response = self.client.post(
            reverse('set_user_active_status'),
            {'user_id': self.admin.pk, 'is_active': '0'},
        )

        self.assertRedirects(response, reverse('superuser_dashboard'))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)

    def test_regular_user_cannot_change_account_status(self):
        user = User.objects.create_user(username='cliente', password='senha')
        self.client.force_login(user)

        response = self.client.post(
            reverse('set_user_active_status'),
            {'user_id': self.admin.pk, 'is_active': '0'},
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.admin.refresh_from_db()
        self.assertTrue(self.admin.is_active)


class DashboardDataTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ana', password='senha')
        self.other_user = User.objects.create_user(username='bia', password='senha')
        self.client.force_login(self.user)

    def test_dashboard_renders_empty_user_scoped_data_for_javascript(self):
        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dashboard_data']['transactions'], [])
        self.assertEqual(response.context['dashboard_data']['savings'], [])
        self.assertEqual(response.context['dashboard_data']['goals'], [])
        self.assertContains(response, 'id="dashboard-data"')
        self.assertContains(response, 'js/dashboard.js')

    def test_dashboard_aggregates_only_the_logged_in_users_data(self):
        today = timezone.localdate()
        income_category = Category.objects.create(
            owner=self.user,
            name='Salário',
            kind=Category.INCOME,
        )
        expense_category = Category.objects.create(
            owner=self.user,
            name='Moradia',
            kind=Category.EXPENSE,
        )
        other_category = Category.objects.create(
            owner=self.other_user,
            name='Outros',
            kind=Category.EXPENSE,
        )
        Transaction.objects.create(
            owner=self.user,
            description='Salário',
            kind=Transaction.INCOME,
            amount=Decimal('100.00'),
            date=today,
            category=income_category,
        )
        Transaction.objects.create(
            owner=self.user,
            description='Aluguel',
            kind=Transaction.EXPENSE,
            amount=Decimal('55.00'),
            date=today,
            category=expense_category,
        )
        Transaction.objects.create(
            owner=self.other_user,
            description='Movimentação de outra conta',
            kind=Transaction.EXPENSE,
            amount=Decimal('900.00'),
            date=today,
            category=other_category,
        )
        Mysavings.objects.create(owner=self.user, value=Decimal('25.50'))
        Mysavings.objects.create(owner=self.other_user, value=Decimal('800.00'))
        goal = FinancialGoal.objects.create(
            owner=self.user,
            title='Reserva',
            target_amount=Decimal('100.00'),
            saved_amount=Decimal('25.00'),
            deadline=date(today.year, today.month, 28),
        )

        response = self.client.get(reverse('dashboard'))

        dashboard_data = response.context['dashboard_data']
        self.assertEqual(
            [item['description'] for item in dashboard_data['transactions']],
            ['Aluguel', 'Salário'],
        )
        self.assertEqual(
            [item['amount'] for item in dashboard_data['transactions']],
            [Decimal('55.00'), Decimal('100.00')],
        )
        self.assertEqual(
            dashboard_data['savings'],
            [{'value': Decimal('25.50'), 'kind': Mysavings.DEPOSIT}],
        )
        self.assertEqual(
            [item['title'] for item in dashboard_data['goals']],
            [goal.title],
        )
        self.assertNotContains(response, 'Movimentação de outra conta')

    def test_transaction_rejects_another_users_category(self):
        category = Category.objects.create(
            owner=self.other_user,
            name='Pessoal',
            kind=Category.EXPENSE,
        )
        transaction = Transaction(
            owner=self.user,
            description='Teste',
            kind=Transaction.EXPENSE,
            amount=Decimal('10.00'),
            category=category,
        )

        with self.assertRaisesMessage(ValidationError, 'A categoria deve pertencer ao mesmo usuário.'):
            transaction.full_clean()

    def test_savings_deposit_is_saved_for_logged_in_user(self):
        response = self.client.post(
            reverse('update_savings'),
            {'kind': Mysavings.DEPOSIT, 'amount': '35.75'},
        )

        self.assertRedirects(response, reverse('dashboard'))
        saving = Mysavings.objects.get(owner=self.user)
        self.assertEqual(saving.value, Decimal('35.75'))
        self.assertEqual(saving.kind, Mysavings.DEPOSIT)

    def test_savings_withdrawal_cannot_exceed_available_amount(self):
        Mysavings.objects.create(
            owner=self.user,
            kind=Mysavings.DEPOSIT,
            value=Decimal('20.00'),
        )

        response = self.client.post(
            reverse('update_savings'),
            {'kind': Mysavings.WITHDRAWAL, 'amount': '20.01'},
        )

        self.assertRedirects(response, reverse('dashboard'))
        self.assertEqual(Mysavings.objects.filter(owner=self.user).count(), 1)

    def test_goal_is_created_for_logged_in_user(self):
        response = self.client.post(
            reverse('add_financial_goal'),
            {'title': 'Viagem', 'target_amount': '1500.00'},
        )

        self.assertRedirects(response, reverse('dashboard'))
        goal = FinancialGoal.objects.get(owner=self.user)
        self.assertEqual(goal.title, 'Viagem')
        self.assertEqual(goal.target_amount, Decimal('1500.00'))

