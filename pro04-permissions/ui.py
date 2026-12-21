"""Проверка настройки прав через формы JFrog OSS на одноразовом стенде."""
import os, re, secrets
from pathlib import Path
from playwright.sync_api import sync_playwright

assert os.environ.get('GITHUB_ACTIONS') == 'true'
dev = secrets.token_hex(18)+'Aa2!'
print('::add-mask::'+dev)
with open(os.environ['GITHUB_ENV'], 'a') as f:
    print('DEV_PASSWORD='+dev, file=f)
Path("shots").mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome")
    p = browser.new_page(viewport={"width":1500, "height":1050})
    p.set_default_timeout(5000)

    def click(label):
        p.get_by_text(re.compile(r'^\s*\+?\s*('+label+r')\s*,re.I)).filter(visible=True).first.click()
        p.wait_for_timeout(900)

    def inspect_form(name):
        p.wait_for_timeout(1200)
        print(name,p.url.split('?')[0], p.locator('body').inner_text()[-1250:])
        for item in p.locator('input:visible').all():
            print([item.get_attribute(k) for k in ('type','placeholder','name','id')])
        p.screenshot(path='shots/'+name+'.png',mask=p.locator('input[type=password]').all())

    def section(name):
        if '/admin/' not in p.url:
            click('Administration')
            p.wait_for_timeout(2200)
        for _ in range(7):
            if not p.get_by_text(re.compile('^(Next|Done),exact=True).filter(visible=True).count():
            click('User Management')
        click(name)
        p.wait_for_timeout(2000)
        inspect_form(name)

    p.goto('http://localhost:8082/ui/repos/tree/General/myapp-local', timeout=45000)
    p.wait_for_timeout(7500)
    if p.locator('input[type=password]:visible').count():
        p.locator('input:not([type=password]):visible').first.fill('admin')
        pwbox=p.locator('input[type=password]').first
        pwbox.fill(os.environ['ART_PASSWORD'])
        pwbox.press("Enter")
        p.wait_for_timeout(7000)
    try:
        section('Users')
        click('New User|Create User|Add User|Create New|New|Create')
        inspect_form('user')
        for field in p.locator('input:visible').all():
            if field.is_editable() and field.get_attribute('type') in ['text','email','password',None]:
                key=' '.join(field.get_attribute(k) or '' for k in ('placeholder','id','name','type')).lower()
                if 'password' in key: field.fill(dev)
                elif 'mail' in key: field.fill('dev@example.com')
                elif 'search' not in key: field.fill('developer')
        click('Save|Create|Create User')
        p.wait_for_timeout(2000)
        inspect_form('created')
    except Exception as e:
        print(type(e).__name__)
        inspect_form('user-step')
    try:
        section('Permissions')
        click('New Permission|Create Permission|Add Permission|Create New|New|Create')
        inspect_form('perm')
        p.locator('input:visible:not([type=checkbox]):not([type=radio]):not([placeholder*=Search])').first.fill('myapp-dev')
        if not p.get_by_text('myapp-local',exact=True).filter(visible=True).count(): click('Repositories|Artifacts|Next|Add Repositories|Add Repository|Add Resources')
        inspect_form('targets')
        click('myapp-local')
        inspect_form('local')
    finally:
        inspect_form('last')
        browser.close()
)).filter(visible=True).count(): break
            click('Next|Done')
        if not p.get_by_text(name,exact=True).filter(visible=True).count():
            click('User Management')
        click(name)
        p.wait_for_timeout(2000)
        inspect_form(name)

    p.goto('http://localhost:8082/ui/repos/tree/General/myapp-local', timeout=45000)
    p.wait_for_timeout(7500)
    if p.locator('input[type=password]:visible').count():
        p.locator('input:not([type=password]):visible').first.fill('admin')
        pwbox=p.locator('input[type=password]').first
        pwbox.fill(os.environ['ART_PASSWORD'])
        pwbox.press("Enter")
        p.wait_for_timeout(7000)
    try:
        section('Users')
        click('New User|Create User|Add User|Create New|New|Create')
        inspect_form('user')
        for field in p.locator('input:visible').all():
            if field.is_editable() and field.get_attribute('type') in ['text','email','password',None]:
                key=' '.join(field.get_attribute(k) or '' for k in ('placeholder','id','name','type')).lower()
                if 'password' in key: field.fill(dev)
                elif 'mail' in key: field.fill('dev@example.com')
                elif 'search' not in key: field.fill('developer')
        click('Save|Create|Create User')
        p.wait_for_timeout(2000)
        inspect_form('created')
    except Exception as e:
        print(type(e).__name__)
        inspect_form('user-step')
    try:
        section('Permissions')
        click('New Permission|Create Permission|Add Permission|Create New|New|Create')
        inspect_form('perm')
        p.locator('input:visible:not([type=checkbox]):not([type=radio]):not([placeholder*=Search])').first.fill('myapp-dev')
        if not p.get_by_text('myapp-local',exact=True).filter(visible=True).count(): click('Repositories|Artifacts|Next|Add Repositories|Add Repository|Add Resources')
        inspect_form('targets')
        click('myapp-local')
        inspect_form('local')
    finally:
        inspect_form('last')
        browser.close()
,re.I)).filter(visible=True).first.click()
        p.wait_for_timeout(900)

    def inspect_form(name):
        p.wait_for_timeout(1200)
        print(name,p.url.split('?')[0], p.locator('body').inner_text()[-1250:])
        for item in p.locator('input:visible').all():
            print([item.get_attribute(k) for k in ('type','placeholder','name','id')])
        p.screenshot(path='shots/'+name+'.png',mask=p.locator('input[type=password]').all())

    def section(name):
        if '/admin/' not in p.url:
            click('Administration')
            p.wait_for_timeout(2200)
        for _ in range(7):
            if not p.get_by_text(re.compile('^(Next|Done),exact=True).filter(visible=True).count():
            click('User Management')
        click(name)
        p.wait_for_timeout(2000)
        inspect_form(name)

    p.goto('http://localhost:8082/ui/repos/tree/General/myapp-local', timeout=45000)
    p.wait_for_timeout(7500)
    if p.locator('input[type=password]:visible').count():
        p.locator('input:not([type=password]):visible').first.fill('admin')
        pwbox=p.locator('input[type=password]').first
        pwbox.fill(os.environ['ART_PASSWORD'])
        pwbox.press("Enter")
        p.wait_for_timeout(7000)
    try:
        section('Users')
        click('New User|Create User|Add User|Create New|New|Create')
        inspect_form('user')
        for field in p.locator('input:visible').all():
            if field.is_editable() and field.get_attribute('type') in ['text','email','password',None]:
                key=' '.join(field.get_attribute(k) or '' for k in ('placeholder','id','name','type')).lower()
                if 'password' in key: field.fill(dev)
                elif 'mail' in key: field.fill('dev@example.com')
                elif 'search' not in key: field.fill('developer')
        click('Save|Create|Create User')
        p.wait_for_timeout(2000)
        inspect_form('created')
    except Exception as e:
        print(type(e).__name__)
        inspect_form('user-step')
    try:
        section('Permissions')
        click('New Permission|Create Permission|Add Permission|Create New|New|Create')
        inspect_form('perm')
        p.locator('input:visible:not([type=checkbox]):not([type=radio]):not([placeholder*=Search])').first.fill('myapp-dev')
        if not p.get_by_text('myapp-local',exact=True).filter(visible=True).count(): click('Repositories|Artifacts|Next|Add Repositories|Add Repository|Add Resources')
        inspect_form('targets')
        click('myapp-local')
        inspect_form('local')
    finally:
        inspect_form('last')
        browser.close()
)).filter(visible=True).count(): break
            click('Next|Done')
        if not p.get_by_text(name,exact=True).filter(visible=True).count():
            click('User Management')
        click(name)
        p.wait_for_timeout(2000)
        inspect_form(name)

    p.goto('http://localhost:8082/ui/repos/tree/General/myapp-local', timeout=45000)
    p.wait_for_timeout(7500)
    if p.locator('input[type=password]:visible').count():
        p.locator('input:not([type=password]):visible').first.fill('admin')
        pwbox=p.locator('input[type=password]').first
        pwbox.fill(os.environ['ART_PASSWORD'])
        pwbox.press("Enter")
        p.wait_for_timeout(7000)
    try:
        section('Users')
        click('New User|Create User|Add User|Create New|New|Create')
        inspect_form('user')
        for field in p.locator('input:visible').all():
            if field.is_editable() and field.get_attribute('type') in ['text','email','password',None]:
                key=' '.join(field.get_attribute(k) or '' for k in ('placeholder','id','name','type')).lower()
                if 'password' in key: field.fill(dev)
                elif 'mail' in key: field.fill('dev@example.com')
                elif 'search' not in key: field.fill('developer')
        click('Save|Create|Create User')
        p.wait_for_timeout(2000)
        inspect_form('created')
    except Exception as e:
        print(type(e).__name__)
        inspect_form('user-step')
    try:
        section('Permissions')
        click('New Permission|Create Permission|Add Permission|Create New|New|Create')
        inspect_form('perm')
        p.locator('input:visible:not([type=checkbox]):not([type=radio]):not([placeholder*=Search])').first.fill('myapp-dev')
        if not p.get_by_text('myapp-local',exact=True).filter(visible=True).count(): click('Repositories|Artifacts|Next|Add Repositories|Add Repository|Add Resources')
        inspect_form('targets')
        click('myapp-local')
        inspect_form('local')
    finally:
        inspect_form('last')
        browser.close()

