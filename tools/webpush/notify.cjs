'use strict';
const crypto=require('node:crypto'), fs=require('node:fs'), path=require('node:path'), cp=require('node:child_process'), webpush=require('web-push');
const ROOT=path.resolve(__dirname,'../..'), SITE='https://lucio911.github.io/civilpaper-phase0/';
function decode(v,n){if(typeof v!=='string'||!/^[A-Za-z0-9_-]+$/.test(v))throw Error('invalid key');const b=Buffer.from(v,'base64url');if(b.length!==n||b.toString('base64url')!==v)throw Error('invalid key');return b}
function validate(raw){
 if(typeof raw!=='string'||raw.length>12000)throw Error('invalid config');
 const a=JSON.parse(raw),s=a?.subscription;if(!s||typeof s.endpoint!=='string'||s.endpoint.length>4096)throw Error('invalid subscription');
 const u=new URL(s.endpoint);if(u.protocol!=='https:'||u.hostname!=='fcm.googleapis.com'||u.port||u.username||u.password||u.search||u.hash||!u.pathname.startsWith('/fcm/send/'))throw Error('unsupported endpoint');
 const priv=decode(a.privateKey,32),pub=decode(a.publicKey,65),curve=crypto.createECDH('prime256v1');curve.setPrivateKey(priv);if(!curve.getPublicKey().equals(pub))throw Error('key mismatch');decode(s.keys?.auth,16);crypto.ECDH.convertKey(decode(s.keys?.p256dh,65),'prime256v1');
 return{publicKey:a.publicKey,privateKey:a.privateKey,subscription:{endpoint:s.endpoint,keys:{auth:s.keys.auth,p256dh:s.keys.p256dh}}}
}
function date(now){const p=Object.fromEntries(new Intl.DateTimeFormat('en-US',{timeZone:'Asia/Shanghai',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).map(x=>[x.type,x.value]));return p.year+'-'+p.month+'-'+p.day}
function prepare(marker,url,now){const day=date(now);if(marker.mode!=='live'||marker.date!==day||url.replace(/\/$/,'')+'/'!==SITE)throw Error('stale or unexpected destination');const clean=s=>String(s||'').replace(/\s+/g,' ').trim();let body='新收录 '+Number(marker.new_count||0)+' 篇，精选 '+Number(marker.selected||0)+' 篇。';if(marker.source_issues)body+=' 部分来源有缺口。';for(const r of(marker.briefs||[]).slice(0,3)){const t=clean(r.title).slice(0,90), n=clean(r.note).slice(0,75);if(t)body+='\n• '+t+(n?'：'+n:'（仅题录）')}return{title:'CivilPaper · '+day,body,day}}
async function once(ledger,day,payload,commit,send){if(ledger[day])return'no-retry';ledger[day]={status:'reserved'};commit(ledger);let status='unconfirmed';try{const r=await send(payload);if(r.statusCode>=200&&r.statusCode<300)status='accepted'}catch(e){if(e&&[404,410].includes(e.statusCode))status='subscription-expired'}ledger[day]={status};commit(ledger);return status}
async function main(){
 if(process.env.GITHUB_ACTIONS!=='true'||process.env.GITHUB_REPOSITORY!=='lucio911/civilpaper-phase0'||process.env.WEB_PUSH_ENABLE==='false')throw Error('not authorized');
 const config=validate(process.env.WEB_PUSH_CONFIG);delete process.env.WEB_PUSH_CONFIG;
 const payload=prepare(JSON.parse(fs.readFileSync(process.argv[2],'utf8')),process.argv[3],new Date()),rel='state/notification.json',file=path.join(ROOT,rel),ledger=fs.existsSync(file)?JSON.parse(fs.readFileSync(file,'utf8')):{};
 function commit(x){fs.writeFileSync(file,JSON.stringify(x,null,2));for(const args of[['add','--',rel],['commit','-m','Record CivilPaper notification state','--',rel],['push','origin','HEAD']])cp.execFileSync('git',args,{cwd:ROOT,stdio:'pipe'})}
 const result=await once(ledger,payload.day,payload,commit,p=>webpush.sendNotification(config.subscription,JSON.stringify(p),{vapidDetails:{subject:SITE,publicKey:config.publicKey,privateKey:config.privateKey},TTL:86400,urgency:'normal',timeout:20000,contentEncoding:'aes128gcm'}));
 console.log('Web Push delivery state:',result);if(['unconfirmed','subscription-expired'].includes(result))process.exitCode=1;
}
if(require.main===module)main().catch(()=>{console.error('Web Push configuration, authorization or persistence failed; no sensitive details logged.');process.exitCode=1});
module.exports={validate,prepare,once};
