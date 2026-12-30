import unittest
from civilpaper import normalize_crossref,publication_view,publisher_pii,rank_recent
class IdentityTests(unittest.TestCase):
 def test_supported_links_and_pii(self):
  p='S0886779826009235'
  self.assertEqual(publisher_pii('https://www.sciencedirect.com/science/article/pii/'+p+'?dgcid=rss'),p)
  self.assertEqual(publisher_pii('https://api.elsevier.com/content/article/PII:'+p),p)
  self.assertEqual(publisher_pii('https://example.com/pii/'+p),'')
 def test_doi_required_and_only_unique_publisher_key_merges(self):
  d='10.1234/test';p='S0886779826009235';j='TUST';title='An illustrative paper'
  row,_=normalize_crossref({'DOI':d,'title':[title],'container-title':[j],'alternative-id':[p]},'crossref')
  candidate={'id':'rss:1','doi':'','title':title,'journal':j,'link':'https://www.sciencedirect.com/science/article/pii/'+p,'sources':['rss'],'match':99}
  other=dict(candidate,id='rss:2',link='https://example.com/same-title')
  rows={x['id']:x for x in [row,candidate,other]};data={'rows':rows,'daily_new':list(rows)}
  yes,no,linked=publication_view(data)
  self.assertEqual((len(yes),len(no),linked),(1,1,1));self.assertEqual(yes[row['id']]['sources'],['crossref','rss']);self.assertEqual(no[0]['id'],'rss:2');self.assertEqual(row['sources'],['crossref']);self.assertNotIn('rss:1',[x['id'] for x in rank_recent(data)])
  rows['doi:10.1234/second']=dict(row,id='doi:10.1234/second',doi='10.1234/second')
  self.assertEqual(publication_view(data)[2],0)
