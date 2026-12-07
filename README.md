# Portfólio — Ed Carlos

Sistema completo de portfólio profissional com CMS próprio, analytics e app mobile.

## Stack

- **Backend:** Django 5 + PostgreSQL + Django REST Framework
- **Frontend:** HTML/CSS dark com animações + Vanilla JS
- **Mobile:** React Native + Expo
- **Hospedagem:** PythonAnywhere

---

## Estrutura do projeto

```
portfolio/
├── portfolio/          # Configurações Django
├── apps/
│   ├── core/           # Perfil, configurações, contato
│   ├── projects/       # Projetos
│   ├── skills/         # Skills e certificações
│   ├── experience/     # Experiência profissional
│   ├── analytics/      # Tracking de visitantes + painel admin
│   └── api/            # API REST para o app mobile
├── templates/          # Templates HTML
├── static/css/         # CSS com animações
├── media/              # Uploads (fotos, CV, thumbnails)
└── mobile_app/         # App React Native/Expo
```

---

## Deploy no PythonAnywhere

### 1. Clonar / subir o projeto

```bash
git clone https://github.com/seuusuario/portfolio.git
cd portfolio
```

### 2. Ambiente virtual

```bash
python3.12 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Configurar .env

```bash
cp .env.example .env
# editar .env com suas credenciais
```

### 4. Banco de dados PostgreSQL no PythonAnywhere

No painel do PythonAnywhere > Databases:
- Criar banco PostgreSQL
- Anotar host, usuário e senha
- Atualizar .env com os dados

### 5. Migrations e superusuário

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

### 6. Configurar Web App no PythonAnywhere

- Source code: `/home/seuusuario/portfolio`
- Working directory: `/home/seuusuario/portfolio`
- WSGI file: editar e apontar para `portfolio.wsgi`
- Virtual env: `/home/seuusuario/portfolio/venv`

No arquivo WSGI do PythonAnywhere, adicionar:
```python
import os
import sys
path = '/home/seuusuario/portfolio'
if path not in sys.path:
    sys.path.insert(0, path)
os.environ['DJANGO_SETTINGS_MODULE'] = 'portfolio.settings'
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 7. Static files

Em Static Files no PythonAnywhere:
- URL: `/static/` → Directory: `/home/seuusuario/portfolio/staticfiles`
- URL: `/media/` → Directory: `/home/seuusuario/portfolio/media`

---

## App Mobile

```bash
cd mobile_app
npm install

# Editar o API base URL em PortfolioScreen.js e AdminScreen.js:
# const API = 'https://seuusuario.pythonanywhere.com/api/v1';

npx expo start
```

Para gerar APK:
```bash
npx expo build:android
# ou com EAS Build:
npx eas build --platform android
```

---

## Painel Admin

Acesse: `https://seuusuario.pythonanywhere.com/entrar/`

Seções disponíveis:
- **Dashboard** — analytics completo (visitantes, dispositivos, países, páginas)
- **Perfil** — nome, foto, bio, links, CV
- **Projetos** — CRUD completo com upload de thumbnail
- **Skills** — barras animadas com percentual
- **Experiência** — timeline profissional
- **Mensagens** — formulário de contato recebido

---

## API Endpoints

| Método | Endpoint | Auth | Descrição |
|--------|----------|------|-----------|
| POST | `/api/v1/auth/login/` | Não | Login (retorna token) |
| GET | `/api/v1/profile/` | Não | Dados do perfil |
| GET | `/api/v1/projects/` | Não | Projetos (`?featured=1`) |
| GET | `/api/v1/skills/` | Não | Skills e certificações |
| GET | `/api/v1/experience/` | Não | Experiências |
| POST | `/api/v1/contact/` | Não | Enviar mensagem |
| GET | `/api/v1/analytics/` | Token | Analytics completo |
