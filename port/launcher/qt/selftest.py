# Full readable module. See verification/compile_sources.py for exact frozen topology.
# BEGIN FROZEN BASE SOURCE
# SPDX-License-Identifier: GPL-2.0-or-later
"""`--selftest`: proves a (frozen) launcher can open. Loads fonts, translations and the QML on an
offscreen platform, visits every page, renders one frame, prints 'selftest ok' and returns 0.
It never reads the player's settings or saves, never starts the game and never writes outside a
temporary folder."""
import os
import sys
import tempfile
from pathlib import Path


def say(text, error=False):
    """print() does nothing in a windowed Windows exe (no console), so the result also goes to the
    file named by ISS_SELFTEST_OUT, which the CI reads."""
    stream = sys.stderr if error else sys.stdout
    if stream is not None:
        print(text, file=stream)
    target = os.environ.get('ISS_SELFTEST_OUT')
    if target:
        with open(target, 'a', encoding='utf-8') as handle:
            handle.write(text + '\n')


def run():
    # Everything the launcher could touch is pointed at a throw-away folder before importing it.
    sandbox = tempfile.mkdtemp(prefix='iss-selftest-')
    os.environ['QT_QPA_PLATFORM'] = os.environ.get('QT_QPA_PLATFORM') or 'offscreen'
    os.environ.setdefault('QT_QUICK_CONTROLS_STYLE', 'Basic')
    os.environ.setdefault('QT_QUICK_BACKEND', 'software')  # no GPU or GL driver needed on a CI runner
    os.environ['ISS_USER_DIR'] = os.path.join(sandbox, 'user')
    os.environ['XDG_CONFIG_HOME'] = sandbox
    os.environ['APPDATA'] = sandbox
    os.environ['ISS_QT_REDUCED_MOTION'] = '1'
    problems = []

    def check(ok, text):
        if not ok:
            problems.append(text)
        return ok

    try:
        from PySide6.QtCore import QCoreApplication
        from qt import app as app_mod, logic
        from qt.backend import Backend
        import infamous_run as tlg_run
    except Exception as error:  # a missing Qt module or Python module in the bundle
        say(f'selftest FAILED: import error: {error!r}', True)
        return 2
    here = app_mod.HERE
    check((here / 'qml' / 'Launcher' / 'qmldir').is_file(), f'missing QML module: {here / "qml" / "Launcher" / "qmldir"}')
    check(len(list((here / 'qml' / 'Launcher').glob('*.qml'))) > 5, 'QML files missing')
    for font in ('Barlow-Regular.ttf', 'Barlow-Bold.ttf', 'BigShouldersStencilDisplay.ttf'):
        check((here / 'fonts' / font).is_file(), f'missing font: {font}')
    check((here.parent / 'infamous.png').is_file(), 'missing window icon: infamous.png')
    try:
        strings = logic.load_strings()
    except Exception as error:
        strings = {}
        check(False, f'translations did not load: {error!r}')
    if strings:
        for key, entry in strings.items():
            if not (isinstance(entry, dict) and entry.get('pt') and entry.get('en')):
                check(False, f'translation incomplete: {key}')
                break
        check(len(strings) > 20, 'translations missing (i18n/strings.json)')
    # zh-CN: the localized catalogue must exist and cover the interface (a gap falls back to English).
    zh = {}
    try:
        zh = logic.load_zh()
        check(len(zh) > 500, f'zh-CN catalogue missing or short (i18n/zh_CN.json): {len(zh)} entries')
        missing = [key for key in strings if key not in zh]
        check(len(missing) <= max(1, len(strings) // 100),
              f'zh-CN catalogue incomplete: {len(missing)} key(s) without Chinese, first {missing[:5]}')
    except Exception as error:
        check(False, f'zh-CN translations did not load: {error!r}')
    if problems:
        return fail(problems)

    try:
        settings = dict(tlg_run.DEFAULT_SETTINGS, ui_language='en_US', game_dir=os.path.join(sandbox, 'game'))
        probes = {'gpu': lambda: ('selftest', '0'), 'pad': lambda: None, 'problems': lambda: [],
                  'cache': lambda: 0, 'save': lambda: None, 'version': lambda: 'selftest',
                  'save_fixes': lambda s, st: None,
                  'saves': {'running': lambda: False, 'scan': lambda: []}}
        backend = Backend(settings=settings, probes=probes)
        app = app_mod.App(backend=backend)
        check(app.backend.fonts[0] != 'sans-serif' and app.backend.fonts[1] != 'sans-serif',
              f'fonts did not load: {app.backend.fonts}')
        pages = app.window.property('pages') if app.window.metaObject().indexOfProperty('pages') >= 0 else None
        count = len(pages) if pages else 7
        for index in range(count):
            app.go(index)
            QCoreApplication.processEvents()
        image = None
        app.go(0)
        from PySide6.QtCore import QEventLoop, QTimer
        loop = QEventLoop()
        QTimer.singleShot(300, loop.quit)
        loop.exec()
        image = app.window.grabWindow()
        check(not image.isNull() and image.width() > 100 and image.height() > 100, 'no frame was rendered')
        if not image.isNull():
            colors = {image.pixel(x, y) for x in range(0, image.width(), 37) for y in range(0, image.height(), 29)}
            check(len(colors) > 3, 'the rendered frame is blank')
        # zh-CN pass: the Chinese interface must open, be selected, translate and render too.
        backend.setLang('zh_CN')
        check(backend.lang == 'zh_CN', f'the Chinese interface was not selected: {backend.lang}')
        check(backend.t_('nav_play') == zh.get('nav_play') and backend.t_('nav_play') not in ('', 'nav_play'),
              f'zh-CN text not used for nav_play: {backend.t_("nav_play")!r}')
        from PySide6.QtGui import QFontDatabase
        families = set(QFontDatabase.families())
        cjk = [name for name in ('Microsoft YaHei', 'Microsoft YaHei UI', 'SimHei', 'Noto Sans CJK SC',
                                 'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', 'WenQuanYi Micro Hei')
               if name in families]
        say('selftest note: CJK font ' + (cjk[0] if cjk else 'NOT FOUND (Chinese text may show boxes on this machine)'))
        for index in range(count):
            app.go(index)
            QCoreApplication.processEvents()
        app.go(0)
        loop = QEventLoop()
        QTimer.singleShot(300, loop.quit)
        loop.exec()
        cn_image = app.window.grabWindow()
        check(not cn_image.isNull() and cn_image.width() > 100, 'no frame was rendered in the Chinese interface')
        if not cn_image.isNull():
            colors = {cn_image.pixel(x, y) for x in range(0, cn_image.width(), 37)
                      for y in range(0, cn_image.height(), 29)}
            check(len(colors) > 3, 'the rendered Chinese frame is blank')
        backend.setLang('en_US')
        backend.shutdown()
    except Exception as error:
        check(False, f'the interface did not open: {error!r}')
    if problems:
        return fail(problems)
    say('selftest ok')
    return 0


def fail(problems):
    for text in problems:
        say(f'selftest FAILED: {text}', True)
    return 1
# END FROZEN BASE SOURCE
