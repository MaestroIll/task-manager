from django.db import models
from django.conf import settings
from django.urls import reverse


class Task(models.Model):
    STATUS_CHOICES = [
        ('todo', 'Новая'),
        ('in_progress', 'В работе'),
        ('done', 'Выполнена'),
    ]

    def get_absolute_url(self):
        return reverse('tasks:detail', kwargs={'pk': self.pk})

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tasks',
        verbose_name='Владелец',
    )
    title = models.CharField('Название', max_length=150)
    description = models.TextField('Описание', blank=True)
    status = models.CharField(
        'Статус',
        max_length=20,
        choices=STATUS_CHOICES,
        default='todo',
    )
    created_at = models.DateTimeField('Создано', auto_now_add=True)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    

    class Meta:
        ordering = ['-created_at', '-id']
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'

    def __str__(self):
        return self.title

    def get_status_display_name(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)