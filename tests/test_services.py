import os,json,tempfile,unittest,datetime as dt
from pathlib import Path
from unittest.mock import patch
import civilpaper as c
from tools.notify import prepare
class ServicesTest(unittest.TestCase):
 env={'AI_ENABLE':'true','AI_FREE_CONFIRMED':'true','AI_BASE_URL':'https://example.org/v1','AI_API_KEY':'NONSECRET-FIXTURE','AI_MODEL':'gpt-6.2-astra'}
 def test_missing_inputs_never_enable(self):
  for key in self.env:
   with patch.dict(os.environ,{k:v for k,v in self.env.items() if k!=key},clear=True): self.assertFalse(c.ai_configured(),key)
 def test_model_and_effort(self):
  with patch.dict(os.environ,self.env,clear=True),patch('civilpaper.request',return_value=json.dumps({'model':'gpt-6.2-astra','choices':[{'message':{'content':'{}'}}]}).encode()) as req:
   self.assertEqual(c.request_summary('sample','public evidence'),{})
   p=req.call_args.kwargs['payload'];self.assertEqual(p['model'],'gpt-6.2-astra');self.assertEqual(p['reasoning_effort'],'ultra');self.assertEqual(req.call_args.kwargs['retries'],0)
 def test_no_fallback(self):
  with patch.dict(os.environ,self.env,clear=True),patch('civilpaper.request',return_value=b'{"model":"other"}'):
   with self.assertRaisesRegex(ValueError,'model identity'): c.request_summary('title','evidence')
 def test_public_output_has_no_credentials(self):
  with patch.dict(os.environ,self.env,clear=True),tempfile.TemporaryDirectory() as d:
   out=Path(d);m=c.build(c.seed({},None),out);raw=(out/'index.html').read_text()+(out/'status.json').read_text()
   self.assertTrue(m['services']['ai_configured']);self.assertFalse(m['services']['push_configured'])
   self.assertNotIn('NONSECRET-FIXTURE',raw);self.assertNotIn('https://example.org/v1',raw)
 def test_brief_push_and_missing_abstract(self):
  now=dt.datetime.fromisoformat('2026-12-31T12:00:00+08:00')
  m={'mode':'live','date':'2026-12-31','new_count':2,'selected':2,'briefs':[{'title':'An article','note':'示例摘要'},{'title':'Second article','note':''}]}
  result=prepare(m,'https://lucio911.github.io/civilpaper-phase0/',now)
  self.assertIn('An article：示例摘要',result['message']);self.assertIn('Second article（仅题录）',result['message']);self.assertNotIn('delay',result)
