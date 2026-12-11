"""외부 테스트 라이브러리 없이 실제 HTTP·SQLite·재시작을 검사."""
import http.cookiejar
import os
from pathlib import Path
import re
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
import urllib.parse
import urllib.error

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None
class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory();cls.db=Path(cls.tmp.name)/'test.sqlite3'
        with socket.socket() as s:s.bind(('127.0.0.1',0));cls.port=s.getsockname()[1]
        cls.base=f'http://127.0.0.1:{cls.port}';cls.start()
    @classmethod
    def start(cls):
        env={**os.environ,'DATABASE_URL':'sqlite:///'+str(cls.db),'PYTHONIOENCODING':'utf-8'}
        cls.process=subprocess.Popen([sys.executable,'-m','uvicorn','app.main:app','--host','127.0.0.1','--port',str(cls.port)],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:urllib.request.urlopen(cls.base,timeout=.5).close();return
            except (OSError,urllib.error.URLError):
                if cls.process.poll() is not None:raise RuntimeError('Server did not start')
                time.sleep(.1)
        raise RuntimeError('Server timeout')
    @classmethod
    def stop(cls):cls.process.terminate();cls.process.wait(timeout=10)
    @classmethod
    def tearDownClass(cls):cls.stop();cls.tmp.cleanup()
    def setUp(self):self.client=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()),NoRedirect())
    def request(self,path,data=None):
        request=urllib.request.Request(self.base+path,data=urllib.parse.urlencode(data).encode() if data is not None else None)
        try:r=self.client.open(request,timeout=5)
        except urllib.error.HTTPError as error:r=error
        with r:return r.status,r.read().decode(),r.headers
    def token(self,path='/notes/new'):
        status,body,_=self.request(path);self.assertEqual(status,200);return re.search(r'name="csrf" value="([^"]+)"',body).group(1)
    def test_crud_persistence_errors_and_prg(self):
        token=self.token();code,body,headers=self.request('/notes',{'title':'<script>bad()</script>','content':'내용','status':'learning','csrf':token})
        self.assertEqual(code,303);url=headers['Location'];self.assertTrue(url.startswith('/notes/'))
        code,body,_=self.request(url);self.assertEqual(code,200);self.assertIn('&lt;script&gt;',body);self.assertNotIn('<script>bad()',body)
        self.request(url);self.request(url)
        with sqlite3.connect(self.db) as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM notes').fetchone()[0],1)
        self.stop();self.start();self.assertEqual(self.request(url)[0],200)
        self.assertEqual(self.request('/notes',{'title':'','content':'x','status':'learning','csrf':token})[0],422)
        self.assertEqual(self.request(url,{'title':'수정','content':'수정 내용','status':'done','csrf':token})[0],303)
        self.assertIn('수정 내용',self.request(url)[1]);self.assertEqual(self.request(url+'/delete',{'csrf':token})[0],303);self.assertEqual(self.request(url)[0],404)
    def test_csrf_and_not_found(self):
        self.assertEqual(self.request('/notes',{'title':'x','content':'x','status':'learning','csrf':'wrong'})[0],403)
        self.assertEqual(self.request('/notes/999999')[0],404)
if __name__=='__main__':unittest.main()
