#!/usr/bin/python

__author__ = "Joseph Walton <http://www.kafsemo.org/>"
__copyright__ = "Copyright (c) 2011 Joseph Walton"

import os, sys

curdir = os.path.abspath(os.path.dirname(sys.argv[0]))
srcdir = os.path.split(curdir)[0]
if srcdir not in sys.path:
  sys.path.insert(0, srcdir)
basedir = os.path.split(srcdir)[0]

import runpy
import unittest
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

import feedvalidator

class FeedValidatorTest(unittest.TestCase):
  def testPlainTextDoesnNotLookLikeAFeed(self):
    self.assertFalse(feedvalidator.sniffPossibleFeed("Not Found"))

  def testTrailingXmlLooksLikeAFeed(self):
    self.assertTrue(feedvalidator.sniffPossibleFeed('</rss>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('</feed>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('</rdf:RDF>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('</kml>'))

  def testLeadingXmlLooksLikeAFeed(self):
    self.assertTrue(feedvalidator.sniffPossibleFeed('<rss>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('<feed>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('<rdf:RDF>'))
    self.assertTrue(feedvalidator.sniffPossibleFeed('<kml>'))

  def testHtmlDoesNotLookLikeAFeed(self):
    self.assertFalse(feedvalidator.sniffPossibleFeed("<!DOCTYPE html>"))

  @unittest.skipUnless(find_spec('cgi') and find_spec('cgitb'), 'check.cgi requires CGI support')
  def testSourceListingIsSentOneLineAtATime(self):
    testdir = Path(__file__).resolve().parent
    home = testdir.parent.parent
    # Use the test config.py and leave the process exception handler alone.
    with patch.object(sys, 'path', [str(testdir)] + sys.path), \
         patch.dict(os.environ, FEEDVALIDATOR_HOME=str(home)), patch('cgitb.enable'):
      checker = runpy.run_path(str(home / 'check.cgi'))['checker_app']

    query = urlencode({'rawdata': '<rss version="2.0">\n\n</wrong>\n'})
    request = {'REQUEST_METHOD': 'GET', 'QUERY_STRING': query}
    response = checker(request, lambda status, headers: None)
    header = next(part for part in response if '<ol class="codeListing">' in part)
    self.assertNotIn('<li>', header)
    self.assertIn('id="l1"><code class="a">&lt;rss version="2.0"&gt;', next(response))
    self.assertIn('id="l2"><code class="a">&nbsp;', next(response))
    self.assertIn('id="l3"><code class="b">&lt;/wrong&gt;', next(response))
    self.assertIn('id="l4"><code class="a">&nbsp;', next(response))
    self.assertIn('</ol>', next(response))

def buildTestSuite():
  return unittest.TestLoader().loadTestsFromTestCase(FeedValidatorTest)

if __name__ == '__main__':
  unittest.main()
