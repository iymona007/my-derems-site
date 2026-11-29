from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .advice import ADVICE

User = get_user_model()


class AuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('Ali', password='Str0ng-pass-93')

    def test_login_ignores_case_and_spaces(self):
        for typed in ('Ali', 'ali', ' ALI ', 'aLi'):
            self.client.logout()
            ok = self.client.login(username=typed, password='Str0ng-pass-93')
            self.assertTrue(ok, typed)

    def test_wrong_password_rejected(self):
        self.assertFalse(self.client.login(username='ali', password='boshqa-parol'))

    def test_register_then_login_again(self):
        resp = self.client.post(reverse('register'), {
            'username': 'Vali', 'password1': 'Str0ng-pass-93', 'password2': 'Str0ng-pass-93'})
        self.assertEqual(resp.status_code, 302)
        self.assertTrue(User.objects.filter(username='Vali').exists())
        self.client.get(reverse('logout'))
        self.client.post(reverse('logout'))
        resp = self.client.post(reverse('login'), {'username': 'vali', 'password': 'Str0ng-pass-93'})
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(self.client.get(reverse('home')).context['user'].username, 'Vali')

    def test_register_rejects_same_name_in_other_case(self):
        resp = self.client.post(reverse('register'), {
            'username': 'ALI', 'password1': 'Str0ng-pass-93', 'password2': 'Str0ng-pass-93'})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(User.objects.filter(username__iexact='ali').count(), 1)


class AdviceTests(TestCase):
    def test_advice_page_lists_all_tips(self):
        resp = self.client.get(reverse('advice'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(ADVICE), 15)
        self.assertContains(resp, '40 kun tahajjud namozi')
        self.assertContains(resp, '400 000 marta istig‘for')
        self.assertContains(resp, 'Robbana atina fid-dunya')

    def test_dream_form_has_advice_button_and_modal(self):
        User.objects.create_user('ali', password='Str0ng-pass-93')
        self.client.login(username='ali', password='Str0ng-pass-93')
        resp = self.client.get(reverse('dream_create'))
        self.assertContains(resp, 'id="openAdvice"')
        self.assertContains(resp, 'id="adviceModal"')
        self.assertContains(resp, 'Tavakkul qilish')
