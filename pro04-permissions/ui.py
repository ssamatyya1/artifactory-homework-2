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
        if p.get_by_text('Add Users',exact=True).filter(visible=True).count(): click('Add Users')
        inspect_form('choose')
        item=p.get_by_text('developer',exact=True).filter(visible=True).last
        if 'Available Users' in p.locator('body').inner_text():
            p.get_by_placeholder("Search",exact=True).first.fill("developer")
            p.wait_for_timeout(800)
            pos=item.bounding_box()
            p.mouse.click(799,pos['y']+pos['height']/2)
        else:
            item.click()
        inspect_form('developer')
        if 'Available Users' in p.locator('body').inner_text():
            p.mouse.click(1125,534)
            p.wait_for_timeout(800)
        for label in ('Add','OK','Apply','Next'):
            if p.get_by_text(label,exact=True).filter(visible=True).count():
                click(label)
                break
        inspect_form('actions')
        for action in ['Read','Deploy/Cache|Deploy |Deploy|Deploy / Cache']:
            header=p.get_by_text(re.compile('^('+action+')$',re.I)).filter(visible=True).last
            pos=header.bounding_box()
            usr=p.get_by_text('developer',exact=True).filter(visible=True).last.bounding_box()
            p.mouse.click(pos['x']+pos['width']/2,usr['y']+usr['height']/2)
        inspect_form('rights')
        click('Create')
        p.wait_for_timeout(2000)
    finally:
        inspect_form('last')
        browser.close()

