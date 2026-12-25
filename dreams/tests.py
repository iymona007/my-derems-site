from dreams.models import Dream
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


class DuaPageTests(TestCase):
    def setUp(self):
        from .models import Dua
        self.Dua = Dua
        self.user = User.objects.create_user('ali', password='Str0ng-pass-93')
        self.other = User.objects.create_user('vali', password='Str0ng-pass-93')
        self.client.login(username='ali', password='Str0ng-pass-93')

    def payload(self, **kw):
        data = {'title': 'Ilm duosi', 'purpose': 'Ilmimni ziyoda qilish uchun', 'category': 'ilm',
                'arabic': 'رَبِّ زِدْنِي عِلْمًا', 'reading': "Robbi zidniy 'ilma", 'meaning': 'Robbim, ilmimni ziyoda qil',
                'source': ''}
        data.update(kw)
        return data

    def test_main_page_has_all_12_categories_and_presets(self):
        from .duas import CATEGORIES, PRESETS
        resp = self.client.get(reverse('duolar'))
        self.assertEqual(resp.status_code, 200)
        for slug, emoji, name, hue in CATEGORIES:
            self.assertContains(resp, reverse('dua_category', args=[slug]))
        self.assertEqual(self.Dua.objects.filter(key__isnull=False).count(), len(PRESETS))

    def test_each_category_page_lists_its_duas(self):
        from .duas import CATEGORIES, PRESETS
        for slug, *_ in CATEGORIES:
            resp = self.client.get(reverse('dua_category', args=[slug]))
            self.assertEqual(resp.status_code, 200, slug)
            for p in PRESETS:
                if p['category'] == slug and p['arabic']:
                    self.assertContains(resp, p['reading'][:20])
        self.assertEqual(self.client.get('/duolar/yoq-kategoriya/').status_code, 404)

    def test_required_fields_and_purpose(self):
        resp = self.client.post(reverse('dua_add'), self.payload(purpose=''))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.Dua.objects.filter(user=self.user).count(), 0)
        resp = self.client.post(reverse('dua_add'), self.payload(title=''))
        self.assertEqual(self.Dua.objects.filter(user=self.user).count(), 0)
        resp = self.client.post(reverse('dua_add'), self.payload(arabic='', reading='', meaning=''))
        self.assertEqual(self.Dua.objects.filter(user=self.user).count(), 0)

    def test_added_dua_appears_in_chosen_category_and_survives_reload(self):
        resp = self.client.post(reverse('dua_add'), self.payload())
        dua = self.Dua.objects.get(user=self.user)
        self.assertRedirects(resp, f"{reverse('dua_category', args=['ilm'])}#dua-{dua.pk}", fetch_redirect_response=False)
        for _ in range(2):  # sahifa yangilanganda ham turadi
            page = self.client.get(reverse('dua_category', args=['ilm']))
            self.assertContains(page, 'Ilmimni ziyoda qilish uchun')
        self.assertNotContains(self.client.get(reverse('dua_category', args=['rizq'])), 'Ilmimni ziyoda qilish uchun')

    def test_private_by_default_and_public_when_chosen(self):
        self.client.post(reverse('dua_add'), self.payload(purpose='DCP kasalligidan shifo topish uchun', category='sogayish'))
        self.client.logout()
        self.client.login(username='vali', password='Str0ng-pass-93')
        self.assertNotContains(self.client.get(reverse('dua_category', args=['sogayish'])), 'DCP kasalligidan')
        self.client.logout()
        self.client.login(username='ali', password='Str0ng-pass-93')
        self.client.post(reverse('dua_add'), self.payload(purpose='Ommaviy maqsad', category='ilm', is_public='on'))
        self.client.logout()
        self.client.login(username='vali', password='Str0ng-pass-93')
        self.assertContains(self.client.get(reverse('dua_category', args=['ilm'])), 'Ommaviy maqsad')

    def test_edit_and_delete_only_own(self):
        self.client.post(reverse('dua_add'), self.payload())
        dua = self.Dua.objects.get(user=self.user)
        self.client.post(reverse('dua_edit', args=[dua.pk]), self.payload(purpose='Yangi maqsad', category='orzu'))
        dua.refresh_from_db()
        self.assertEqual((dua.purpose, dua.category), ('Yangi maqsad', 'orzu'))
        self.client.logout()
        self.client.login(username='vali', password='Str0ng-pass-93')
        self.assertEqual(self.client.get(reverse('dua_edit', args=[dua.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('dua_delete', args=[dua.pk])).status_code, 404)
        self.client.logout()
        self.client.login(username='ali', password='Str0ng-pass-93')
        self.client.post(reverse('dua_delete', args=[dua.pk]))
        self.assertFalse(self.Dua.objects.filter(pk=dua.pk).exists())

    def test_presets_cannot_be_edited_or_deleted(self):
        self.client.get(reverse('duolar'))
        preset = self.Dua.objects.filter(key__isnull=False).first()
        self.assertEqual(self.client.get(reverse('dua_edit', args=[preset.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('dua_delete', args=[preset.pk])).status_code, 404)

    def test_favorites_toggle_and_page(self):
        self.client.get(reverse('duolar'))
        preset = self.Dua.objects.filter(key='kursiy').get()
        r = self.client.post(reverse('dua_favorite', args=[preset.pk]), HTTP_X_REQUESTED_WITH='fetch').json()
        self.assertEqual((r['favorite'], r['total']), (True, 1))
        self.assertContains(self.client.get(reverse('dua_favorites')), 'Oyatul Kursiy')
        r = self.client.post(reverse('dua_favorite', args=[preset.pk]), HTTP_X_REQUESTED_WITH='fetch').json()
        self.assertEqual((r['favorite'], r['total']), (False, 0))
        self.assertNotContains(self.client.get(reverse('dua_favorites')), 'Oyatul Kursiy')

    def test_cannot_favorite_someone_elses_private_dua(self):
        self.client.post(reverse('dua_add'), self.payload())
        dua = self.Dua.objects.get(user=self.user)
        self.client.logout()
        self.client.login(username='vali', password='Str0ng-pass-93')
        self.assertEqual(self.client.post(reverse('dua_favorite', args=[dua.pk])).status_code, 404)

    def test_search_across_fields_and_apostrophes(self):
        r = self.client.get(reverse('duolar'), {'q': 'shifo'})
        self.assertContains(r, 'Shifo duosi')
        r = self.client.get(reverse('duolar'), {'q': "o'zga shifo"})  # ASCII apostrof, matnda ‘ bor
        self.assertContains(r, 'Shifo duosi')
        r = self.client.get(reverse('duolar'), {'q': 'zzzxxx'})
        self.assertContains(r, 'ta natija')
        r = self.client.get(reverse('dua_category', args=['rizq']), {'q': 'halol'})
        self.assertContains(r, 'Halol rizq duosi')
        self.assertNotContains(r, 'Muso alayhissalomning')

    def test_anonymous_can_read_but_not_add(self):
        self.client.logout()
        self.assertEqual(self.client.get(reverse('duolar')).status_code, 200)
        self.assertEqual(self.client.get(reverse('dua_add')).status_code, 302)
        self.assertEqual(self.client.get(reverse('dua_favorites')).status_code, 302)


PNG_1PX = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
           b'\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7\x9a\xa0\xa0\x00\x00\x00\x00IEND\xaeB`\x82')


class GratitudeTests(TestCase):
    def setUp(self):
        from .models import Gratitude
        self.Gratitude = Gratitude
        self.user = User.objects.create_user('ali', password='Str0ng-pass-93')
        self.other = User.objects.create_user('vali', password='Str0ng-pass-93')
        self.client.login(username='ali', password='Str0ng-pass-93')

    def img(self, name='a.png'):
        from django.core.files.uploadedfile import SimpleUploadedFile
        return SimpleUploadedFile(name, PNG_1PX, content_type='image/png')

    def data(self, **kw):
        d = {'title': 'Sog‘lik uchun', 'text': 'Alhamdulillah', 'date': '2026-03-15', 'time': '07:45'}
        d.update(kw)
        return d

    def test_login_required(self):
        self.client.logout()
        for name in ('gratitude_list', 'gratitude_add'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302)

    def test_add_with_many_pictures_and_exact_datetime(self):
        resp = self.client.post(reverse('gratitude_add'), {**self.data(), 'images': [self.img(f'{i}.png') for i in range(15)]})
        self.assertRedirects(resp, reverse('gratitude_list'))
        g = self.Gratitude.objects.get(user=self.user)
        self.assertEqual(g.images.count(), 15)
        from django.utils import timezone
        local = timezone.localtime(g.happened_at)
        self.assertEqual((local.year, local.month, local.day, local.hour, local.minute), (2026, 3, 15, 7, 45))
        page = self.client.get(reverse('gratitude_list'))
        self.assertContains(page, '15.03.2026')
        self.assertContains(page, '07:45')
        self.assertContains(page, 'Mart')

    def test_unlimited_text_length(self):
        long_text = 'Shukr. ' * 5000
        self.client.post(reverse('gratitude_add'), self.data(text=long_text))
        self.assertEqual(len(self.Gratitude.objects.get().text), len(long_text))

    def test_needs_text_or_picture(self):
        resp = self.client.post(reverse('gratitude_add'), self.data(title='', text=''))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.Gratitude.objects.count(), 0)
        self.client.post(reverse('gratitude_add'), {**self.data(title='', text=''), 'images': [self.img()]})
        self.assertEqual(self.Gratitude.objects.count(), 1)

    def test_invalid_date_time_rejected(self):
        resp = self.client.post(reverse('gratitude_add'), self.data(date='2026-13-45', time='25:99'))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(self.Gratitude.objects.count(), 0)

    def test_filters_by_year_month_and_search(self):
        for date, text in [('2025-01-10', 'Yanvar shukri'), ('2026-03-15', 'Mart shukri'), ('2026-04-02', 'Aprel shukri')]:
            self.client.post(reverse('gratitude_add'), self.data(date=date, text=text))
        r = self.client.get(reverse('gratitude_list'), {'year': 2026})
        self.assertContains(r, 'Mart shukri'); self.assertContains(r, 'Aprel shukri'); self.assertNotContains(r, 'Yanvar shukri')
        r = self.client.get(reverse('gratitude_list'), {'year': 2026, 'month': 4})
        self.assertContains(r, 'Aprel shukri'); self.assertNotContains(r, 'Mart shukri')
        r = self.client.get(reverse('gratitude_list'), {'q': 'yanvar'})
        self.assertContains(r, 'Yanvar shukri'); self.assertNotContains(r, 'Mart shukri')
        content = self.client.get(reverse('gratitude_list')).content.decode()
        self.assertLess(content.index('Aprel shukri'), content.index('Mart shukri'))  # yangisi tepada

    def test_edit_changes_time_removes_and_adds_pictures(self):
        self.client.post(reverse('gratitude_add'), {**self.data(), 'images': [self.img('1.png'), self.img('2.png')]})
        g = self.Gratitude.objects.get()
        first = g.images.first()
        resp = self.client.post(reverse('gratitude_edit', args=[g.pk]), {
            **self.data(text='Yangilandi', date='2026-05-01', time='21:10'), 'remove_image': [first.pk], 'images': [self.img('3.png')]})
        self.assertRedirects(resp, reverse('gratitude_list'))
        g.refresh_from_db()
        self.assertEqual(g.text, 'Yangilandi')
        self.assertEqual(g.images.count(), 2)
        self.assertFalse(g.images.filter(pk=first.pk).exists())
        from django.utils import timezone
        self.assertEqual((timezone.localtime(g.happened_at).month, timezone.localtime(g.happened_at).hour), (5, 21))

    def test_privacy_between_users(self):
        self.client.post(reverse('gratitude_add'), self.data(text='Faqat men ko‘raman'))
        g = self.Gratitude.objects.get()
        self.client.logout()
        self.client.login(username='vali', password='Str0ng-pass-93')
        self.assertNotContains(self.client.get(reverse('gratitude_list')), 'Faqat men')
        self.assertEqual(self.client.get(reverse('gratitude_edit', args=[g.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('gratitude_delete', args=[g.pk])).status_code, 404)

    def test_delete(self):
        self.client.post(reverse('gratitude_add'), {**self.data(), 'images': [self.img()]})
        g = self.Gratitude.objects.get()
        self.client.post(reverse('gratitude_delete', args=[g.pk]))
        self.assertFalse(self.Gratitude.objects.exists())


class GoalTests(TestCase):
    def test_goal_flow_is_private(self):
        owner = User.objects.create_user('g1', password='x-Pass-12345')
        other = User.objects.create_user('g2', password='x-Pass-12345')
        self.client.force_login(owner)
        self.client.post(reverse('goal_add'), {'title': 'Kitob'})
        goal = owner.goals.get()
        self.client.post(reverse('goal_toggle', args=[goal.pk]))
        goal.refresh_from_db()
        self.assertTrue(goal.done)
        self.client.post(reverse('step_add', args=[goal.pk]), {'text': 'Birinchi qadam'})
        step = goal.steps.get()
        self.client.post(reverse('step_toggle', args=[step.pk]))
        step.refresh_from_db()
        self.assertTrue(step.done)
        self.client.force_login(other)
        self.assertEqual(self.client.post(reverse('step_delete', args=[step.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse('goal_edit', args=[goal.pk])).status_code, 404)


class DreamBoardTests(TestCase):
    def test_board_shows_only_own_dreams(self):
        me = User.objects.create_user('b1', password='x-Pass-12345')
        other = User.objects.create_user('b2', password='x-Pass-12345')
        Dream.objects.create(user=me, title='Mening orzum', description='a')
        Dream.objects.create(user=other, title='Begona orzu', description='b')
        self.client.force_login(me)
        response = self.client.get(reverse('dream_board'))
        self.assertContains(response, 'Mening orzum')
        self.assertNotContains(response, 'Begona orzu')
