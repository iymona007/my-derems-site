import json

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from . import logic
from .models import Language, Note, Sticker, StudyTime, Tag, TestResult, WordCard

User = get_user_model()

# 1x1 px PNG
PNG = (b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89'
       b'\x00\x00\x00\rIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\xa7\x9a\xa0\xa0\x00\x00\x00\x00IEND\xaeB`\x82')


class LogicTests(TestCase):
    def test_normalize_and_answers(self):
        self.assertTrue(logic.is_correct('  OLMA ', 'Olma'))
        self.assertTrue(logic.is_correct('olmaxon', 'olma, olmaxon'))
        self.assertFalse(logic.is_correct('', 'olma'))
        self.assertFalse(logic.is_correct('uy', 'olma'))

    def test_options_are_unique(self):
        options = logic.build_options('Olma', ['Uy', 'OLMA', 'Kitob', 'Muz', 'Uy'])
        self.assertEqual(len(options), 4)
        self.assertEqual(len({logic.normalize(o) for o in options}), 4)


class LearnFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('ali', password='pw12345!')
        self.other = User.objects.create_user('vali', password='pw12345!')
        self.client.login(username='ali', password='pw12345!')

    def add_language(self, name='English', flag='🇬🇧'):
        return self.client.post(reverse('learn_languages'), {'name': name, 'flag': flag})

    def add_words(self, pairs):
        self.add_language() if not Language.objects.filter(user=self.user).exists() else None
        tag = self.ensure_word_tag()
        self.client.post(reverse('learn_add_entry', args=[tag.pk]), {
            'word': [p[0] for p in pairs], 'translation': [p[1] for p in pairs],
            'note': [''] * len(pairs), 'example': [''] * len(pairs)})

    def ensure_word_tag(self):
        self.client.get(reverse('learn_add'))
        return Tag.objects.get(user=self.user, kind='word')

    def test_login_required(self):
        self.client.logout()
        for name in ('learn_home', 'learn_languages', 'learn_words', 'learn_test', 'learn_stickers', 'learn_stats'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 302, name)

    def test_language_crud_and_isolation(self):
        resp = self.add_language()
        lang = Language.objects.get(user=self.user)
        self.assertRedirects(resp, reverse('learn_language', args=[lang.pk]))
        self.assertEqual(self.add_language('english').status_code, 200)  # takror (katta-kichik harf farqsiz)
        self.assertEqual(Language.objects.filter(user=self.user).count(), 1)
        other_lang = Language.objects.create(user=self.other, name='German', flag='🇩🇪')
        self.assertEqual(self.client.get(reverse('learn_language', args=[other_lang.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse('learn_language_delete', args=[other_lang.pk])).status_code, 404)

    def test_pages_render(self):
        self.add_language()
        self.add_words([('Apple', 'Olma'), ('House', 'Uy'), ('Book', 'Kitob'), ('Ice', 'Muz')])
        for name in ('learn_home', 'learn_languages', 'learn_add', 'learn_words', 'learn_notes', 'learn_test',
                     'learn_stickers', 'learn_sticker_new', 'learn_stats'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)

    def test_words_search_sort_toggle_delete(self):
        self.add_words([('Apple', 'Olma'), ('House', 'Uy')])
        self.assertEqual(WordCard.objects.filter(user=self.user).count(), 2)
        resp = self.client.get(reverse('learn_words'), {'q': 'olm', 'sort': 'az'})
        self.assertContains(resp, 'Apple')
        self.assertNotContains(resp, 'House')
        word = WordCard.objects.get(word='Apple')
        self.client.post(reverse('learn_word_toggle', args=[word.pk]))
        word.refresh_from_db()
        self.assertTrue(word.learned)
        self.client.post(reverse('learn_word_delete', args=[word.pk]))
        self.assertFalse(WordCard.objects.filter(pk=word.pk).exists())

    def test_note_with_custom_tag(self):
        self.add_language()
        self.client.post(reverse('learn_add'), {'name': 'Slang'})
        tag = Tag.objects.get(user=self.user, name='Slang')
        self.client.post(reverse('learn_add_entry', args=[tag.pk]), {'title': 'T', 'text': 'Matn'})
        self.assertEqual(Note.objects.get(user=self.user).tag, tag)

    def run_test(self, mode, answers):
        resp = self.client.post(reverse('learn_test_start'), json.dumps({'mode': mode, 'count': 5}),
                                content_type='application/json')
        data = resp.json()
        self.assertTrue(data['ok'], data)
        test = TestResult.objects.get(pk=data['test_id'])
        for q in data['questions']:
            right = next(d['right'] for d in test.details if d['word'] == q['word'])
            given = right if answers == 'right' else 'xato javob'
            ans = self.client.post(reverse('learn_test_answer', args=[test.pk]),
                                   json.dumps({'i': q['i'], 'answer': given}), content_type='application/json').json()
            self.assertEqual(ans['correct'], answers == 'right')
        fin = self.client.post(reverse('learn_test_finish', args=[test.pk])).json()
        self.assertTrue(fin['ok'])
        test.refresh_from_db()
        return test, fin

    def test_choice_test_all_right(self):
        self.add_words([('Apple', 'Olma'), ('House', 'Uy'), ('Book', 'Kitob'), ('Ice', 'Muz')])
        test, fin = self.run_test('choice', 'right')
        self.assertEqual((test.correct, test.total, test.finished), (4, 4, True))
        self.assertEqual(self.client.get(fin['url']).status_code, 200)
        self.assertEqual(WordCard.objects.filter(user=self.user, correct_count=1).count(), 4)

    def test_written_test_case_insensitive_and_wrong(self):
        self.add_words([('Apple', 'Olma')])
        test, _ = self.run_test('written', 'wrong')
        self.assertEqual((test.correct, test.wrong), (0, 1))
        resp = self.client.post(reverse('learn_test_start'), json.dumps({'mode': 'written', 'count': 5}),
                                content_type='application/json').json()
        t2 = TestResult.objects.get(pk=resp['test_id'])
        ans = self.client.post(reverse('learn_test_answer', args=[t2.pk]), json.dumps({'i': 0, 'answer': '  OLMA '}),
                               content_type='application/json').json()
        self.assertTrue(ans['correct'])

    def test_choice_needs_four_words(self):
        self.add_words([('Apple', 'Olma'), ('House', 'Uy')])
        resp = self.client.post(reverse('learn_test_start'), json.dumps({'mode': 'choice', 'count': 5}),
                                content_type='application/json')
        self.assertEqual(resp.status_code, 400)

    def test_other_user_cannot_touch_test(self):
        self.add_words([('Apple', 'Olma')])
        data = self.client.post(reverse('learn_test_start'), json.dumps({'mode': 'written', 'count': 1}),
                                content_type='application/json').json()
        self.client.logout()
        self.client.login(username='vali', password='pw12345!')
        r = self.client.post(reverse('learn_test_answer', args=[data['test_id']]), json.dumps({'i': 0, 'answer': 'x'}),
                             content_type='application/json')
        self.assertEqual(r.status_code, 404)

    def test_sticker_create_edit_delete(self):
        self.add_language()
        img = SimpleUploadedFile('c.png', PNG, content_type='image/png')
        resp = self.client.post(reverse('learn_sticker_new'), {
            'color': 'pink', 'text': 'Good Morning 💜', 'font': 'hand', 'text_color': '#112233',
            'font_size': 24, 'text_x': 40, 'text_y': 60, 'image': img})
        self.assertRedirects(resp, reverse('learn_stickers'))
        st = Sticker.objects.get(user=self.user)
        self.assertTrue(st.image)
        self.assertEqual((st.text_x, st.text_y, st.text_color), (40, 60, '#112233'))
        self.client.post(reverse('learn_sticker_edit', args=[st.pk]), {
            'color': 'blue', 'text': 'Yangi', 'font': 'serif', 'text_color': '#ffffff',
            'font_size': 30, 'text_x': 50, 'text_y': 50, 'remove_image': 'on'})
        st.refresh_from_db()
        self.assertEqual((st.color, st.text, bool(st.image)), ('blue', 'Yangi', False))
        bad = self.client.post(reverse('learn_sticker_new'), {
            'color': 'pink', 'text': 'x', 'font': 'hand', 'text_color': 'red', 'font_size': 99, 'text_x': 50, 'text_y': 50})
        self.assertEqual(bad.status_code, 200)
        self.assertEqual(Sticker.objects.count(), 1)
        self.client.post(reverse('learn_sticker_delete', args=[st.pk]))
        self.assertEqual(Sticker.objects.count(), 0)

    def test_sticker_is_language_scoped(self):
        self.add_language('English')
        self.add_language('German', '🇩🇪')
        langs = list(Language.objects.filter(user=self.user))
        Sticker.objects.create(user=self.user, language=langs[0], text='EN sticker')
        Sticker.objects.create(user=self.user, language=langs[1], text='DE sticker')
        self.client.get(reverse('learn_switch', args=[langs[0].pk]))
        self.assertContains(self.client.get(reverse('learn_stickers')), 'EN sticker')
        self.assertNotContains(self.client.get(reverse('learn_stickers')), 'DE sticker')
        self.client.get(reverse('learn_switch', args=[langs[1].pk]))
        self.assertContains(self.client.get(reverse('learn_stickers')), 'DE sticker')

    def test_heartbeat_and_stats(self):
        self.add_language()
        self.assertEqual(self.client.post(reverse('learn_heartbeat')).status_code, 200)
        self.assertEqual(StudyTime.objects.get(user=self.user).seconds, 15)
        self.assertContains(self.client.get(reverse('learn_stats')), 'chart-data')

    def test_password_change_page(self):
        self.assertEqual(self.client.get(reverse('password_change')).status_code, 200)
