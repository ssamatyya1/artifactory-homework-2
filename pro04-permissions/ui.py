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
    p.set_default_timeout(12000)

    def click(label):
        p.get_by_text(re.compile(r'^\s*\+?\s*('+label+r')\s*$',re.I)).filter(visible=True).first.click()
        p.wait_for_timeout(900)

    def inspect_form(name):
        p.wait_for_timeout(1200)
        print("Этап настройки:", name)
        p.screenshot(path='shots/'+name+'.png',mask=p.locator('input[type=password]').all())

    def section(name):
        if '/admin/' not in p.url:
            click('Administration')
            p.wait_for_timeout(2200)
        if p.locator('[data-cy="walkMePopup"]:visible').count():
            p.mouse.click(923,245)
            p.wait_for_timeout(900)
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
        fields = p.locator('input[type=text]:visible:not([placeholder])')
        fields.nth(0).fill('developer')
        fields.nth(1).fill('dev@example.com')
        for field in p.locator('input[type=password]:visible').all():
            field.fill(dev)
        click('Save')
        p.wait_for_timeout(2000)
        inspect_form('created')
    except Exception:
        inspect_form('user-step')
        raise
    try:
        section('Permissions')
        click('New Permission|Create Permission|Add Permission|Create New|New|Create')
        inspect_form('perm')
        p.get_by_placeholder('Enter a unique name').fill('myapp-dev')
        click('Add Repositories')
        inspect_form('targets')

        p.get_by_placeholder("Search",exact=True).first.fill("myapp-local")
        p.wait_for_timeout(1200)
        p.get_by_text("myapp-local",exact=True).last.wait_for()
        p.mouse.click(799,456)
        p.wait_for_timeout(500)
        p.mouse.click(1125,534)
        p.wait_for_timeout(700)
        inspect_form('local')
        p.get_by_text('1 Selected Repository', exact=True).wait_for()
        click('OK')
        p.mouse.click(719,288)
        inspect_form('users-tab')
        # Вкладка Users. Кнопка «+» рядом с поиском открывает выбор пользователей.
        p.mouse.click(548,454)
        inspect_form('choose')
        # Переносим только developer из левого списка в правый.
        item = p.get_by_text("developer", exact=True).filter(visible=True).last
        item.wait_for()
        row = item.locator('xpath=ancestor::*[self::tr or self::label or @role="row"][1]')
        mark = row.locator('.el-checkbox__inner, .ag-checkbox-input-wrapper').first
        if mark.count() and mark.is_visible():
            mark.click()
        else:
            item.click()
        p.wait_for_timeout(600)
        p.mouse.click(750, 481)
        p.get_by_text(re.compile(r"1 Selected user", re.I)).filter(visible=True).last.wait_for()
        inspect_form("selection")
        click("OK")
        item.wait_for()
        inspect_form("actions")

        # Для пользователя выбираем права только в секции Repositories.
        def action(name):
            label = p.get_by_text(name, exact=True).filter(visible=True).first
            return label.locator("xpath=ancestor::label[1]")

        read = action("Read")
        if "is-disabled" in (read.get_attribute("class") or ""):
            item.click()
            p.wait_for_timeout(650)
        if "is-disabled" in (read.get_attribute("class") or ""):
            user = item.bounding_box()
            p.mouse.click(320, user["y"] + user["height"]/2)
            p.wait_for_timeout(800)

        for name in ("Read", "Deploy/Cache"):
            label = action(name)
            if "is-checked" not in (label.get_attribute("class") or ""):
                label.click()
                p.wait_for_timeout(600)
        inspect_form("rights")
        for name in ("Read", "Deploy/Cache", "Delete/Overwrite"):
            checked = "is-checked" in (action(name).get_attribute("class") or "")
            print(name, checked)
            assert checked == (name != "Delete/Overwrite")
        click("Create")
        p.wait_for_timeout(3000)
        p.get_by_text("myapp-dev", exact=True).first.wait_for()
    finally:
        inspect_form("last")
        browser.close()

