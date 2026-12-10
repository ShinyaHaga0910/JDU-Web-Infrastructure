"""Verify and unpack the provided app; optionally fetch signed wheels. Does not install or configure."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import urllib.request

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
APP_HASH = '212cc8faf7a37bf0b3227de69993f5e2c5fa4e403b9b815ce280bf408dd53d24'
CONFIGURATION_BASE_SHA256 = '427db320d4e6d700e296d6614b3b69ac26ae980bd11aab82afeb3b5dcece42e3'
DJANGO_SETTINGS_BASE_SHA256 = 'f8fc646989ba544d2c73d85643ad28638705a7c02c5a2e94301d598bc0ebc83b'

ADMIN_PASSWORD_INPUT = 'catalog/management/password_input.py'


def previous_classroom_configuration(raw):
    """Return the four-character classroom variant of the signed configuration."""
    if hashlib.sha256(raw).hexdigest() != CONFIGURATION_BASE_SHA256:
        raise ValueError('Unrecognized base configuration; no policy change applied')
    before = b"len(config['DB_PASSWORD']) < 16"
    if raw.count(before) != 1:
        raise ValueError('Unrecognized password policy')
    return raw.replace(before, b"len(config['DB_PASSWORD']) < 4")


def classroom_configuration(raw):
    """Allow reuse between DB roles while still confirming each password entry."""
    previous = previous_classroom_configuration(raw)
    before = (b"    if first != second or (phase == 'setup' and first == config['DB_PASSWORD']):\n"
              b"        raise ValueError('Password confirmation differs or setup/runtime passwords are identical')")
    if previous.count(before) != 1:
        raise ValueError('Unrecognized password confirmation')
    after = (b"    if first != second:\n"
             b"        print('CATALOG_CONFIGURATION_STOPPED=PasswordConfirmationMismatch')\n"
             b"        raise SystemExit(2)")
    return previous.replace(before, after)


def password_overlays(files):
    """Map verified app files to their classroom bytes and approved predecessors."""
    configuration = files['configuration.py']
    name = 'jdu_catalog/settings.py'
    django_settings = files[name]
    before = b"required('DB_PASSWORD',16)"
    if hashlib.sha256(django_settings).hexdigest() != DJANGO_SETTINGS_BASE_SHA256 or django_settings.count(before) != 1:
        raise ValueError('Unrecognized Django DB password policy')
    previous_settings = django_settings.replace(before, b"required('DB_PASSWORD',4)")
    start = previous_settings.index(b'AUTH_PASSWORD_VALIDATORS=')
    end = previous_settings.index(b'LANGUAGE_CODE=', start)
    classroom_settings = previous_settings[:start] + (
        b"AUTH_PASSWORD_VALIDATORS=[\n"
        b"    {'NAME':'django.contrib.auth.password_validation.MinimumLengthValidator','OPTIONS':{'min_length':4}}]\n"
    ) + previous_settings[end:]
    password_input = files[ADMIN_PASSWORD_INPUT]
    if hashlib.sha256(password_input).hexdigest() != 'b46f26c1a22ba4c5537652d45e6b125836c0235806e1d71310ea204862ff86bb':
        raise ValueError('Unrecognized admin password input')
    return {
        'configuration.py': (classroom_configuration(configuration),
                             (configuration, previous_classroom_configuration(configuration))),
        name: (classroom_settings, (django_settings, previous_settings)),
        ADMIN_PASSWORD_INPUT: (password_input.replace(b'12 or more characters', b'4 or more characters'),
                               (password_input,)),
    }


CATALOG_MESSAGES = {
    '言語': ('Язык', 'Til'),
    'JDU 備品管理': ('JDU · Управление оборудованием', 'JDU · Jihozlarni boshqarish'),
    'JDU 備品カタログ': ('JDU · Каталог оборудования', 'JDU · Jihozlar katalogi'),
    '備品管理': ('Управление оборудованием', 'Jihozlarni boshqarish'),
    '備品一覧': ('Список оборудования', 'Jihozlar ro‘yxati'),
    '一覧へ移動': ('Перейти к списку', 'Ro‘yxatga o‘tish'),
    '公開中の備品を閲覧できます。': ('Здесь можно посмотреть открытые записи.', 'Bu yerda ochiq jihozlar ro‘yxatini ko‘rish mumkin.'),
    '閲覧専用': ('Только просмотр', 'Faqat ko‘rish'),
    '公開中の備品': ('Открытые записи', 'Ochiq jihozlar'),
    '表が収まらない場合は、左右にスクロールできます。': ('Если таблица не помещается, прокрутите её по горизонтали.', 'Jadval sig‘masa, uni yon tomonga suring.'),
    '公開備品一覧': ('Список открытых записей', 'Ochiq jihozlar ro‘yxati'),
    '備品コード・名前・数量・保管場所・説明': ('Код, название, количество, место хранения и описание', 'Kod, nom, miqdor, saqlash joyi va tavsif'),
    '備品コード': ('Код', 'Jihoz kodi'),
    '備品名': ('Название', 'Jihoz nomi'),
    '数量': ('Количество', 'Miqdor'),
    '保管場所': ('Место хранения', 'Saqlash joyi'),
    '説明': ('Описание', 'Tavsif'),
    '公開する': ('Опубликовать', 'Ochiq'),
    '作成日時': ('Дата создания', 'Yaratilgan vaqt'),
    '更新日時': ('Дата изменения', 'Yangilangan vaqt'),
    '備品': ('Оборудование', 'Jihozlar'),
    '現在、公開中の備品はありません。': ('Сейчас открытых записей нет.', 'Hozir ochiq jihozlar yo‘q.'),
    '授業用の架空の備品データです。': ('Вымышленные данные об оборудовании для занятий.', 'Dars uchun o‘ylab topilgan jihozlar ma’lumotlari.'),
    'ログアウト': ('Выйти', 'Chiqish'),
    'Log in': ('Войти', 'Kirish'),
    'username': ('имя пользователя', 'foydalanuvchi nomi'),
    'Username': ('Имя пользователя', 'Foydalanuvchi nomi'),
    'Password': ('Пароль', 'Parol'),
    'Home': ('Главная', 'Bosh sahifa'),
    'Welcome,': ('Здравствуйте,', 'Xush kelibsiz,'),
    'Recent actions': ('Недавние действия', 'So‘nggi amallar'),
    'My actions': ('Мои действия', 'Mening amallarim'),
    'None available': ('Действий пока нет', 'Hozircha amallar yo‘q'),
    'Add': ('Добавить', 'Qo‘shish'),
    'Change': ('Изменить', 'O‘zgartirish'),
    'View': ('Просмотреть', 'Ko‘rish'),
    'Save': ('Сохранить', 'Saqlash'),
    'Save and add another': ('Сохранить и добавить ещё', 'Saqlash va yana qo‘shish'),
    'Save and continue editing': ('Сохранить и продолжить редактирование', 'Saqlash va tahrirlashni davom ettirish'),
    'Add %(name)s': ('Добавить: %(name)s', 'Qo‘shish: %(name)s'),
    'Change %s': ('Изменить: %s', 'O‘zgartirish: %s'),
    'Select %s to change': ('Выберите запись для изменения: %s', 'O‘zgartiriladigan yozuvni tanlang: %s'),
    'Please enter the correct %(username)s and password for a staff account. Note that both fields may be case-sensitive.': (
        'Введите правильное имя пользователя и пароль сотрудника. Учитывайте регистр символов.',
        'Xodim hisobining foydalanuvchi nomi va parolini to‘g‘ri kiriting. Katta va kichik harflarga e’tibor bering.'),
}
LANGUAGE_MIDDLEWARE = """

CATALOG_LANGUAGES = (('ja', '日本語'), ('ru', 'Русский'), ('uz', 'O‘zbekcha'))
LANGUAGE_CODES = dict(CATALOG_LANGUAGES)
LANGUAGE_COOKIE = 'jdu_catalog_language'


class CatalogLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        selected = request.GET.get('lang') if request.method in ('GET', 'HEAD') else None
        saved = request.COOKIES.get(LANGUAGE_COOKIE)
        active = selected if selected in LANGUAGE_CODES else saved
        if active not in LANGUAGE_CODES:
            active = settings.LANGUAGE_CODE
        if 'lang' in request.GET:
            request.GET = request.GET.copy()
            request.GET.pop('lang')
        request.LANGUAGE_CODE = active
        with translation.override(active):
            response = self.get_response(request)
        response.setdefault('Content-Language', active)
        patch_vary_headers(response, ('Cookie',))
        if selected in LANGUAGE_CODES and selected != saved:
            response.set_cookie(LANGUAGE_COOKIE, selected, max_age=180 * 86400,
                                httponly=True, secure=request.is_secure(), samesite='Lax')
        return response


def catalog_languages(request):
    options = []
    for code, label in CATALOG_LANGUAGES:
        query = request.GET.copy()
        query['lang'] = code
        options.append((code, label, '?' + query.urlencode()))
    return {'catalog_languages': options}
"""
PREVIOUS_LANGUAGE_NAV = """{% load i18n %}
<nav aria-label="{% translate '言語' %}">
  {% for code, label, href in catalog_languages %}
    <a href="{{ href }}" lang="{{ code }}" hreflang="{{ code }}"{% if code == request.LANGUAGE_CODE %} aria-current="true"{% endif %}>{{ label }}</a>
  {% endfor %}
</nav>
"""


LANGUAGE_NAV = """{% load i18n %}
<nav class="catalog-language" aria-labelledby="catalog-language-label">
  <span id="catalog-language-label">{% if request.LANGUAGE_CODE == 'ja' %}表示言語{% else %}{% translate '言語' %}{% endif %}</span>
  <div class="catalog-language-options">
    {% for code, label, href in catalog_languages %}
      <a href="{{ href }}" lang="{{ code }}" hreflang="{{ code }}"{% if code == request.LANGUAGE_CODE %} aria-current="true"{% endif %}>{{ label }}</a>
    {% endfor %}
  </div>
</nav>
"""
LANGUAGE_STYLE = """<style>
#branding { flex-wrap: wrap; gap: .5rem 1rem; }
nav.catalog-language {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: .35rem .7rem;
  max-inline-size: 100%;
  padding: .4rem .65rem;
  border: 1px solid #9aafbc;
  border-radius: .6rem;
  background: #eef5f8;
  color: #183548;
  font: 600 .875rem/1.45 system-ui, sans-serif;
}
.catalog-language-options { display: flex; flex-wrap: wrap; gap: .3rem; }
nav.catalog-language a:any-link,
#header nav.catalog-language a:any-link {
  display: inline-flex;
  align-items: center;
  min-block-size: 44px;
  padding-inline: .65rem;
  border: 1px solid #657f8f;
  border-radius: .4rem;
  background: #fff;
  color: #183548;
  white-space: nowrap;
}
nav.catalog-language a[aria-current],
#header nav.catalog-language a[aria-current] {
  background: #183548;
  color: #fff;
  font-weight: 800;
  text-decoration: underline;
  text-underline-offset: .18em;
}
nav.catalog-language a:hover,
#header nav.catalog-language a:hover { text-decoration: underline; }
nav.catalog-language a:focus-visible { outline: 2px solid #913600; outline-offset: 2px; }
@media (forced-colors: active) {
  nav.catalog-language a[aria-current] { border-color: Highlight; }
}
</style>
"""


def message_catalog(language, column):
    """Generate a GNU gettext catalog using the UTF-8 source strings above."""
    messages = {b'': f'Content-Type: text/plain; charset=UTF-8\nLanguage: {language}\n'.encode()}
    messages.update((key.encode(), values[column].encode()) for key, values in CATALOG_MESSAGES.items())
    pairs = sorted(messages.items())
    count = len(pairs)
    source_offset = 28
    translation_offset = source_offset + count * 8
    strings_offset = translation_offset + count * 8

    def table(strings, offset):
        entries, data = bytearray(), bytearray()
        for value in strings:
            entries += struct.pack('<2I', len(value), offset + len(data))
            data += value + b'\0'
        return entries, data

    source, source_data = table((key for key, _ in pairs), strings_offset)
    translations, translation_data = table((value for _, value in pairs), strings_offset + len(source_data))
    header = struct.pack('<7I', 0x950412de, 0, count, source_offset, translation_offset, 0, 0)
    return bytes(header + source + translations + source_data + translation_data)


CATALOG_DELETE_UPGRADE = r"""\set ON_ERROR_STOP on
-- Add the two application-level permissions to existing, configured profiles.
DO $upgrade$
DECLARE
 runtime_role name;
 admin_name name;
 admin_id bigint;
 delete_permission integer;
BEGIN
 CASE current_database()
   WHEN 'jdu_catalog_practice' THEN
     runtime_role := 'catalog_practice_app';
     admin_name := 'practice_admin';
   WHEN 'jdu_catalog' THEN
     runtime_role := 'catalog_app';
     admin_name := 'lab_admin';
   ELSE RAISE EXCEPTION 'Unrecognized catalog database';
 END CASE;
 IF to_regclass('public.catalog_item') IS NULL OR to_regclass('public.auth_user_user_permissions') IS NULL
    OR to_regclass('public.auth_permission') IS NULL OR to_regclass('public.django_content_type') IS NULL
    OR to_regrole(runtime_role) IS NULL THEN
   RETURN;
 END IF;
 IF NOT (has_table_privilege(runtime_role, 'public.catalog_item', 'SELECT')
     AND has_table_privilege(runtime_role, 'public.catalog_item', 'INSERT')
     AND has_table_privilege(runtime_role, 'public.catalog_item', 'UPDATE')) THEN
   RETURN;
 END IF;
 SELECT id INTO admin_id FROM public.auth_user
 WHERE username = admin_name AND is_active AND is_staff AND NOT is_superuser;
 IF admin_id IS NULL THEN RETURN; END IF;
 SELECT p.id INTO STRICT delete_permission FROM public.auth_permission AS p
 JOIN public.django_content_type AS ct ON ct.id = p.content_type_id
 WHERE ct.app_label = 'catalog' AND ct.model = 'item' AND p.codename = 'delete_item';
 EXECUTE format('GRANT DELETE ON TABLE public.catalog_item TO %I', runtime_role);
 INSERT INTO public.auth_user_user_permissions (user_id, permission_id)
 VALUES (admin_id, delete_permission) ON CONFLICT (user_id, permission_id) DO NOTHING;
END;
$upgrade$;
"""


def add_catalog_delete(files, overlays):
    admin = 'catalog/admin.py'
    original_admin = overlays[admin][0]
    updated = original_admin.replace(b'\n    def has_delete_permission(self,request,obj=None):return False\n', b'')
    overlays[admin] = updated, (files[admin], original_admin)

    create = 'catalog/management/commands/create_lab_admin.py'
    original_create = files[create]
    updated = original_create.replace(
        b"'view_item','add_item','change_item'", b"'view_item','add_item','change_item','delete_item'",
    ).replace(b'permissions.count()!=3', b'permissions.count()!=4').replace(
        b'view/add/change', b'view/add/change/delete',
    ).replace(b'no delete or user-management rights', b'no user-management rights')
    overlays[create] = updated, (original_create,)

    grants = 'sql/03_runtime_grants.sql'
    original_grants = files[grants]
    updated = original_grants.replace(
        b'GRANT SELECT,INSERT,UPDATE ON public.catalog_item',
        b'GRANT SELECT,INSERT,UPDATE,DELETE ON public.catalog_item',
    )
    overlays[grants] = updated, (original_grants,)
    overlays['sql/05_enable_catalog_delete.sql'] = CATALOG_DELETE_UPGRADE.encode(), ()


def classroom_app_overlays(files):
    """Map verified app files to their classroom bytes and approved predecessors."""
    overlays = password_overlays(files)
    name = 'jdu_catalog/settings.py'
    settings, predecessors = overlays[name]
    localized = settings.replace(
        b"'django.contrib.sessions.middleware.SessionMiddleware',",
        b"'jdu_catalog.middleware.CatalogLanguageMiddleware',\n    'django.contrib.sessions.middleware.SessionMiddleware',",
    ).replace(
        b"'django.template.context_processors.request',",
        b"'django.template.context_processors.request','jdu_catalog.middleware.catalog_languages',",
    ).replace(
        b"LANGUAGE_CODE='ja'", b"LANGUAGE_CODE='ja'\nLOCALE_PATHS=[BASE_DIR/'locale']",
    )
    overlays[name] = localized, (*predecessors, settings)

    def original(path, replacement):
        overlays[path] = replacement.encode(), (files[path],)

    middleware = 'jdu_catalog/middleware.py'
    original(middleware, files[middleware].decode().replace(
        'from django.http import HttpResponseNotFound',
        'from django.conf import settings\nfrom django.http import HttpResponseNotFound\n'
        'from django.utils import translation\nfrom django.utils.cache import patch_vary_headers',
    ).rstrip() + LANGUAGE_MIDDLEWARE)
    for path, labels in (
        ('catalog/apps.py', ('備品管理',)),
        ('catalog/admin.py', ('JDU 備品管理', '備品管理')),
        ('catalog/models.py', ('備品コード', '備品名', '数量', '保管場所', '説明', '公開する', '作成日時', '更新日時', '備品')),
        ('catalog/views.py', ()),
    ):
        text = 'from django.utils.translation import gettext_lazy as _\n' + files[path].decode()
        for label in labels:
            text = text.replace(repr(label), f'_({label!r})')
        if path == 'catalog/views.py':
            text = text.replace('settings.CATALOG_SITE_NAME', '_(settings.CATALOG_SITE_NAME)')
        original(path, text)

    admin = 'templates/admin/base_site.html'
    text = files[admin].decode().replace('{% extends "admin/base.html" %}',
                                        '{% extends "admin/base.html" %}\n{% load i18n %}')
    text = text.replace('JDU 備品管理', "{% translate 'JDU 備品管理' %}")
    text = text.replace(' | 備品管理', " | {% translate '備品管理' %}")
    text = text.replace('>ログアウト<', ">{% translate 'ログアウト' %}<")
    text = text.replace('</div>{% endblock %}', '</div>{% include "catalog/languages.html" %}{% endblock %}')
    overlays[admin] = (text + '{% block extrastyle %}{{ block.super }}'
                      '{% include "catalog/language_styles.html" %}{% endblock %}\n').encode(), (files[admin], text.encode())

    inventory = 'templates/catalog/inventory.html'
    text = files[inventory].decode().replace('{% load static %}', '{% load static i18n %}')
    text = text.replace('lang="ja"', 'lang="{{ request.LANGUAGE_CODE }}"')
    text = text.replace('<main>', '<main>\n  {% include "catalog/languages.html" %}')
    for label in ('備品一覧', '一覧へ移動', '公開中の備品を閲覧できます。', '閲覧専用', '公開中の備品',
                  '表が収まらない場合は、左右にスクロールできます。', '公開備品一覧',
                  '備品コード・名前・数量・保管場所・説明', '備品コード', '備品名', '数量', '保管場所', '説明',
                  '現在、公開中の備品はありません。', '授業用の架空の備品データです。'):
        trans = "{% translate '" + label + "' %}"
        text = text.replace('>'+label+'<', '>'+trans+'<').replace(' — '+label+'<', ' — '+trans+'<')
        text = text.replace('aria-label="'+label+'"', 'aria-label="'+trans+'"')
    styled = text.replace('</head>', '  {% include "catalog/language_styles.html" %}\n</head>')
    overlays[inventory] = styled.encode(), (files[inventory], text.encode())
    overlays['templates/catalog/languages.html'] = LANGUAGE_NAV.encode(), (PREVIOUS_LANGUAGE_NAV.encode(),)
    overlays['templates/catalog/language_styles.html'] = LANGUAGE_STYLE.encode(), ()
    for column, language in enumerate(('ru', 'uz')):
        overlays[f'locale/{language}/LC_MESSAGES/django.mo'] = message_catalog(language, column), ()
    add_catalog_delete(files, overlays)
    return overlays


def unpack(raw, registry):
    if len(raw) > 4 * 1024 * 1024 or hashlib.sha256(raw).hexdigest() != APP_HASH or registry['application_archive_sha256'] != APP_HASH:
        raise ValueError('Wrong signed classroom app')
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:gz') as archive:
        for item in archive:
            path = PurePosixPath(item.name)
            name = item.name.removeprefix('jdu-catalog/')
            if (not item.name.startswith('jdu-catalog/') or not item.isfile() or name in files
                    or any(x in ('', '.', '..') for x in name.split('/')) or '\\' in name or ':' in name
                    or not 0 <= item.size <= 262144 or len(files) >= 100):
                raise ValueError('Unsafe classroom archive')
            files[name] = archive.extractfile(item).read()
    manifest = json.loads(files['APP-MANIFEST.json'])
    if manifest != registry['application_manifest'] or set(files) != {x['path'] for x in manifest['files']} | {'APP-MANIFEST.json'}:
        raise ValueError('Wrong app inventory')
    for item in manifest['files']:
        raw = files[item['path']]
        if (len(raw), hashlib.sha256(raw).hexdigest()) != (item['size_bytes'], item['sha256']):
            raise ValueError('App resource differs')
    return files


def retain(path, raw, *, previous=()):
    if any(parent.is_symlink() for parent in (path, *path.parents)):
        raise ValueError('Linked resources refused')
    if path.exists():
        if not path.is_file() or path.read_bytes() != raw:
            s = path.lstat()
            if (not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or stat.S_IMODE(s.st_mode) != 0o644
                    or s.st_nlink != 1 or path.read_bytes() not in previous):
                raise ValueError('Different existing resource retained')
            staged = path.with_name(path.name + '.policy-new')
            with os.fdopen(os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644), 'wb') as f:
                os.fchmod(f.fileno(), 0o644)
                f.write(raw)
            os.replace(staged, path)
        return
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644), 'wb') as f:
        os.fchmod(f.fileno(), 0o644)
        f.write(raw)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--wheels', action='store_true')
    a = p.parse_args()
    if os.geteuid() != 0 or ROOT != Path('/var/lib/jdu-web/lesson-resources-r1'):
        raise ValueError('Use the public resource directory on your registered Web or DB server')
    b = json.loads(Path('/etc/jdu-web/bootstrap.json').read_text())
    if b['role'] not in ('web', 'db') or a.wheels and b['role'] != 'web':
        raise ValueError('Wheels are for the Web server only')
    registry = json.loads((ROOT / 'assessment-registry.json').read_text())
    files = unpack((ROOT / 'catalog-app.tar.gz').read_bytes(), registry)
    overlays = classroom_app_overlays(files)
    for name in sorted(files.keys() | overlays.keys()):
        desired, previous = overlays[name] if name in overlays else (files[name], ())
        retain(ROOT / 'app' / name, desired, previous=previous)
    print('Complete: Application and SQL files are ready.')
    print('PUBLIC_APP_RESOURCES_VERIFIED')
    if not a.wheels:
        return
    if (ROOT / 'classroom-python-packages.json').is_file():
        # The CloudShell installer staged this lock from the same immutable GitHub commit.
        wheels = json.loads((ROOT / 'classroom-python-packages.json').read_text())
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        prefix = 'http://10.20.2.30/releases/' + b['release_id'] + '/artifacts/python/wheelhouse/'
        for wheel in wheels:
            name, size = wheel['filename'], wheel['size_bytes']
            if Path(name).name != name or not name.endswith('.whl') or not 0 < size <= 32 * 1024 * 1024:
                raise ValueError('Unsafe wheel lock')
            with opener.open(prefix + name, timeout=45) as response:
                raw = response.read(size + 1)
            if len(raw) != size or hashlib.sha256(raw).hexdigest() != wheel['sha256']:
                raise ValueError('Offline wheel differs from the GitHub lock')
            retain(ROOT / 'wheels' / name, raw)
        retain(ROOT / 'requirements.lock', (ROOT / 'classroom-requirements.lock').read_bytes())
        print('OFFLINE_WHEELS_READY=' + str(len(wheels)) + '; pip has not been run')
        return
    sys.path.insert(0, '/usr/local/lib/jdu-web/' + b['release_id'])
    from payload_runtime import signed_manifest
    _, sums = signed_manifest('/var/lib/jdu-web/initial/client-metadata', '/var/lib/jdu-web/initial/archive-key.asc',
        b['fingerprint'], b['release_id'], allow_package_candidate=True)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    prefix = 'http://10.20.2.30/releases/' + b['release_id'] + '/'
    def fetch(name, limit):
        with opener.open(prefix + name, timeout=45) as response:
            raw = response.read(limit + 1)
            if response.status != 200 or len(raw) > limit or hashlib.sha256(raw).hexdigest() != sums[name]:
                raise ValueError('Signed offline resource differs')
        return raw
    lock = fetch('artifacts/python/requirements.lock', 65536)
    wheels = json.loads(fetch('manifests/python-packages.json', 65536))
    for wheel in wheels:
        name = wheel['filename']
        if Path(name).name != name or not name.endswith('.whl'):
            raise ValueError('Unsafe wheel name')
        retain(ROOT / 'wheels' / name, fetch('artifacts/python/wheelhouse/' + name, wheel['size_bytes']))
    retain(ROOT / 'requirements.lock', lock)
    print('SIGNED_OFFLINE_WHEELS_READY=' + str(len(wheels)) + '; pip has not been run')


if __name__ == '__main__':
    main()
