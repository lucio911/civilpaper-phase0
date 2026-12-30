import datetime as dt, json, pathlib, tempfile, unittest
from unittest.mock import patch
import civilpaper as c
from tools.notify import prepare,post_once
ROOT=c.ROOT
def record(i='one',title='Cyclic clay tunnel test',relation=None):
 d='10.1234/'+i
 row={'id':'doi:'+d,'doi':d,'title':title,'journal':'Demo','authors':[],'link':c.doi_link(d),'online':None,'issued':'2027-04','created':'2026-12-30','feed_date':None,'type':'journal-article','has_abstract':True,'relations':relation or [],'sources':['unit'],'first_seen':None,'last_seen':None}
 return c.join_rows(None,row,'2026-12-30')
class TestCore(unittest.TestCase):
 def test_doi_case(self):self.assertEqual(c.doi(' HTTPS://doi.org/10.1061%2FJGGEFK.GTENG-15294 '),'10.1061/jggefk.gteng-15294')
 def test_invalid_doi(self):self.assertEqual(c.doi('hello'), '')
 def test_dates(self):
  self.assertEqual(c.parts_date({'date-parts':[[2027,4]]}),'2027-04');self.assertIsNone(c.parts_date({'date-parts':[[2026,2,30]]}))
 def test_safe_https(self):
  self.assertEqual(c.safe_url('https://ascelibrary.org/action/showFeed?type=etoc&feed=rss&jc=jggefk'),'https://ascelibrary.org/action/showFeed?type=etoc&feed=rss&jc=jggefk')
 def test_url_safety(self):
  for s in ['http://example.com','https://127.0.0.1','https://10.1.2.3/','https://test.local','https://user:pass@example.com/','https://example.com/?api_key=abc','javascript:alert(1)']:
   self.assertEqual(c.safe_url(s),'',s)
 def test_namespace_rdf(self):
  x=b'<rdf:RDF xmlns:rdf="urn:rdf" xmlns:dc="urn:dc" xmlns="urn:rss"><item><title>One tunnel</title><link>https://doi.org/10.1234/abc</link><dc:identifier>doi:10.1234/ABC</dc:identifier><dc:date>2026-12-26T08:00:00Z</dc:date><coverDate>2027-03-01</coverDate><description>not an abstract</description></item></rdf:RDF>'
  row,abstract=c.parse_feed(x,'a','Journal')[0];self.assertEqual(row['doi'],'10.1234/abc');self.assertIsNone(row['online']);self.assertEqual(row['feed_date'],'2026-12-26');self.assertEqual(row['issued'],'2027-03-01');self.assertEqual(abstract,'')
 def test_atom(self):
  x=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>One</title><id>unique1</id><link href="https://example.com/article"/><updated>2026-12-30T09:30:00Z</updated></entry></feed>'
  r,_=c.parse_feed(x,'a','B')[0];self.assertTrue(r['id'].startswith('rss:'));self.assertEqual(r['feed_date'],'2026-12-30')
 def test_reject_html(self):
  with self.assertRaises(ValueError):c.parse_feed(b'<html/>','a','B')
 def test_reject_dtd(self):
  with self.assertRaises(ValueError):c.parse_feed(b'<!DOCTYPE x><rss/>','a','B')
 def test_no_doi_cross_source_weak_match_not_merge(self):
  x=b'<rss><channel><item><title>Same title</title><guid>1</guid><link>https://example.com/1</link></item></channel></rss>'
  a,_=c.parse_feed(x,'a','B')[0];b,_=c.parse_feed(x,'b','B')[0];self.assertNotEqual(a['id'],b['id'])
 def test_metadata_date_distinct(self):
  row,a=c.normalize_crossref({'DOI':'10.1234/abc','title':['Pile tunnel'],'container-title':['J'],'issued':{'date-parts':[[2027,3,1]]},'created':{'date-time':'2026-12-26T08:00:00Z'},'abstract':'<jats:p>Some text</jats:p>','type':'journal-article'},'cr')
  self.assertEqual(row['created'],'2026-12-26');self.assertEqual(row['issued'],'2027-03-01');self.assertIsNone(row['online']);self.assertEqual(a,'Some text');self.assertNotIn('abstract',row)
 def test_merge_and_first_seen(self):
  r=record();n=dict(r,sources=['other'],online='2026-12-26');m=c.join_rows(r,n,'2026-12-31');self.assertEqual(m['first_seen'],'2026-12-30');self.assertEqual(m['last_seen'],'2026-12-31');self.assertEqual(m['sources'],['other','unit']);self.assertEqual(m['online'],'2026-12-26')
 def test_seed_29(self):
  st=c.seed({},None);self.assertEqual(len(st['rows']),29);self.assertEqual(len(st['daily_new']),29);self.assertEqual(st['mode'],'seed')
 def test_source_health_failure_preserves_old(self):
  n=dt.datetime.fromisoformat('2026-12-31T00:00:00+00:00');st=c.blank();row=record();st['rows'][row['id']]=row;st['cursors']['a-crossref']='2026-12-28'
  conf={'journals':[{'id':'a','issn':'1111-2222','name':'A'}],'initial_lookback_days':7,'update_overlap_days':2,'request_gap_seconds':1,'max_pages_per_source':5}
  with patch('civilpaper.fetch_cr',side_effect=TimeoutError),patch('civilpaper.time.sleep'):
   out=c.collect(st,conf,n)
  self.assertEqual(out['health']['a-crossref']['status'],'unavailable');self.assertEqual(out['cursors']['a-crossref'],'2026-12-28');self.assertIn(row['id'],out['rows'])
 def test_partial_page_never_advance(self):
  n=dt.datetime.fromisoformat('2026-12-31T00:00:00+00:00');st=c.blank();r=record()
  conf={'journals':[{'id':'a','issn':'1111-2222','name':'A'}],'initial_lookback_days':7,'update_overlap_days':2,'request_gap_seconds':1,'max_pages_per_source':5}
  with patch('civilpaper.fetch_cr',return_value=([(r,'')],False,500)),patch('civilpaper.time.sleep'):
   out=c.collect(st,conf,n)
  self.assertEqual(out['health']['a-crossref']['status'],'partial');self.assertNotIn('a-crossref',out['cursors']);self.assertEqual(out['daily_new'],[r['id']])
 def test_version_not_double_selected_reverse(self):
  a=record('a','Cyclic clay tunnel crack pile full-field neural test');b=record('b','Cyclic clay tunnel test',[{'kind':'is-preprint-of','doi':a['doi']}])
  st=c.blank();st['rows']={r['id']:r for r in [a,b]};st['daily_new']=list(st['rows'])
  self.assertEqual(len(c.rank_recent(st)),1);self.assertEqual(len(st['rows']),2)
 def test_no_ai_for_metadata(self):
  st=c.blank();r=record();st['rows'][r['id']]=r
  self.assertEqual(c.ai_enrich(st,{},dt.datetime.now(dt.timezone.utc),True,model_call=lambda *x:1),0)
 def test_summary_no_evidence_and_number(self):
  base={k:{'text':'','evidence':''} for k in c.SUMMARY_KEYS};base['result']={'text':'误差 99%','evidence':'Reported 12% error.'};base['method']={'text':'采用模拟','evidence':'Simulations were conducted.'}
  out=c.check_summary(base,'Simulations were conducted. Reported 12% error.')
  self.assertEqual(out['result'],'');self.assertEqual(out['method'],'采用模拟')
 def test_summary_schema(self):
  with self.assertRaises(ValueError):c.check_summary({'result':1},'abc')
 def test_budget_and_persistence(self):
  st=c.blank();rows=[record(str(i)) for i in range(2)];st['rows']={i['id']:i for i in rows};a={i['id']:'Test evidence.' for i in rows};calls=[]
  def cb(*args):
   calls.append('called');raise OSError
  def save(st):calls.append('persist '+str(sum(st['ai_usage'].values())))
  now=dt.datetime.now(dt.timezone.utc)
  self.assertEqual(c.ai_enrich(st,a,now,True,model_call=cb,monthly_limit=1,persist=save),1)
  self.assertEqual(calls,['persist 1','called','persist 1']);self.assertEqual(c.ai_enrich(st,a,now,True,model_call=cb,monthly_limit=1),0)
 def test_s2_matches_exact_doi(self):
  rows=[record('x'),record('y')]
  response=[{'externalIds':{'DOI':'10.1234/x'},'abstract':'Public abstract sample.'},{'externalIds':{'DOI':'10.1234/not-y'},'abstract':'Wrong paper'}]
  with patch.dict('os.environ',{'S2_ENABLE':'true','S2_API_KEY':'MOCK-KEY'}),patch('civilpaper.request',return_value=json.dumps(response).encode()):
   self.assertEqual(c.fetch_s2_abstracts(rows),{rows[0]['id']:'Public abstract sample.'})
 def test_s2_disabled_no_calls(self):
  with patch.dict('os.environ',{'S2_ENABLE':'false'}),patch('civilpaper.request') as req:
   self.assertEqual(c.fetch_s2_abstracts([record()]),{});req.assert_not_called()
 def test_opml_no_tokens(self):
  with tempfile.TemporaryDirectory() as d:
   p=pathlib.Path(d)/'x.opml';p.write_text('<opml><body><outline text="A" xmlUrl="https://example.com/rss"/><outline text="B" xmlUrl="https://example.com/rss?token=xx"/><outline text="Same" xmlUrl="https://example.com/rss"/></body></opml>')
   self.assertEqual(len(c.import_opml(p,{'journals':[]})),1)
 def test_build_html_injection_escape(self):
  with tempfile.TemporaryDirectory() as d:
   st=c.seed({},None);r=record('evil','</script><img onerror=alert(1)>');st['rows'][r['id']]=r
   out=c.build(st,pathlib.Path(d));html=(pathlib.Path(d)/'index.html').read_text()
   self.assertNotIn('</script><img onerror',html);self.assertEqual(c.sha(html),out['sha256'])
 def test_schedule(self):
  t=dt.datetime.fromisoformat('2026-12-29T23:50:00+00:00');mark={'mode':'live','date':'2026-12-30','selected':3,'new_count':8}
  z=prepare(mark,'https://lucio911.github.io/civilpaper-phase0/',t)
  self.assertEqual(dt.datetime.fromtimestamp(int(z['delay']),dt.timezone.utc).isoformat(),'2026-12-30T00:30:00+00:00')
 def test_no_seed_notification(self):
  with self.assertRaises(ValueError):prepare({'mode':'seed','date':'2026-12-30'},'https://lucio911.github.io/civilpaper-phase0/',dt.datetime.now(dt.timezone.utc))
 def test_unknown_post_never_retry(self):
  st={};events=[]
  x=post_once(st,'2026-12-30',{},lambda s:events.append('persist'),lambda p:False)
  self.assertEqual(x,'unconfirmed');self.assertEqual(post_once(st,'2026-12-30',{},lambda s:events.append('persist'),lambda p:True),'no-retry');self.assertEqual(events,['persist','persist'])
if __name__=='__main__':unittest.main()
