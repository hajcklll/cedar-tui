"""cedar delivery test suite (stdlib unittest only, zero external dependencies).

Run: python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src' / 'cedar.py'
BIN = ROOT / 'bin' / 'cedar'


def load_cedar():
    """Load src/cedar.py as a module (the file is named cedar.py, directly importable)."""
    spec = importlib.util.spec_from_file_location('cedar', SRC)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def run_cli(*args: str, env: dict[str, str] | None = None, timeout: float = 20.0):
    base = dict(os.environ)
    base['COLUMNS'] = '100'
    base['LINES'] = '32'
    base['TERM'] = 'xterm-256color'
    base['COLORTERM'] = 'truecolor'
    base.pop('NO_COLOR', None)
    if env:
        base.update(env)
    return subprocess.run(
        [sys.executable, str(SRC), *args],
        capture_output=True,
        env=base,
        timeout=timeout,
    )


class TestRepoHygiene(unittest.TestCase):
    def test_bin_matches_src(self):
        """bin/cedar is a synced build artifact of src/cedar.py."""
        self.assertEqual(SRC.read_bytes(), BIN.read_bytes(),
                         'bin/cedar is out of sync with src/cedar.py; run make build')

    def test_syntax_compiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = subprocess.run(
                [sys.executable, '-m', 'py_compile', str(SRC)],
                capture_output=True,
                env={**os.environ, 'PYTHONPYCACHEPREFIX': tmp},
            )
            self.assertEqual(res.returncode, 0, res.stderr.decode('utf-8', 'replace'))


class TestCli(unittest.TestCase):
    def test_version(self):
        res = run_cli('--version')
        self.assertEqual(res.returncode, 0)
        self.assertIn('cedar', res.stdout.decode())
        self.assertRegex(res.stdout.decode(), r'\d+\.\d+\.\d+')

    def test_help_lists_options(self):
        res = run_cli('--help')
        self.assertEqual(res.returncode, 0)
        out = res.stdout.decode()
        for opt in ('--screensaver', '--clock', '--paper', '--mode',
                    '--no-intro', '--intro', '--idle', '--fps',
                    '--demo-fox', '--snapshot', '--version'):
            self.assertIn(opt, out)

    def test_invalid_mode_rejected(self):
        res = run_cli('--mode', 'nope', '--snapshot', '0')
        self.assertEqual(res.returncode, 2)

    def test_invalid_fps_rejected(self):
        res = run_cli('--fps', 'abc', '--snapshot', '0')
        self.assertEqual(res.returncode, 2)


class TestSnapshot(unittest.TestCase):
    def assert_frame(self, res):
        self.assertEqual(res.returncode, 0, res.stderr.decode('utf-8', 'replace'))
        out = res.stdout
        self.assertTrue(out.startswith(b'\x1b[H'), 'frame should start with cursor-home')
        self.assertIn(b'\x1b[0m', out, 'frame should reset SGR style')
        self.assertGreater(len(out), 5000)

    def test_default_snapshot(self):
        self.assert_frame(run_cli('--snapshot', '0', '--no-intro'))

    def test_snapshot_advances_time(self):
        a = run_cli('--snapshot', '0', '--no-intro').stdout
        b = run_cli('--snapshot', '1.5', '--no-intro').stdout
        self.assertNotEqual(a, b, 'different simulated times should render different frames')

    def test_all_themes_modes_flags(self):
        combos = [
            ('--mode', 'pixel', '--paper'),
            ('--mode', 'bayer', '--clock'),
            ('--mode', 'wire', '--screensaver'),
            ('--screensaver', '--clock', '--intro'),
            ('--idle', '0'),
        ]
        for extra in combos:
            with self.subTest(extra=extra):
                self.assert_frame(run_cli('--snapshot', '0.6', '--no-intro', *extra))

    def test_no_color_mono_output(self):
        res = run_cli('--snapshot', '0', '--no-intro', env={'NO_COLOR': '1'})
        self.assertEqual(res.returncode, 0)
        out = res.stdout
        self.assertNotIn(b'\x1b[38;2;', out, 'no truecolor SGR should be emitted under NO_COLOR')
        self.assertIn(b'\x1b[H', out)

    def test_non_tty_falls_back_to_snapshot(self):
        res = subprocess.run(
            [sys.executable, str(SRC), '--no-intro'],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=20,
        )
        self.assertEqual(res.returncode, 0, res.stderr.decode('utf-8', 'replace'))
        self.assertIn(b'\x1b[H', res.stdout)


class TestCanvasAndHelpers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cedar = load_cedar()

    def test_rgb_to_256_ranges(self):
        c = self.cedar
        for tone in range(0, 256, 17):
            idx = c.rgb_to_256(tone, tone, tone)
            self.assertGreaterEqual(idx, 16)
            self.assertLessEqual(idx, 255)
        self.assertEqual(c.rgb_to_256(0, 0, 0), 16)
        self.assertEqual(c.rgb_to_256(255, 255, 255), 231)
        self.assertEqual(c.rgb_to_256(255, 0, 0), 196, 'pure red should map to 196')

    def test_display_width(self):
        c = self.cedar
        self.assertEqual(c.char_width('A'), 1)
        self.assertEqual(c.char_width('松'), 2)
        self.assertEqual(c.str_display_width('NO.25·松'), 5 + c.char_width('·') + 2)

    def test_canvas_minimum_size(self):
        cv = self.cedar.PixelCanvas(5, 2)
        self.assertEqual((cv.cols, cv.rows), (20, 10))
        self.assertEqual(cv.w, 20)
        self.assertEqual(cv.h, 20)

    def test_canvas_px_bounds_and_blend(self):
        cv = self.cedar.PixelCanvas(20, 10)
        cv.clear((0, 0, 0))
        cv.pxi(3, 4, (100, 100, 100))
        self.assertEqual(cv.pixels[4 * cv.w + 3], (100, 100, 100))
        cv.pxi(-1, 999, (1, 2, 3))  # out of bounds is silently ignored
        cv.blend_px(3, 4, (200, 200, 200), 0.5)
        self.assertEqual(cv.pixels[4 * cv.w + 3], (150, 150, 150))

    def test_put_text_clipping_and_cjk(self):
        cv = self.cedar.PixelCanvas(20, 10)
        cv.put_text(0, 15, '松松松', (255, 255, 255))
        self.assertIn((0, 15), cv.overlays)
        self.assertIn((0, 16), cv.overlays)  # wide-char placeholder
        self.assertNotIn((0, 19), cv.overlays)  # third wide char does not fit, clipped whole

    def test_render_modes(self):
        for mode in ('truecolor', '256', 'mono'):
            cv = self.cedar.PixelCanvas(20, 10, color_mode=mode)
            cv.clear((12, 12, 11))
            cv.pxi(0, 0, (200, 200, 200))
            out = cv.render_ansi().decode('utf-8')
            self.assertTrue(out.startswith('\x1b[H'))
            self.assertTrue(out.endswith('\x1b[0m'))
            if mode == 'truecolor':
                self.assertIn('38;2;200;200;200', out)
            if mode == 'mono':
                self.assertNotIn('38;2;', out)
                self.assertNotIn('38;5;', out)


class TestGameLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cedar = load_cedar()

    def make_game(self, *cli: str):
        c = self.cedar
        old_argv = sys.argv
        old_env = {k: os.environ.get(k) for k in ('COLUMNS', 'LINES', 'NO_COLOR', 'TERM', 'COLORTERM')}
        try:
            sys.argv = ['cedar', *cli]
            os.environ.update({'COLUMNS': '100', 'LINES': '32', 'TERM': 'xterm-256color', 'COLORTERM': 'truecolor'})
            os.environ.pop('NO_COLOR', None)
            args = c.parse_args()
            return c.CedarGame(args)
        finally:
            sys.argv = old_argv
            for k, v in old_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_quit_keys(self):
        for key in ('q', 'Q', '\x1b', '\x03'):
            g = self.make_game('--no-intro')
            g.intro = None
            self.assertFalse(g.handle_key(key), f'{key!r} should quit')

    def test_toggles(self):
        g = self.make_game('--no-intro')
        g.intro = None
        m0 = g.mode_idx
        self.assertTrue(g.handle_key('m'))
        self.assertEqual(g.mode_idx, (m0 + 1) % len(self.cedar.MODES))
        self.assertTrue(g.handle_key('r'))
        self.assertTrue(g.auto_spin)
        self.assertTrue(g.handle_key('o'))
        self.assertTrue(g.show_orbit)
        self.assertTrue(g.handle_key('p'))
        self.assertTrue(g.show_scan)
        self.assertTrue(g.handle_key('c'))
        self.assertTrue(g.show_clock)
        self.assertTrue(g.handle_key('l'))
        self.assertFalse(g.lantern_lit)
        self.assertTrue(g.handle_key('?'))
        self.assertTrue(g.show_help)
        self.assertTrue(g.handle_key('?'))
        self.assertFalse(g.show_help)

    def test_theme_toggle(self):
        g = self.make_game('--no-intro')
        g.intro = None
        self.assertLess(g.theme_t, 0)
        self.assertTrue(g.handle_key('t'))
        self.assertGreaterEqual(g.theme_t, 0)

    def test_gust_and_sweep(self):
        g = self.make_game('--no-intro')
        g.intro = None
        self.assertTrue(g.handle_key('g'))
        self.assertGreater(g.gust_left, 0)
        self.assertTrue(g.handle_key('w'))  # should not raise

    def test_snowball_and_snowman_flow(self):
        g = self.make_game('--no-intro')
        g.intro = None
        self.assertTrue(g.handle_key('b'))
        self.assertEqual(len(g.snowballs), 1)
        self.assertTrue(g.handle_key('n'))
        self.assertEqual(len(g.snowmen), 1)
        self.assertTrue(g.handle_key(']'))
        self.assertTrue(g.handle_key('['))

    def test_shelf_toggle_and_restore(self):
        g = self.make_game('--no-intro')
        g.intro = None
        self.assertTrue(g.stick['propped'])
        g.handle_key('x')
        self.assertFalse(g.stick['propped'])
        g.handle_key('x')
        self.assertTrue(g.stick['propped'])

    def test_pet_fox(self):
        g = self.make_game('--no-intro')
        g.intro = None
        self.assertTrue(g.handle_key('f'))

    def test_screensaver_quits_on_any_key(self):
        g = self.make_game('--screensaver', '--no-intro')
        self.assertTrue(g.screensaver_mode)
        self.assertFalse(g.handle_key('a'))

    def test_idle_triggers_screensaver(self):
        g = self.make_game('--no-intro', '--idle', '0.5')
        g.intro = None
        for _ in range(40):
            g.update(0.05)
        self.assertTrue(g.idle_screensaver)
        g.handle_key('a')
        self.assertFalse(g.idle_screensaver)

    def test_update_and_render_after_simulation(self):
        g = self.make_game('--no-intro')
        g.intro = None
        for _ in range(60):
            g.update(1 / 30)
        frame = g.render()
        self.assertTrue(frame.startswith(b'\x1b[H'))
        self.assertGreater(len(frame), 5000)

    def test_resize_keeps_rendering(self):
        g = self.make_game('--no-intro')
        g.intro = None
        for cols, rows in ((60, 20), (140, 45)):
            g._apply_layout(cols, rows, reset_world=False)
            frame = g.render()
            self.assertIn(b'\x1b[H', frame)


@unittest.skipUnless(sys.platform.startswith('linux') or sys.platform == 'darwin', 'POSIX only')
class TestInstallScript(unittest.TestCase):
    def test_install_and_uninstall_in_temp_home(self):
        script = ROOT / 'install.sh'
        with tempfile.TemporaryDirectory() as home:
            env = {**os.environ, 'HOME': home, 'PATH': os.environ.get('PATH', '')}
            res = subprocess.run(['bash', str(script)], capture_output=True, env=env, timeout=20)
            self.assertEqual(res.returncode, 0, res.stderr.decode('utf-8', 'replace'))
            self.assertTrue((Path(home) / '.local' / 'bin' / 'cedar').is_symlink())
            installed = Path(home) / '.local' / 'share' / 'cedar' / 'cedar.py'
            self.assertTrue(installed.is_file())
            ver = subprocess.run([sys.executable, str(installed), '--version'],
                                 capture_output=True, timeout=20)
            self.assertEqual(ver.returncode, 0)
            res = subprocess.run(['bash', str(script), '--uninstall'],
                                 capture_output=True, env=env, timeout=20)
            self.assertEqual(res.returncode, 0)
            self.assertFalse((Path(home) / '.local' / 'bin' / 'cedar').exists())
            self.assertFalse((Path(home) / '.local' / 'share' / 'cedar').exists())


if __name__ == '__main__':
    unittest.main()
