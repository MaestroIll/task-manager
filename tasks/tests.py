from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Task

User = get_user_model()


class BaseTaskTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        self.user1 = User.objects.create_user(username='user1', password='pass1234')
        self.user2 = User.objects.create_user(username='user2', password='pass1234')
        self.task1 = Task.objects.create(owner=self.user1, title='Задача 1', status='todo')
        self.task2 = Task.objects.create(owner=self.user2, title='Задача 2', status='done')


class AuthTests(BaseTaskTestCase):
    def test_redirect_anonymous_to_login(self):
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)

    def test_login_success(self):
        response = self.client.post(reverse('login'), {'username': 'user1', 'password': 'pass1234'})
        self.assertEqual(response.status_code, 302)

    def test_login_failure(self):
        response = self.client.post(reverse('login'), {'username': 'user1', 'password': 'wrong'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Пожалуйста')


class IsolationTests(BaseTaskTestCase):
    def test_list_shows_only_own_tasks(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.get(reverse('tasks:list'))
        self.assertContains(response, 'Задача 1')
        self.assertNotContains(response, 'Задача 2')

    def test_cannot_view_foreign_task(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.get(reverse('tasks:detail', kwargs={'pk': self.task2.pk}))
        self.assertEqual(response.status_code, 404)

    def test_cannot_edit_foreign_task(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.post(
            reverse('tasks:update', kwargs={'pk': self.task2.pk}),
            {'title': 'Хак', 'description': '', 'status': 'todo'}
        )
        self.assertEqual(response.status_code, 404)
        self.task2.refresh_from_db()
        self.assertEqual(self.task2.title, 'Задача 2')


class PaginationTests(BaseTaskTestCase):
    def test_pagination_5_per_page(self):
        self.client.login(username='user1', password='pass1234')
        for i in range(12):
            Task.objects.create(owner=self.user1, title=f'Задача {i}', status='todo')
        response = self.client.get(reverse('tasks:list'))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['page_obj'].has_next())


class CreateTaskTests(BaseTaskTestCase):
    def test_create_task_assigns_owner(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.post(reverse('tasks:create'), {
            'title': 'Новая задача',
            'description': 'Описание',
            'status': 'in_progress',
        })
        self.assertEqual(response.status_code, 302)
        task = Task.objects.get(title='Новая задача')
        self.assertEqual(task.owner, self.user1)


class ValidationTests(BaseTaskTestCase):
    def test_empty_title_rejected(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.post(reverse('tasks:create'), {
            'title': '   ',
            'description': '',
            'status': 'todo',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'title', 'Название не может быть пустым.')

    def test_invalid_status_rejected(self):
        self.client.login(username='user1', password='pass1234')
        response = self.client.post(reverse('tasks:create'), {
            'title': 'Тест',
            'description': '',
            'status': 'invalid_status',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'status', None)  # есть ошибка выбора


class FilterTests(BaseTaskTestCase):
    def test_filter_by_status(self):
        self.client.login(username='user1', password='pass1234')
        Task.objects.create(owner=self.user1, title='В работе', status='in_progress')
        response = self.client.get(reverse('tasks:list') + '?status=in_progress')
        self.assertContains(response, 'В работе')
        self.assertNotContains(response, 'Задача 1')