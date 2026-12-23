"""Builds sharepoint/d23-app.txt (the real-use D23) from index.html (the demo). Run: python3 tools/build_d23.py"""
import json,re,struct,os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
s=open('index.html').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)>=1 if n==0 else s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def cut(a,b,new=''):
    global s
    i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
# ---- page ----
s=re.sub(r'<meta name="claude:search"[^>]*>\n','',s)
cut('<div class="strip">','<h1>D23','<div class="strip"><span>Working copy. The supply system and the signed paperwork stay the official record.</span><span class="who"><span id="net" role="status"></span><b id="me"></b><button data-m="set">Settings</button></span></div>\n')
cut('<p id="other"','</header>')
# ---- settings and storage ----
cut('// ---- Change these for your shop ----','const COND_' if 'const COND_' in s else 'const SRC=',"""// Stock numbers and limits live in the data file. Change them with the Settings button.
let STOCK={};
""")
rep("const SRC=['DMS','Other unit','MRSP'],COND=","const COND=")
rep(",LIMIT={quiet:5,held:14,supply:14};",";let LIMIT={quiet:5,held:14,supply:14};")
cut('const PEOPLE=','const TAB=')
cut('function sample(){','let tab=',r"""const n13=x=>norm(x).slice(0,13),stk=x=>STOCK[n13(x)]||extra[n13(x)];
let S={items:[],ev:[]},ME='',LAST=null,busy=false,extra={},hold=null,ready=false;
// ---- Saving: one text file in this site's own Documents library, read and written as the signed-in person. ----
const FILE='d23-data.txt',LIB='Shared Documents';
const SITE=PAGE.pathname.replace(/\/(sitepages|_layouts)\/.*$/i,'').replace(/\/[^\/]*\.aspx$/i,'').replace(/\/+$/,'');
const q1=x=>decodeURIComponent(x).replace(/'/g,"''").split('/').map(encodeURIComponent).join('/'),FOLDER=q1(SITE+'/'+LIB),PATH=q1(SITE+'/'+LIB+'/'+FILE);
const why=(r,what)=>Object.assign(new Error(r.status===403||r.status===401?`The site didn't let you ${what} (code ${r.status}). Refresh the page. If it happens again, you may not have edit rights to Documents.`:`The site couldn't ${what} (code ${r.status}).`),{code:r.status});
const ask=async(u,o)=>{try{return await fetch(SITE+'/_api/'+u,{credentials:'same-origin',cache:'no-store',...o})}catch{throw new Error("Can't reach the site. Check your connection.")}};
const J={Accept:'application/json;odata=nometadata'};
const io={async me(){const r=await ask('web/currentuser?$select=Title',{headers:J});if(!r.ok)throw why(r,'read your name');const n=(await r.json()).Title;if(!n)throw new Error("The site didn't give your name, so entries can't be signed.");return n},
async read(){const r=await ask(`web/GetFileByServerRelativeUrl('${PATH}')/$value`);if(!r.ok)throw why(r,'open the data file');return r.text()},
async key(){const r=await ask('contextinfo',{method:'POST',headers:J});if(!r.ok)throw why(r,'save');return(await r.json()).FormDigestValue},
async create(t){const r=await ask(`web/GetFolderByServerRelativeUrl('${FOLDER}')/Files/add(url='${FILE}',overwrite=false)`,{method:'POST',headers:{...J,'X-RequestDigest':await io.key()},body:t});if(!r.ok)throw why(r,'create the data file')},
async write(t){const r=await ask(`web/GetFileByServerRelativeUrl('${PATH}')/$value`,{method:'POST',headers:{'X-RequestDigest':await io.key(),'X-HTTP-Method':'PUT'},body:t});if(!r.ok)throw why(r,'save')}};
function take(t){let d;try{d=JSON.parse(t)}catch{}
if(!d||d.v!==1||!Array.isArray(d.items)||!Array.isArray(d.ev)||!d.set||d.items.some(j=>!Number.isInteger(j.id)||!TAB[j.tab]||!ST[j.state]||!/^[A-Z0-9]{14,15}$/.test(j.doc)||(j.state==='in'&&!j.turn))||d.ev.some(e=>e.id&&!d.items.some(j=>j.id===e.id)))throw new Error(`${FILE} is damaged or was edited by hand. Nothing was changed. In Documents, open its Version history and restore the last good one.`);
S=d;LAST=t;STOCK=d.set.stock||{};LIMIT={quiet:5,held:14,supply:14,...d.set.limit};return true}
const net=t=>{$('net').textContent=t},clock=()=>net('Up to date '+hm(Date.now()));
// Every save: read the newest file, make the change, write it, read it back. If any step fails, nothing on screen changes.
async function commit(fn){if(busy)return'Still saving the last one.';busy=true;net('Saving...');let old=LAST;
try{const t=await io.read(),changed=t!==LAST;if(changed)take(t);old=LAST;hold={};const x=fn(changed);const msg=hold.m;hold=null;if(x){take(old);clock();return x}
S.rev=(S.rev||0)+1;S.key=ME+' '+Date.now()+' '+Math.random();const out=JSON.stringify(S);await io.write(out);
let back;try{back=await io.read()}catch{throw new Error("It may have saved, but that couldn't be checked. Refresh the page and look before you try again.")}
if(back!==out)throw new Error('Someone else saved at the same moment. Check the list, then try again.');take(out);clock();if(msg)toast(msg)}
catch(e){hold=null;try{take(old)}catch{}net('Not saved');return'Not saved. '+e.message}finally{busy=false}}
async function refresh(){if(busy||!ready||$('dlg').open)return;busy=true;try{const t=await io.read();if(t!==LAST){take(t);if(!$('dlg').open)draw()}clock()}catch(e){net("Can't refresh. "+e.message)}finally{busy=false}}
const poll=setInterval(()=>{if(!document.defaultView)return clearInterval(poll);refresh()},45000);
""")
rep("const save=()=>{try{localStorage.setItem(KEY,JSON.stringify(S))}catch{}},toast=m=>{","const toast=m=>{if(hold){hold.m=m;return}")
s=s.replace('S.me','ME')
s=s.replace('${j.doc}','${esc(j.doc)}').replace('${k.doc}','${esc(k.doc)}').replace('<b>${e.k}</b>','<b>${esc(e.k)}</b>')
rep("Math.max(...S.items.map(k=>k.id))","Math.max(0,...S.items.map(k=>k.id))");rep("Math.max(...S.items.map(j=>j.id))","Math.max(0,...S.items.map(j=>j.id))")
# ---- main screen ----
rep('<button data-m="idea">The idea</button>','')
rep('<br><span class="soft">${esc(j.nsn)}</span></td>','<br><span class="soft">${esc(j.nsn)}${j.qty>1?\', qty \'+esc(j.qty):\'\'}</span></td>')
rep("'<p style=\"padding:20px 0\">Nothing here with this view and search.</p>'","'<p style=\"padding:20px 0\">'+(mine().length?'Nothing here with this view and search.':'Nothing logged yet. Press Import D23 to load what supply says you have, or Log an issue for something you were just handed.')+'</p>'")
# ---- popups ----
rep(",hint=j=>P(`<span class=\"soft\">For this demo the number is ${esc(j.doc)}.</span>`);",";const SR=v=>I('sr',`list=\"srcs\" placeholder=\"e.g. DMS\" value=\"${esc(v)}\"`);");rep("+hint(j)","",2)
rep("X('sr',opts([...new Set([...SRC,...(j.src?[j.src]:[])])],'Select',j.src))","SR(j.src)");rep("X('sr',opts(SRC,'Select'))","SR('')")
rep("X('it',opts(Object.entries(STOCK),'Select')),1)","X('it',opts(Object.entries(STOCK),'Select')),1)+(Object.keys(STOCK).length?'':P('<b>No stock numbers set up yet.</b> Close this and add them with Settings, or import a D23 first.'))")
rep("item:tab==='wt'?STOCK[V('it')]:V('it')","item:tab==='wt'?stk(V('it')):V('it')")
cut("idea:()=>","imp:()=>",r"""set:()=>({t:'Settings',go:'Save settings',h:P('Everyone who uses this page shares these settings.')+F('st','Wheel and tire stock numbers. One per line: number, comma, name',`<textarea id="st" rows="6" placeholder="13-digit number, KC-135 main wheel">${esc(Object.entries(STOCK).map(([k,v])=>k+', '+v).join('\n'))}</textarea>`,1)+F('l1','Flag if no update for this many days',I('l1',`min="1" value="${esc(LIMIT.quiet)}"`,'number'))+F('l2','Flag if held this many days',I('l2',`min="1" value="${esc(LIMIT.held)}"`,'number'))+F('l3','Flag if turned in this many days ago and still open',I('l3',`min="1" value="${esc(LIMIT.supply)}"`,'number')),
run(){const o={};for(const l of $('st').value.split('\n')){if(!l.trim())continue;const i=l.indexOf(','),k=norm(i<0?l:l.slice(0,i)),v=i<0?'':l.slice(i+1).trim();if(!/^\d{4}[A-Z0-9]{9}[A-Z0-9]{0,2}$/.test(k)||!v)return'Check this line: '+l.trim()+'. It needs a 13-digit stock number, a comma and a name.';o[k.slice(0,13)]=v}
const L=['l1','l2','l3'].map(i=>+V(i));if(L.some(n=>!(n>=1)))return'Each number of days has to be 1 or more.';S.set={...S.set,stock:o,limit:{quiet:L[0],held:L[1],supply:L[2]}};ev(null,'Settings','Settings changed. '+Object.keys(o).length+' stock numbers');toast('Settings saved')}}),
""")
rep("press Ctrl+A, then Ctrl+C, and paste it here. Made-up data only in this demo.`","clear any filters, press Ctrl+A, then Ctrl+C, and paste it here with Ctrl+V.`")
rep("""I('sh','value="RE"')""","""I('sh',`value="${esc(S.set.shops||'')}" placeholder="e.g. RE"`)""")
rep('<button type="button" id="sam">Use a made-up D23</button>','')
rep("$('sam').onclick=()=>{$('dr').value=sampleD();$('full').checked=true;preview()};","")
rep("$('sh').oninput=()=>$('res').innerHTML=''}}","$('sh').oninput=()=>$('res').innerHTML='';extra={}}}")
rep("['You made a mistake',","['Someone else is using it too','The page checks for changes every 45 seconds, and again before each save.'],['It says Not saved','Nothing was logged. Read the reason, refresh the page and do it again.'],['You made a mistake',")
# ---- import ----
cut("function read(){","function preview(){",r"""const POS={doc:0,nsn:2,qty:3,stat:5,dloc:8,days:9,noun:11,shop:12,src:13},HEAD={doc:/^(DOCUMENT|DOC)(NUMBER|NUM|NBR|NO)?$/,nsn:/^(NSN|STOCK(NUMBER|NUM|NBR|NO)?)$/,qty:/^(QTY|QUANTITY)$/,stat:/^(CURDIFMSTATCD|CURRENTSTATUS|CURSTATUS)$/,dloc:/^LOCATION$/,days:/^ISU(DIFM|CAL)DAYS$/,noun:/^(NOMENCLATURE|NOUN)$/,shop:/^REPAIRSHOP$/,src:/^STATUS$/},isDoc=d=>/^[A-Z0-9]{6}\d{4}[A-Z0-9]{4,5}$/.test(d);
// Excel puts quotes round a cell that has a line break in it, so split with care.
function cells(t){const out=[];let row=[],c='',q=false,st=true;for(let i=0;i<t.length;i++){const h=t[i];if(q){if(h==='"'){if(t[i+1]==='"'){c+='"';i++}else q=false}else c+=h}else if(h==='"'&&st){q=true;st=false}else if(h==='\t'){row.push(c);c='';st=true}else if(h==='\n'||h==='\r'){if(h==='\r'&&t[i+1]==='\n')i++;row.push(c);out.push(row);row=[];c='';st=true}else{c+=h;st=false}}
row.push(c);out.push(row);return q?t.split(/\r\n?|\n/).map(l=>l.split('\t')):out}
function read(){const seen=new Set(),out={keep:[],skip:0,all:seen,bad:[],sci:0,dup:0,head:false,other:{}},sh=V('sh').toUpperCase().split(/[ ,]+/).filter(Boolean);let map=null;
cells($('dr').value).map(r=>r.map(c=>c.replace(/\s+/g,' ').trim())).forEach(r=>{if(!r.some(Boolean))return;
const names=r.map(norm),hd=names.findIndex(x=>HEAD.doc.test(x)),hn=names.findIndex(x=>HEAD.nsn.test(x));if(hd>=0&&hn>=0){map={};for(const k in HEAD)map[k]=names.findIndex(x=>HEAD[k].test(x));out.head=true;return}
const off=map?0:names.findIndex(isDoc),c=k=>{const i=map?map[k]:POS[k]+Math.max(0,off);return i<0?'':r[i]||''},d=norm(c('doc')),raw=c('nsn'),nsn=norm(raw);
if(!isDoc(d)){if(map?(d||nsn):r.length>8&&nsn.length>=11)out.bad.push(c('doc')||'blank');return}
if(seen.has(k14(d)))return out.dup++;seen.add(k14(d));if(/^\d(\.\d+)?E\+?\d+$/i.test(raw))return out.sci++;
const noun=c('noun'),shop=c('shop').toUpperCase(),wt=shop==='WT'||/\b(TIRE|WHEEL)\b/i.test(noun);
if(tab==='wt'?!stk(nsn):wt||(sh.length&&!sh.includes(shop))){out.skip++;if(tab==='wt'&&wt&&nsn.length>=13){const o=out.other[n13(nsn)]??={n:0,noun};o.n++}return}
const src=c('src'),g=c('stat');out.keep.push({doc:d,nsn,qty:parseInt(c('qty'))||1,stat:g==='-'?'':g,dloc:c('dloc'),days:Math.max(0,parseInt(c('days'))||0),item:stk(nsn)||noun||'Unknown item',shop,src:/^ISU FROM /i.test(src)?src.slice(9):''})});return out}
""")
rep("const r=read(),el=$('res');if(!r.keep.length){el.innerHTML=","const r=read(),el=$('res'),oth=Object.entries(r.other),pick=oth.length?`<h3>Wheel and tire stock numbers that aren't on your list: ${oth.length}</h3><p class=\"soft\">Fix the name if it needs it, then press Mine for each one your shop tracks. Leave the rest.</p>`+oth.map(([k,o],i)=>`<div class=\"row\" style=\"margin-top:6px\"><span class=\"mono\" style=\"width:130px\">${esc(k)}</span><input id=\"o${i}\" style=\"flex:1 1 200px;width:auto\" aria-label=\"Name for ${esc(k)}\" value=\"${esc(o.noun)}\"><span class=\"soft\">${o.n} on this D23</span><button type=\"button\" data-own=\"${esc(k)}\" data-n=\"${i}\">Mine</button></div>`).join(''):'';\nconst wire=()=>el.querySelectorAll('[data-own]').forEach(b=>b.onclick=()=>{const v=V('o'+b.dataset.n);if(!v){$('o'+b.dataset.n).focus();return}extra[b.dataset.own]=v;preview()});\nif(r.sci){el.innerHTML=`<p class=\"err\">${r.sci} stock ${r.sci===1?'number is':'numbers are'} shortened by Excel (like 1.63E+12). In Excel, set that column to Number with 0 decimals, then copy and paste again.</p>`;return}\nif(!r.keep.length){el.innerHTML=")
rep("starting at the document number column.')+'</p>';return}","starting at the document number column.')+'</p>'+pick;wire();return}")
rep("const full=$('full').checked,","const full=$('full').checked&&!r.bad.length,")
rep("on=new Set(r.keep.map(x=>k14(x.doc)))","on=r.all")
rep("""`:''}</p>`+sec('Will open'""","""`:''}${r.dup?` ${r.dup} repeated document ${r.dup===1?'number':'numbers'} counted once.`:''}${r.head?'':' No column names were copied, so the usual D23 column order was used. Check the items below look right.'}</p>`+(r.bad.length?`<p class="err">${r.bad.length} ${r.bad.length===1?'row has a document number':'rows have document numbers'} that can't be read: ${r.bad.slice(0,5).map(esc).join(', ')}. Nothing will close until that is fixed.</p>`:'')+pick+sec('Will open'""")
rep("""(full?'':'<p class="err" style="margin-top:10px">Nothing will close, because""","""(full||r.bad.length?'':'<p class="err" style="margin-top:10px">Nothing will close, because""")
rep("""id="app">Apply and log</button></div>';""","""id="app">Apply and log</button></div><p class="err" id="aerr" role="alert"></p>';wire();""")
rep("$('app').onclick=()=>{const n=Date.now();","$('app').onclick=async e=>{const b=e.currentTarget;b.disabled=true;b.textContent='Saving...';const x=await commit(moved=>{if(moved)return'moved';const n=Date.now();S.set.stock={...S.set.stock,...extra};if(tab==='difm')S.set.shops=V('sh');")
rep("nsn:x.nsn,qty:1,","nsn:x.nsn,qty:x.qty,")
rep("save();$('dlg').close();view='act';draw();toast('D23 imported and logged')}}","toast('D23 imported and logged')});if(x){draw();preview();const a=$('aerr');if(a){a.textContent=x==='moved'?'Someone else just changed the list. This preview is new. Check it, then press Apply again.':x;a.scrollIntoView({block:'nearest'})}return}extra={};$('dlg').close();view='act';draw()}}")
# ---- submit ----
rep("cur={mode,i,run:m.run};","cur={mode,i,run:m.run,state:j?.state,ids:[...ticked]};$('names').innerHTML='';$('srcs').innerHTML=[...new Set(['DMS','MRSP',...S.items.map(k=>k.src)])].filter(Boolean).map(x=>`<option value=\"${esc(x)}\">`).join('');")
rep('<datalist id="names"></datalist>','<datalist id="names"></datalist><datalist id="srcs"></datalist>')
rep("$('f').onsubmit=e=>{e.preventDefault();if(!cur?.run)return;const x=cur.run();if(x){$('err').textContent=x;$('err').scrollIntoView({block:'nearest'});return}$('dlg').close();save();draw()};",r"""$('f').onsubmit=async e=>{e.preventDefault();if(!cur?.run||busy)return;const c=cur,b=$('ok'),l=b.textContent;b.disabled=true;b.textContent='Saving...';
const x=await commit(moved=>{const j=c.i?get(c.i):null;if(moved&&((c.i&&j?.state!==c.state)||(['seen','move'].includes(c.mode)&&!c.i&&c.ids.some(i=>get(i)?.state!=='held'))||c.mode==='set'))return c.mode==='set'?'Someone else just changed something. Close this, open Settings again and redo it.':'Someone else just changed this. Close this and check the record before you try again.';return MODE[c.mode](j).run()});
b.disabled=false;b.textContent=l;if(x){$('err').textContent=x;$('err').scrollIntoView({block:'nearest'});draw();return}$('dlg').close();draw()};
$('dlg').addEventListener('cancel',e=>{if(busy)e.preventDefault()});""")
rep("const b=e.target.closest('button');if(!b)return;const d=b.dataset;","const b=e.target.closest('button');if(!b||busy&&b.closest('dialog')||!ready)return;const d=b.dataset;")
cut("$('me').innerHTML=opts(PEOPLE","}\n</script>",r"""const wall=(h,b)=>{$('main').innerHTML=`<div class="res" style="padding:28px 24px;max-width:640px">${h}<div class="row" style="margin-top:14px"><button class="go" id="wb">${b}</button></div><p class="err" id="we" role="alert"></p></div>`};
async function start(){$('main').innerHTML='<p style="padding:28px 24px">Opening your D23 records...</p>';try{ME=await io.me();$('me').textContent=ME;take(await io.read());ready=true;clock();draw()}
catch(e){if(e.code===404&&ME){wall(`<h3>First time on this site</h3><p>No records file was found. Pressing the button makes an empty one called ${FILE} in this site's Documents. Everyone who can edit Documents will be able to use it.</p>`,'Start with an empty list');$('wb').onclick=async()=>{$('wb').disabled=true;try{const t=JSON.stringify({v:1,rev:0,items:[],ev:[{at:Date.now(),by:ME,id:0,tab:'wt',k:'Started',t:'New empty list'}],set:{stock:{},shops:'',limit:{quiet:5,held:14,supply:14}}});await io.create(t);await start()}catch(x){$('wb').disabled=false;$('we').textContent=x.message}}}
else{wall(`<h3>The D23 records didn't open</h3><p>${esc(e.message)}</p>`,'Try again');$('wb').onclick=start}}}
start();
""")
for bad in('sample','Made-up','made-up','demo','Demo','X999','PEOPLE','localStorage'):assert bad not in s.replace("DemoX",""),(bad,s[max(0,s.find(bad)-80):s.find(bad)+60])
# ---- wrap for the loader ----
js=re.findall(r'<script>(.*?)</script>',s,re.S);assert len(js)==1
html=re.sub(r'<script>.*?</script>','',s,flags=re.S)
out='''<!-- D23 accountability, working version. Put this file in the site's Documents library as d23-app.txt. It holds no records. -->
<style>.d23w iframe{display:block;width:100%;height:1100px;border:0}</style>
<div class="d23w"></div>
<script type="text/javascript">
(function(){
var PAGE=window.location,host=document.querySelector('.d23w'),HTML='''+json.dumps(html).replace('<','\\u003c')+''';
if(!host)return;var f,d;
function app(window,document,navigator){'''+js[0]+'''}
function show(){host.innerHTML='';f=host.ownerDocument.createElement('iframe');f.title='D23 accountability';host.appendChild(f);d=f.contentDocument;d.open();d.write(HTML);d.close();app(f.contentWindow,d,f.contentWindow.navigator)}
show();
// If SharePoint moves the web part, the frame empties. Put it back.
var tries=0,t=setInterval(function(){if(!host.isConnected){clearInterval(t);return}if(f.contentDocument!==d||!d.querySelector('h1')){if(++tries>20){clearInterval(t);return}show()}},1000);
})();
</script>
<!-- END OF FILE -->
'''
i=out.index('<script');out=out[:i]+re.sub(r'[^\x00-\x7f]',lambda m:''.join('\\u%04x'%u for u in struct.unpack('>%dH'%(len(m[0].encode('utf-16-be'))//2),m[0].encode('utf-16-be'))),out[i:])
assert out.isascii();open('sharepoint/d23-app.txt','w').write(out);print('d23-app.txt',len(out))
