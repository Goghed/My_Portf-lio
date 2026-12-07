from django.db import models


class SkillCategory(models.Model):
    name = models.CharField('Nome da categoria', max_length=100)
    order = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        verbose_name = 'Categoria de skill'
        verbose_name_plural = 'Categorias de skills'
        ordering = ['order']

    def __str__(self):
        return self.name


class Skill(models.Model):
    COLOR_CHOICES = [
        ('violet', 'Violet'),
        ('cyan', 'Cyan'),
        ('green', 'Verde'),
        ('amber', 'Amber'),
        ('pink', 'Rosa'),
    ]

    category = models.ForeignKey(SkillCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='skills')
    name = models.CharField('Nome', max_length=100)
    percentage = models.PositiveIntegerField('Percentual (0-100)', default=80)
    color = models.CharField('Cor da barra', max_length=20, choices=COLOR_CHOICES, default='violet')
    order = models.PositiveIntegerField('Ordem', default=0)
    active = models.BooleanField('Ativo', default=True)

    class Meta:
        verbose_name = 'Skill'
        verbose_name_plural = 'Skills'
        ordering = ['order']

    def __str__(self):
        return f'{self.name} — {self.percentage}%'


class Certification(models.Model):
    name = models.CharField('Nome da certificação', max_length=200)
    issuer = models.CharField('Emissor', max_length=100)
    year = models.PositiveIntegerField('Ano')
    credential_url = models.URLField('URL da credencial', blank=True)
    badge_color = models.CharField('Cor do badge (hex)', max_length=10, default='#8b5cf6')
    badge_image = models.ImageField('Imagem do badge', upload_to='certs/badges/', blank=True, null=True)
    certificate_image = models.ImageField('Imagem do certificado', upload_to='certs/images/', blank=True, null=True)
    order = models.PositiveIntegerField('Ordem', default=0)
    active = models.BooleanField('Ativo', default=True)

    class Meta:
        verbose_name = 'Certificação'
        verbose_name_plural = 'Certificações'
        ordering = ['order']

    def __str__(self):
        return f'{self.name} — {self.issuer} ({self.year})'
