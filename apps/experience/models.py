from django.db import models


class Experience(models.Model):
    TYPE_CHOICES = [
        ('work', 'Trabalho'),
        ('education', 'Educação'),
        ('freelance', 'Freelance'),
        ('project', 'Projeto pessoal'),
    ]

    COLOR_CHOICES = [
        ('violet', '#8b5cf6'),
        ('cyan', '#06b6d4'),
        ('green', '#10b981'),
        ('amber', '#f59e0b'),
    ]

    type = models.CharField('Tipo', max_length=20, choices=TYPE_CHOICES, default='work')
    role = models.CharField('Cargo / Função', max_length=200)
    company = models.CharField('Empresa / Instituição', max_length=200)
    location = models.CharField('Local', max_length=100, blank=True)
    description = models.TextField('Descrição', blank=True)
    start_date = models.DateField('Início')
    end_date = models.DateField('Fim', null=True, blank=True)
    current = models.BooleanField('Emprego atual', default=False)
    color = models.CharField('Cor na timeline', max_length=10, choices=COLOR_CHOICES, default='violet')
    order = models.PositiveIntegerField('Ordem', default=0)
    active = models.BooleanField('Ativo', default=True)

    class Meta:
        verbose_name = 'Experiência'
        verbose_name_plural = 'Experiências'
        ordering = ['order', '-start_date']

    def __str__(self):
        return f'{self.role} @ {self.company}'

    def get_period(self):
        start = self.start_date.strftime('%Y')
        if self.current:
            return f'{start} — presente'
        if self.end_date:
            return f'{start} — {self.end_date.strftime("%Y")}'
        return start
