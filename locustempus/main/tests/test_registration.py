"""Tests for the Custom Registration views"""
import re

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls.base import reverse


class CustomRegistrationTest(TestCase):
    def test_register(self):
        url = reverse('django_registration_register', args=[])

        # https://en.wikipedia.org/wiki/Muhammad_al-Idrisi
        data = {
            'first_name': 'Muhammad',
            'last_name': 'al-Idrisi',
            'username': 'al-idrisi',
            'email': 'alidrisi@cartographer.org',
            'password1': 'test',
            'password2': 'test'
        }

        response = self.client.post(url, data)
        self.assertEqual(response.status_code, 302)

        user = User.objects.get(username='al-idrisi')
        self.assertEqual(user.first_name, 'Muhammad')
        self.assertEqual(user.last_name, 'al-Idrisi')
        self.assertEqual(user.email, 'alidrisi@cartographer.org')
        self.assertFalse(user.is_active)

        # Follow the emailed link, then submit the confirmation form
        link = re.search(r'https://[^/]+(\S+)', mail.outbox[0].body).group(1)
        response = self.client.get(link)
        key = response.context['form']['activation_key'].value()
        self.assertContains(response, 'Activate my account')

        response = self.client.post(
            reverse('django_registration_activate'), {'activation_key': key})
        self.assertRedirects(
            response, reverse('django_registration_activation_complete'))
        user.refresh_from_db()
        self.assertTrue(user.is_active)
