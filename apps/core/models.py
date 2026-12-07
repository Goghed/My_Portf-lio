from django.db import models


class SiteSettings(models.Model):
    owner_name = models.CharField('Nome completo', max_length=100, default='Ed Carlos')
    professional_title = models.CharField('Título profissional (PT)', max_length=200, default='Desenvolvedor Python · Segurança Eletrônica')
    professional_title_en = models.CharField('Título profissional (EN)', max_length=200, blank=True)
    professional_title_es = models.CharField('Título profissional (ES)', max_length=200, blank=True)
    bio = models.TextField('Bio / Sobre mim (PT)', blank=True)
    bio_en = models.TextField('Bio / Sobre mim (EN)', blank=True)
    bio_es = models.TextField('Bio / Sobre mim (ES)', blank=True)
    city = models.CharField('Cidade', max_length=100, blank=True, default='Salto, SP')
    country = models.CharField('País', max_length=100, blank=True, default='Brasil')
    email = models.EmailField('Email de contato', blank=True)
    phone = models.CharField('Telefone', max_length=20, blank=True)
    github_url = models.URLField('GitHub', blank=True)
    linkedin_url = models.URLField('LinkedIn', blank=True)
    cv_file = models.FileField('Currículo PDF', upload_to='cv/', blank=True, null=True)
    profile_photo = models.ImageField('Foto de perfil', upload_to='profile/', blank=True, null=True)
    available_for_work = models.BooleanField('Disponível para projetos', default=True)
    years_experience = models.PositiveIntegerField('Anos de experiência', default=8)
    projects_count = models.PositiveIntegerField('Projetos entregues', default=12)
    meta_description = models.TextField('Meta descrição (SEO)', blank=True, max_length=160)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Configurações do site'
        verbose_name_plural = 'Configurações do site'

    def __str__(self):
        return f'Configurações — {self.owner_name}'

    @classmethod
    def get_settings(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class ContactMessage(models.Model):
    name = models.CharField('Nome', max_length=100)
    email = models.EmailField('Email')
    subject = models.CharField('Assunto', max_length=200)
    message = models.TextField('Mensagem')
    read = models.BooleanField('Lida', default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Mensagem de contato'
        verbose_name_plural = 'Mensagens de contato'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} — {self.subject}'
