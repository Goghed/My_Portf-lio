from django.db import models


class Project(models.Model):
    CATEGORY_CHOICES = [
        ('security', 'Segurança Eletrônica'),
        ('web', 'Desenvolvimento Web'),
        ('mobile', 'Mobile'),
        ('ai', 'Inteligência Artificial'),
        ('devops', 'DevOps / Infra'),
        ('other', 'Outro'),
    ]

    title = models.CharField('Título', max_length=200)
    slug = models.SlugField(unique=True)
    category = models.CharField('Categoria', max_length=30, choices=CATEGORY_CHOICES, default='web')
    short_description = models.CharField('Descrição curta', max_length=200)
    description = models.TextField('Descrição completa')
    tech_stack = models.CharField('Stack (separado por vírgula)', max_length=300, help_text='Ex: Django,Python,PostgreSQL')
    thumbnail = models.ImageField('Thumbnail', upload_to='projects/thumbnails/', blank=True, null=True)
    github_url = models.URLField('GitHub', blank=True)
    live_url = models.URLField('URL em produção', blank=True)
    featured = models.BooleanField('Destaque na home', default=False)
    order = models.PositiveIntegerField('Ordem de exibição', default=0)
    active = models.BooleanField('Ativo', default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Projeto'
        verbose_name_plural = 'Projetos'
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    def get_stack_list(self):
        return [t.strip() for t in self.tech_stack.split(',') if t.strip()]


class ProjectImage(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('Imagem', upload_to='projects/gallery/')
    caption = models.CharField('Legenda', max_length=200, blank=True)
    order = models.PositiveIntegerField('Ordem', default=0)

    class Meta:
        ordering = ['order']
