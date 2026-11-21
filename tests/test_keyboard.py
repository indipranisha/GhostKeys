import json
import threading
import time
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from common import normalize, settings, delay
from mac_receiver import Gate, handler

class Backend:
    pid = 7
    held = False
    def __init__(self): self.output = []
    def check(self): pass
    def focus(self): return self.pid
    def escape(self): return self.held
    def emit(self, char): self.output.append(char)

class Tests(unittest.TestCase):
    def test_whitespace_unicode(self):
        backend = Backend()
        gate = Gate(backend)
        gate.arm()
        session = gate.begin()
        text = normalize('  a\r\n\r\n🙂 é  \n')
        for c in text: gate.key(session, c)
        self.assertEqual(''.join(backend.output), '  a\n\n🙂 é  \n')
        with self.assertRaises(ValueError): normalize('a\tb')

    def test_focus_and_stop(self):
        backend = Backend()
        gate = Gate(backend)
        with self.assertRaises(ValueError): gate.begin()
        gate.arm()
        session = gate.begin()
        with self.assertRaises(ValueError): gate.begin()
        backend.pid = 8
        with self.assertRaises(ValueError): gate.key(session, 'x')
        backend.pid = 7
        with self.assertRaises(ValueError): gate.key(session, 'x')
        gate.arm()
        session = gate.begin()
        backend.held = True
        with self.assertRaises(ValueError): gate.key(session, 'x')
        self.assertEqual(backend.output, [])

    def test_expiry(self):
        gate = Gate(Backend())
        gate.arm()
        session = gate.begin()
        gate.deadline = time.monotonic() - 1
        with self.assertRaises(ValueError): gate.key(session, 'x')

    def test_timing(self):
        class RNG:
            def uniform(self, low, high): return 1.5
        config = settings(60, 40, 1, 2)
        self.assertAlmostEqual(delay(39, config, RNG()), .2)
        self.assertAlmostEqual(delay(40, config, RNG()), 1.7)
        for args in [(0, 0, 1, 2), (60, 1, 2, 1), ('nan', 0, 1, 2)]:
            with self.assertRaises(ValueError): settings(*args)

    def test_http_auth_and_stop(self):
        backend = Backend()
        gate = Gate(backend)
        server = ThreadingHTTPServer(('127.0.0.1', 0), handler(gate, 'secret'))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        def post(path, data, token='secret'):
            req = Request(f'http://127.0.0.1:{server.server_port}/{path}', json.dumps(data).encode(), {'Authorization': 'Bearer ' + token})
            with urlopen(req, timeout=2) as res: return json.load(res)
        try:
            with self.assertRaises(HTTPError): post('begin', {}, 'wrong')
            with self.assertRaises(HTTPError): post('begin', {})
            gate.arm()
            session = post('begin', {})['session']
            post('key', {'session': session, 'char': ' '})
            post('stop', {})
            with self.assertRaises(HTTPError): post('key', {'session': session, 'char': 'x'})
            self.assertEqual(backend.output, [' '])
        finally:
            server.shutdown()
            server.server_close()
            thread.join()

if __name__ == '__main__': unittest.main()
