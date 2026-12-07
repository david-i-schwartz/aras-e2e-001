# usage: throttle_run.py RATE TESTFILE SITE  -- runs the test with Chromium CPU throttled by RATE on every page
import sys, runpy
from playwright.sync_api._generated import BrowserContext
RATE = float(sys.argv[1]); test = sys.argv[2]
orig = BrowserContext.new_page
def new_page(self, *a, **k):
    pg = orig(self, *a, **k)
    cdp = self.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate', {'rate': RATE})
    return pg
BrowserContext.new_page = new_page
sys.argv = [test, sys.argv[3]]
runpy.run_path(test, run_name='__main__')
