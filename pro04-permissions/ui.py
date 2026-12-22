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
        p.get_by_text(re.compile(r'^\s*\+?\s*('+label+r')\s*$',re.I)).filter(visible=True).first.click()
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
    except Exception as e:
        print(str(e)[:400])
        inspect_form('user-step')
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
        searches=p.get_by_placeholder('Search', exact=True).filter(visible=True)
        for search in searches.all():
            if search.is_enabled() and search.is_editable() and search.bounding_box()['x']>550:
                search.fill('developer')
                p.wait_for_timeout(800)
                break
        item=p.get_by_text('developer',exact=True).filter(visible=True).last
        item.wait_for()
        item.scroll_into_view_if_needed()
        row=item.locator('xpath=ancestor::*[self::tr or self::label or @role="row"][1]')
        mark=row.locator('.el-checkbox__inner, .ag-checkbox-input-wrapper').first
        if mark.count() and mark.is_visible():
            mark.click()
        else:
            item.click()
        inspect_form('developer')
        # В форме с двумя списками перемещаем только отмеченную строку.
        if 'Available User' in p.locator('body').inner_text():
            if '1 Selected User' not in p.locator('body').inner_text():
                arrows=p.locator("button:visible").filter(has=p.locator('[class*="arrow-right"], [class*="chevron-right"]'))
                if arrows.count()==1 and arrows.first.is_enabled():
                    arrows.first.click()
                else:
                    p.mouse.click(1125,534)
                p.wait_for_timeout(700)
                if '1 Selected User' not in p.locator('body').inner_text():
                    right=p.get_by_text(re.compile('0 Selected Users')).last
                    if right.count():
                        target=right.bounding_box()
                        start=item.bounding_box()
                        p.mouse.move(start['x']+start['width']/2,start['y']+8)
                        p.mouse.down()
                        p.mouse.move(target['x']+60,target['y']+145,steps=25)
                        p.mouse.up()
        inspect_form('selection')
        for label in ('OK','Add','Apply','Save','Add Users','Select','Next'):
            button=p.get_by_text(label,exact=True).filter(visible=True).last
            if button.count() and button.is_enabled():
                button.click(timeout=2400)
                p.wait_for_timeout(900)
                break
        inspect_form('actions')
        # Секция Repositories, верхняя строка. Builds остается без прав.
        read=p.get_by_text("Read",exact=True).filter(visible=True).first
        deploy=p.get_by_text("Deploy/Cache",exact=True).filter(visible=True).first
        def ensure_checked(label):
            parent=label.locator('xpath=ancestor::label[1]')
            check=parent.locator("input[type=checkbox]")
            if check.count() and check.is_checked():
                return
            if parent.count():
                parent.click(timeout=2400)
            else:
                loc=label.bounding_box()
                p.mouse.click(loc['x']-18,loc['y']+loc['height']/2)
            p.wait_for_timeout(500)
        if item.count() and item.bounding_box()['x'] < 565:
            check=read.locator('xpath=ancestor::label[1]//input')
            if check.count() and not check.is_enabled():
                item.click()
        ensure_checked(read)
        ensure_checked(deploy)
        inspect_form('rights')
        click('Create')
        p.wait_for_timeout(3200)
        p.get_by_text("myapp-dev",exact=True).first.wait_for()
    finally:
        inspect_form('last')
        browser.close()

