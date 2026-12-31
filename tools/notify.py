"""Send one private ntfy reminder only when explicitly enabled and the public page is verified.
Writes a durable date ledger before attempting POST. Never publishes notification credentials.
"""
from __future__ import annotations
import datetime as dt,json,os,pathlib,re,subprocess,sys,urllib.request
from zoneinfo import ZoneInfo
ROOT=pathlib.Path(__file__).resolve().parents[1];TZ=ZoneInfo('Asia/Shanghai')
def prepare(marker,url,now):
 if marker['mode']!='live':raise ValueError('sample does not qualify for daily notification')
 day=now.astimezone(TZ).date()
 if marker['date']!=day.isoformat():raise ValueError('stale report')
 if not url.startswith('https://lucio911.github.io/civilpaper-phase0/'):raise ValueError('unexpected Pages URL')
 payload={'title':'CivilPaper · '+day.isoformat(),'message':f"论文早报已更新：新发现 {marker['new_count']} 篇，精选 {marker['selected']} 篇。点击查看来源状态及论文。",'click':url,'tags':['books']}
 for row in marker.get('briefs',[])[:3]:
  title=' '.join(row.get('title','').split())[:130];note=' '.join(row.get('note','').split())[:100]
  if title:payload['message']+='\n• '+title+('：'+note if note else '（仅题录）')
 if marker.get('source_issues',0):payload['message']+=f" {marker['source_issues']} 个来源存在缺口，不能认定无新增。"
 target=dt.datetime.combine(day,dt.time(8,30),TZ);gap=(target-now.astimezone(TZ)).total_seconds()
 if gap>=20:payload['delay']=str(int(target.timestamp()))
 return payload
def post_once(state,day,payload,commit,send):
 if day in state:return 'no-retry'
 state[day]={'status':'reserved'};commit(state)
 try:accepted=send(payload)
 except Exception:accepted=False
 state[day]={'status':'accepted' if accepted else 'unconfirmed'};commit(state)
 return state[day]['status']
def main():
 marker=json.loads(pathlib.Path(sys.argv[1]).read_text());url=sys.argv[2]
 if os.getenv('GITHUB_ACTIONS')!='true' or os.getenv('GITHUB_REPOSITORY')!='lucio911/civilpaper-phase0' or os.getenv('NTFY_ENABLE')!='true':
  raise SystemExit('real notification not enabled')
 if os.getenv('NTFY_BASE_URL','https://ntfy.sh').rstrip('/')!='https://ntfy.sh':
  raise SystemExit('only approved HTTPS ntfy.sh endpoint accepted by this trial')
 topic=os.getenv('NTFY_TOPIC','');token=os.getenv('NTFY_TOKEN','')
 if not re.fullmatch(r'[A-Za-z0-9_-]{8,64}',topic) or not token:raise SystemExit('private topic and authorized token required')
 now=dt.datetime.now(dt.timezone.utc);p=prepare(marker,url,now)
 statepath=ROOT/'state/notification.json';state=json.loads(statepath.read_text()) if statepath.exists() else {}
 def commit(st):
  statepath.write_text(json.dumps(st,indent=2));rel=str(statepath.relative_to(ROOT))
  for args in [('add','--',rel),('commit','-m','Record CivilPaper notification state','--',rel),('push','origin','HEAD')]:
   subprocess.run(['git',*args],cwd=ROOT,check=True,capture_output=True)
 def send(payload):
  body=dict(payload,topic=topic)
  req=urllib.request.Request('https://ntfy.sh/',data=json.dumps(body,ensure_ascii=False).encode('utf-8'),headers={'Content-Type':'application/json','Authorization':'Bearer '+token})
  class NoRedirect(urllib.request.HTTPRedirectHandler):
   def redirect_request(self,*args):return None
  with urllib.request.build_opener(NoRedirect()).open(req,timeout=20) as r:return r.status==200 and bool(json.load(r).get('id'))
 result=post_once(state,marker['date'],p,commit,send)
 print('Delivery state:',result)
 if result=='unconfirmed': raise SystemExit('No ntfy acceptance receipt; do not automatically resend.')
if __name__=='__main__':main()
