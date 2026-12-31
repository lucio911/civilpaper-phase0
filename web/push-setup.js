'use strict';
const $=id=>document.getElementById(id),set=s=>$('state').textContent=s;
const b64=b=>btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g,'-').replace(/\//g,'_').replace(/=+$/,'');
let reg=null,kp=null,config=null,active=null;
async function keys(){const k=await crypto.subtle.generateKey({name:'ECDSA',namedCurve:'P-256'},true,['sign','verify']);const raw=await crypto.subtle.exportKey('raw',k.publicKey),jwk=await crypto.subtle.exportKey('jwk',k.privateKey);return{raw,publicKey:b64(raw),privateKey:jwk.d}}
function resetCopy(){config=null;$('copy').disabled=true;$('save').textContent='等待复制配置'}
function render(){ $('bind').textContent=active?'重新绑定（替换旧订阅）':'绑定此手机';$('bind').disabled=!kp;$('clear').disabled=!active;$('local').disabled=Notification.permission!=='granted' }
async function init(){
 if(!isSecureContext||!('serviceWorker'in navigator)||!('PushManager'in window)||!('Notification'in window)||!crypto.subtle||!navigator.clipboard?.writeText){set('当前浏览器不支持安全推送，请切换至 Android Chrome。');return}
 try{await navigator.serviceWorker.register('./push-sw.js',{scope:'./'});reg=await navigator.serviceWorker.ready;if(location.hostname==='lucio911.github.io'&&!reg.scope.endsWith('/civilpaper-phase0/'))throw Error();active=await reg.pushManager.getSubscription();kp=await keys();render();set(active?'检测到已有订阅。若 Secret 已保存，不需要重新绑定。':'浏览器就绪，请点击绑定并允许通知。')}catch{set('无法初始化推送，请检查 Chrome 和网络。')}
}
$('bind').onclick=async()=>{
 if(!reg||!kp)return;if(active&&!confirm('重新绑定会使原手机配置失效。确定继续？'))return;$('bind').disabled=true;resetCopy();
 try{if(await Notification.requestPermission()!=='granted'){set('通知未授权。请在 Chrome 站点设置允许通知后打开本页。');return}
 if(active){await active.unsubscribe();active=null}
 active=await reg.pushManager.subscribe({userVisibleOnly:true,applicationServerKey:kp.raw});const s=active.toJSON();
 if(!s.endpoint||!s.keys?.auth||!s.keys?.p256dh||new URL(s.endpoint).hostname!=='fcm.googleapis.com'){await active.unsubscribe();active=null;throw Error()}
 config=JSON.stringify({publicKey:kp.publicKey,privateKey:kp.privateKey,subscription:s});kp=null;$('copy').disabled=false;set('绑定成功。请复制配置并保存到 GitHub Secret，再验证远程推送。')
 }catch{set('绑定未完成，请确认 Chrome、通知权限及 FCM 网络。')}finally{if(!kp)kp=await keys().catch(()=>null);render()}
};
$('copy').onclick=async()=>{if(!config)return;try{await navigator.clipboard.writeText(config);$('save').textContent='已复制！请直接粘贴到 GitHub WEB_PUSH_CONFIG Secret。'}catch{$('save').textContent='复制失败，请检查 Chrome 剪贴板权限。'}};
$('local').onclick=async()=>{if(Notification.permission!=='granted')return;try{await reg.showNotification('CivilPaper · 本机测试',{body:'本机通知可显示；远程推送仍需 GitHub 验证。',icon:'./icon-192.png',tag:'civilpaper-local-test'});set('已请求显示本机通知，请检查通知栏。')}catch{set('无法显示通知，请检查 Android 系统权限。')}};
$('clear').onclick=async()=>{if(!active||!confirm('确定取消此手机的订阅？'))return;try{await active.unsubscribe();active=null;resetCopy();set('此手机订阅已取消，请删除旧 Secret。');render()}catch{set('取消未能确认，请重试或撤销站点通知权限。')}};
window.addEventListener('pagehide',()=>{config=null;kp=null});init();
