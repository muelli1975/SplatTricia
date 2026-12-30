"""Exercise the existing entry point and processing worker without a GPU."""
from concurrent.futures import Future
from pathlib import Path
import queue
import sys
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'src')]
import launcher
from splattricia import gui


def fake_app():
    return SimpleNamespace(_backend_ready=Future(), _closing=False, _backend_checked=False, is_running=False,
                           ui_queue=queue.Queue(), cancel_event=threading.Event(),
                           _on_controller_event=Mock(), error_log_lines=[], _finish_error=Mock(),
                           winfo_exists=lambda: False)


class StartupTest(unittest.TestCase):
    def test_ui_is_constructed_before_native_import_and_close_joins_loader(self):
        started = threading.Event()
        finish = threading.Event()
        order = []
        def prepare():
            order.append('backend')
            started.set()
            assert finish.wait(3)
            order.append('done')
        def construct(_):
            order.append('window')
            return app
        def loop():
            self.assertTrue(started.wait(3))
            self.assertFalse(app._backend_ready.done())
            finish.set()
        app = SimpleNamespace(mainloop=loop)
        with patch.object(gui, 'SplatTriciaApp', construct):
            gui.main(ROOT, prepare)
        self.assertEqual(order, ['window','backend','done'])
        self.assertIsNone(app._backend_ready.result())

    def test_immediate_job_waits_and_later_jobs_reuse_the_backend(self):
        app = fake_app()
        controller = Mock()
        controller.return_value.run.return_value = []
        module = SimpleNamespace(ProcessingController=controller, ProcessingCancelled=RuntimeError)
        waiting = threading.Event()
        original_wait = app.cancel_event.wait
        def wait(timeout):
            waiting.set()
            return original_wait(timeout)
        app.cancel_event.wait = wait
        def run():
            gui.SplatTriciaApp._processing_worker(app, None, ROOT, ROOT, False)
        with patch.dict(sys.modules, {'splattricia.controller':module}):
            worker = threading.Thread(target=run, daemon=True)
            worker.start()
            try:
                self.assertTrue(waiting.wait(2))
                controller.assert_not_called()
            finally:
                app._backend_ready.set_result(None)
                worker.join(3)
            self.assertFalse(worker.is_alive())
            run()
            self.assertEqual(controller.call_count, 2)
            for _ in range(2):
                self.assertEqual(app.ui_queue.get_nowait(), ('success',(0,0)))

    def test_cancel_during_loading_does_not_start_or_cancel_the_loader(self):
        app = fake_app()
        app.cancel_event.set()
        gui.SplatTriciaApp._processing_worker(app, None, ROOT, ROOT, False)
        self.assertEqual(app.ui_queue.get_nowait(), ('cancelled',None))
        self.assertFalse(app._backend_ready.done())

    def test_close_during_import_keeps_tk_alive_until_completion(self):
        app = fake_app()
        app._save_paths, app.after, app.withdraw, app.destroy = Mock(), Mock(), Mock(), Mock()
        app._finish_close = lambda: gui.SplatTriciaApp._finish_close(app)
        gui.SplatTriciaApp._on_close(app)
        gui.SplatTriciaApp._on_close(app)
        app._save_paths.assert_called_once()
        app.withdraw.assert_called_once()
        app.after.assert_called_once_with(40, app._finish_close)
        app.destroy.assert_not_called()
        app._backend_ready.set_exception(RuntimeError('unavailable'))
        gui.SplatTriciaApp._poll_ui_queue(app)
        app._finish_error.assert_not_called()
        app.after.call_args.args[1]()
        app.destroy.assert_called_once()

    def test_backend_error_reported_once_idle_or_busy(self):
        for busy in (True,False):
            app = fake_app()
            app.is_running = busy
            exc = RuntimeError('missing backend')
            app._backend_ready.set_exception(exc)
            if busy:
                gui.SplatTriciaApp._processing_worker(app, None, ROOT, ROOT, False)
            gui.SplatTriciaApp._poll_ui_queue(app)
            gui.SplatTriciaApp._poll_ui_queue(app)
            app._finish_error.assert_called_once_with(exc)
            self.assertIn('missing backend', app.error_log_lines[0])

    def test_packaged_checks_still_load_native_code_synchronously(self):
        for flag in ('--smoke-test','--self-test'):
            with patch.object(sys,'frozen',True,create=True), patch.object(sys,'argv',['app',flag]), \
                 patch.object(launcher,'install_portable_gsplat_backend') as init, \
                 patch.object(gui,'run_gui',return_value=0) as run:
                self.assertEqual(launcher.run(),0)
                init.assert_called_once_with()
                self.assertEqual(run.call_count, int(flag=='--self-test'))


if __name__ == '__main__':
    unittest.main()
