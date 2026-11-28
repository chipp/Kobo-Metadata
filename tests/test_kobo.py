"""Run with calibre-debug tests/test_kobo.py after installing the built ZIP."""
from queue import Queue
from threading import Event
from unittest import TestCase, TestLoader, TextTestRunner
from unittest.mock import patch
from lxml import html
from calibre.customize.ui import find_plugin
from calibre.utils.logging import Log
from calibre.ebooks.metadata.book.base import Metadata

plugin = find_plugin('Kobo Metadata')
impl = plugin._impl

class KoboTests(TestCase):
    def test_wrong_edition_not_cached(self):
        worker = type(impl)(plugin)
        worker.access_denied = False
        worker.abort = Event()
        page = html.fromstring('<html/>')
        wrong = Metadata('Wrong', ['Author'])
        wrong.isbn = '9781448156061'
        with patch.object(worker, '_get_webpage', return_value=(page, False)), \
             patch.object(worker, '_parse_book_page', return_value=wrong), \
             patch.object(plugin, 'cache_identifier_to_cover_url') as cache:
            self.assertEqual(worker._fetch_metadata(['x'], plugin.prefs, 1, Log(), '9780306406157'), [])
            cache.assert_not_called()

    def test_cancelled_request_never_starts_browser(self):
        worker = type(impl)(plugin)
        worker.access_denied = False
        worker.abort = Event()
        worker.abort.set()
        self.assertEqual(worker._get_webpage('https://example.com', 1, Log()), (None, False))

    def test_challenge_stops_later_requests(self):
        worker = type(impl)(plugin)
        worker.access_denied = False
        worker.abort = Event()
        worker.deadline = __import__('time').monotonic() + 10
        worker.browser = None
        response = type('Response', (), {
            'content': b'<form id="challenge-form"></form>',
            'url': 'https://www.kobo.com/gb/en/search?q=x',
            'raise_for_status': lambda self: None,
        })()
        with patch.object(worker, '_get_session') as session:
            session.return_value.get.return_value = response
            self.assertEqual(worker._get_webpage('x', 1, Log()), (None, False))
            self.assertEqual(worker._get_webpage('x', 1, Log()), (None, False))
            self.assertEqual(session.return_value.get.call_count, 1)

    def test_expired_deadline_does_not_request(self):
        worker = type(impl)(plugin)
        worker.access_denied = False
        worker.abort = Event()
        worker.deadline = 0
        with patch.object(worker, '_get_session') as session:
            self.assertEqual(worker._get_webpage('x', 1, Log()), (None, False))
            session.assert_not_called()

    def test_invalid_isbn_does_not_search(self):
        q = Queue()
        with patch.object(type(impl), '_perform_search', side_effect=AssertionError('unexpected search')):
            impl.run_identify(q, 'title', ['author'], {'isbn': 'invalid'}, plugin.prefs, 1, Log(), Event())
        self.assertTrue(q.empty())

result = TextTestRunner(verbosity=2).run(TestLoader().loadTestsFromTestCase(KoboTests))
if not result.wasSuccessful():
    raise SystemExit(1)
