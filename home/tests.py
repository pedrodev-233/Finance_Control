from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthenticationViewTests(TestCase):
    def test_get_displays_authentication_page(self):
        response = self.client.get(reverse('authentication'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/authentication.html')

    def test_get_displays_registration_page(self):
        response = self.client.get(reverse('register'))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'core/register.html')

    def test_valid_registration_creates_user_and_redirects_to_dashboard(self):
        response = self.client.post(
            reverse('register'),
            {
                'username': 'novo-usuario',
                'password': 'senha-valida',
                'email': 'novo@example.com',
            },
        )

        self.assertTrue(User.objects.filter(username='novo-usuario').exists())
        self.assertRedirects(response, reverse('dashboard'))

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

    def test_superuser_credentials_redirect_to_dashboard(self):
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

        self.assertRedirects(response, reverse('dashboard'))

