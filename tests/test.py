"""Browsertest af Politiske afstemninger. Kræver Python-pakken playwright og Chrome. Kør: python3 tests/test.py [mappe til billeder]"""
from playwright.sync_api import sync_playwright
import base64, json, os, pathlib, re, struct, sys, tempfile, zlib
APP=(pathlib.Path(__file__).parent.parent/'index.html').as_uri()
O=(sys.argv[1] if len(sys.argv)>1 else tempfile.mkdtemp())+'/'; os.makedirs(O,exist_ok=True)
SVGLOGO='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 96"><path d="M4 4H76V52C76 74 58 86 40 92C22 86 4 74 4 52Z" fill="#c9c2b6"/></svg>'
def png(w,h):
    c=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+c(b'IDAT',zlib.compress(b''.join(b'\0'+b'\x50\x60\x70\xff'*w for _ in range(h))))+c(b'IEND',b'')
NAVN='Testperson Zebrasen'
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); c=b.new_context(viewport={'width':1300,'height':1000}); g=c.new_page(); err=[]; net=[]
    def lyt(q):
        q.on('pageerror',lambda e:err.append(str(e))); q.on('console',lambda m:m.type=='error' and err.append(m.text)); q.on('request',lambda r:r.url.startswith('http') and net.append(r.url))
    lyt(g); g.goto(APP); J=g.evaluate; g.screenshot(path=O+'tom.png')
    def ny(): J("()=>{s=init();ryd();hist=[];pos=-1;sync();commit()}")
    def fyld(t,klik=True):
        g.fill('#hurtig',t)
        if klik: g.click('#anvend')
    fejl=lambda t,som='fork':[f"{x['l']}: {x['t']}" for x in J("([t,s])=>forstå(t,s).fejl",[t,som])]
    antal=lambda k,v:J("([k,v])=>Object.values(s.pladser).filter(q=>k==='p'?parti(q.p)?.fork===v:q[k]===v).length",[k,v])
    # partier
    assert J("s.partier.map(p=>p.bogstav+p.fork+p.farve).join()")=='AS#F04D46,BRV#D2307E,CK#00583C,FSF#C52E26,ILA#002945,MM#842990,ODF#005CA9,VV#01438E,ÆDD#003D7F,ØEL#D0004D,ÅALT#00FF00,UP#808080'
    # nummerering
    vej="r=>{s.retning=r;let m=new Map([...numre()].map(([a,b])=>[b,a]));return[1,2,16,17,31].map(x=>m.get(x)).join()}"
    assert J(vej,'med')=='F,H1,H15,V15,V1' and J(vej,'mod')=='F,V1,V15,H15,H1'; J("s.retning='med'")
    # geometri: alle antal, former, med og uden formand, bred og smal
    assert J("""()=>{let bad=[],n=0;for(let form of Object.keys(KURVE))for(let f of[true,false])for(let smal of[true,false])for(let a=3;a<=60;a++)for(let e of'HV'){Object.assign(s,{form,formand:f,antal:a,ekstra:e});n++;let W=smal?424:590,P=placer(W,smal).p;
    if(new Set(P.map(q=>q.id)).size!==a)bad.push('antal '+form+a);for(let i=0;i<a;i++){if(Math.abs(P[i].x)+P[i].r>W/2+.01)bad.push('kant '+form+a);for(let j=0;j<i;j++)if(Math.hypot(P[i].x-P[j].x,P[i].y-P[j].y)<P[i].r+P[j].r+.5)bad.push('overlap '+form+a)}
    for(let r of['med','mod']){s.retning=r;if([...numre().values()].sort((x,y)=>x-y).some((x,i)=>x!==i+1))bad.push('nr '+a)}}return[n,bad]}""")==[1856,[]]
    # hurtig udfyldning
    ny(); fyld('2-9 = S'); assert antal('p','S')==8
    ny(); fyld('2 – 9, 12,16 = socialdemokratiet'); assert antal('p','S')==10
    g.click('#undo'); assert antal('p','S')==0
    J("s.retning='mod';sync()"); fyld('2-9=s'); J("s.retning='med';sync()"); assert J("[...numre()].filter(([i])=>pl(i).p).map(x=>x[1]).join()")=='24,25,26,27,28,29,30,31'
    ny(); T='1 = K\n2-9 = S\n32 = V\n9-2 = S\n5 = V\n6 = XY\n7 = F\n8\nUP = For\n10 = Et Navn'; F=fejl(T); print('\n'.join(F))
    assert len(F)==8 and F[0]=='3: Plads 32 findes ikke.' and '9-2' in F[1] and 'Plads 5 har allerede fået S i linje 2' in F[2] and 'listebogstavet for SF' in F[4] and 'Løsgængere' in F[6]
    fyld(T,False); assert g.is_disabled('#anvend') and J("Object.keys(s.pladser).length")==0; g.screenshot(path=O+'fejl.png')
    assert J("forstå('1 = A\\n2 = C\\n3 = Ø','bogstav').P.size")==3 and 'forkortelse' in fejl('1 = SF','bogstav')[0] and fejl('1 = SF') ==[]
    assert 'allerede' in fejl('1-5 = For\n5 = Imod')[0] and 'allerede' in fejl('S = For\nS = Imod')[0] and fejl('1 = S\n1 = S')==[]
    ny(); fyld('1-5 = S\n6 = UP\nS = Imod\nPlads 5 = For\n6 = For\n4 = Fraværende'); assert (antal('s','imod'),antal('s','for'),antal('s','fravaer'))==(3,2,1)
    fyld('S = For'); assert antal('s','fravaer')==1 and antal('s','imod')==0
    ny(); fyld(f'Plads\tNavn\tParti\n1\t{NAVN}\tK\n2\tAnden Person\tRV\n'); assert J("pl('F').n")==NAVN and antal('p','RV')==1
    fyld('2\tTredje Person'); assert J("pl('H1').n+parti(pl('H1').p).fork")=='Tredje PersonRV'
    fyld('3 = Fjerde Person (sf)\n4\tS'); assert J("pl('H2').n")=='Fjerde Person' and antal('p','SF')==1 and antal('p','S')==1
    assert 'står allerede' in fejl('5 = Ens Navn (S)\n6 = Ens Navn (S)')[0]
    # eksemplet
    g.click('#eks'); P=J("Object.fromEntries(taelPartier().map(([p,n])=>[p.fork,n]))"); assert P=={'S':8,'V':5,'K':4,'SF':3,'LA':3,'DF':2,'DD':2,'RV':1,'M':1,'EL':1,'UP':1}
    t=J("taelStemmer()"); assert (t['for'],t['imod'],t['undlod'],t['fravaer'],t['ukendt'])==(17,12,1,1,0) and 'Forslaget er vedtaget' in g.inner_text('#paper') and '17-12' in g.inner_text('#paper')
    g.screenshot(path=O+'eksempel.png')
    for v in ['afstemning','partier','begge','pladser']:
        g.click(f'button[data-v={v}]'); assert J("taelStemmer().for")==17
    # partiforklaring: skjult, men frem når forkortelsen ikke kan stå i cirklen
    har="fo=>/data-f=\"std-/.test(tegnAlt(fo).t)"
    g.click('button[data-v=partier]'); assert not J(har,'bred') and not J(har,'smal'); J("s.antal=55"); assert J(har,'smal') and not J(har,'bred'); J("s.antal=31;s.partiforklar=true"); assert J(har,'bred'); J("s.partiforklar=false;sync()")
    # udfald
    U="([f,i,u,x])=>udfald({for:f,imod:i,undlod:u,fravaer:0,inhabil:0,deltogikke:0,ukendt:x})"
    assert [J(U,x) for x in ([10,10,0,0],[16,14,0,1],[15,14,0,2],[31,0,0,0],[30,0,1,0],[5,9,0,0])]==['Stemmelighed','Forslaget er vedtaget','Afstemningen er ikke færdigregistreret','Enstemmigt vedtaget','Forslaget er vedtaget','Forslaget er forkastet']
    g.select_option('[data-s=resultat]','forkastet'); assert 'Passer ikke' in g.inner_text('#resnote'); g.select_option('[data-s=resultat]','auto')
    # klik, markering og pensel
    ny(); g.click('[data-id=H1]'); g.select_option('#boks [data-pa]',label='S – Socialdemokratiet'); g.fill('#boks [data-n]',NAVN); g.click('#boks [data-st=for]'); assert J("[pl('H1').n,parti(pl('H1').p).fork,pl('H1').s]")==[NAVN,'S','for']
    g.screenshot(path=O+'boks.png'); g.click('#boks [data-luk]')
    g.click('[data-id=H3]'); g.click('[data-id=H7]',modifiers=['Shift']); assert J("valgt.size")==5; g.click('[data-id=V2]',modifiers=['Control']); assert '6 pladser' in g.inner_text('#boks'); g.select_option('#boks [data-pa]',label='V – Venstre'); assert antal('p','V')==6
    assert '#f58b1b" stroke-width="4"' in g.inner_html('#paper') and '#f58b1b" stroke-width="4"' not in J("tegnAlt().t"); g.keyboard.press('Escape'); assert J("valgt.size")==0
    g.click('[data-pen=imod]'); g.click('[data-id=V5]'); g.click('[data-id=V6]'); assert antal('s','imod')==2; g.click('[data-pen=imod]')
    g.click('#flere'); g.click('[data-id=V8]'); g.click('[data-id=V9]'); assert J("valgt.size")==2; g.click('#flere')
    g.focus('[data-id=F]'); g.keyboard.press('Enter'); assert g.is_visible('#boks'); g.keyboard.press('Escape')
    J("g=>{pl('H1').p=s.partier[0].id;sync()}"); g.hover('[data-id=H1]'); assert g.inner_text('#svaev').split('\n')==[NAVN+' (S)','Socialdemokratiet','Stemte for'],g.inner_text('#svaev'); g.hover('[data-id=V12]'); assert g.inner_text('#svaev')=='Ikke udfyldt'; g.hover('[data-id=V2]'); assert g.inner_text('#svaev').startswith('Venstre (V)'); g.hover('[data-id=H1]'); g.screenshot(path=O+'svaev.png'); assert '<title>' not in g.inner_html('#paper')
    g.click('#export'); assert not g.is_checked('#mnavne') and NAVN not in g.input_value('#code'); g.check('#mnavne'); assert NAVN+' (' in g.input_value('#code'); g.uncheck('#mnavne'); g.click('#close'); g.mouse.move(5,5); assert g.is_hidden('#svaev')
    g.click('[data-rest=for]'); assert J("taelStemmer().ukendt")==0 and antal('s','imod')==2
    # antal
    g.click('#eks'); g.click('#minus'); assert g.is_visible('#sp') and 'M' in g.inner_text('#spi'); g.click('#spnej'); assert J("s.antal")==31 and g.input_value('#antal')=='31'
    g.fill('#antal','29'); g.keyboard.press('Enter'); g.wait_for_timeout(100); g.screenshot(path=O+'antal.png'); k=g.locator('#spi input:checked'); k.first.uncheck(); assert g.is_disabled('#spja'); g.check('#spi input[value=H2]'); g.click('#spja'); g.wait_for_timeout(250)
    assert J("s.antal")==29 and J("Object.keys(s.pladser).length")==29 and antal('p','S')==7; g.click('#undo'); assert J("s.antal")==31 and antal('p','S')==8
    J("opstil({formand:false})"); assert J("Object.keys(s.pladser).length")==31; g.click('#plus'); g.wait_for_timeout(250); assert J("s.antal")==33
    # bjælken følger salen
    F="fo=>[...tegnAlt(fo).t.matchAll(/data-f=\"(for|imod|undlod|fravaer)\"/g)].map(x=>x[1]).join()"
    ny(); fyld('1-17 = For\n18-31 = Imod'); assert J(F,'bred')==J(F,'smal')=='imod,for'
    x=J("tegnAlt('bred').t"); a=[float(v) for v in re.findall(r'<rect x="([\d.]+)" y="[\d.]+" width="[\d.]+" height="18"',x)]; c2=[float(v) for v in re.findall(r'data-f="[a-z]+"><circle cx="([\d.]+)"',x)]; assert len(a)==2 and all(abs(p+10.5-q)<1 for p,q in zip(a,c2)),(a,c2)
    ny(); fyld('1-17 = Imod\n18-31 = For'); assert J(F,'bred')=='for,imod'
    ny(); fyld('1,3,5,7,9,11,13,15,18,20,22,24,26,28,30 = For\n2,4,6,8,10,12,14,16,17,19,21,23,25,27,29,31 = Imod'); assert J(F,'bred')=='for,imod'
    g.click('#eks'); assert J(F,'bred')=='imod,undlod,fravaer,for'; g.screenshot(path=O+'bjaelke.png')
    for v in ('false','true'): assert 'af cirklen' not in J("v=>{s.visning='begge';s.partiforklar=v==='true';return tegnAlt('bred').t+tegnAlt('smal').t}",v)
    J("s.partiforklar=false"); g.click('button[data-v=begge]'); g.locator('#paper').screenshot(path=O+'begge-uden.png')
    # midten: kun kommunens navn, når stemmetallene står under grafikken
    g.select_option('#kommune','Vordingborg'); g.select_option('[data-s=resultat]','ingen'); M="()=>[...document.querySelectorAll('#paper svg>text')].map(e=>e.textContent)"
    for v in ('begge','afstemning'): g.click(f'button[data-v={v}]'); x=J(M); assert 'Vordingborg Kommune' in x and '17-12' not in x and '31 medlemmer' not in x
    g.locator('#paper').screenshot(path=O+'midt.png'); g.select_option('[data-s=resultat]','auto'); x=J(M); assert 'Forslaget er vedtaget' in x and '17-12' not in x; g.locator('#paper').screenshot(path=O+'midt-udfald.png')
    J("s.forklar=false;sync()"); assert '17-12' in J(M); J("s.forklar=true;s.midt='tal';sync()"); assert '17-12' in J(M); J("s.midt='auto';sync()"); g.click('button[data-v=partier]'); assert '31' in J(M); g.select_option('#kommune',''); g.click('button[data-v=afstemning]'); assert '17-12' in J(M)
    # ulige antal og mødetyper
    ny(); g.fill('#antal','30'); g.keyboard.press('Enter'); g.wait_for_timeout(100); assert J("s.antal")==31 and g.input_value('#antal')=='31' and '29 eller 31' in g.inner_text('#msg')
    g.fill('#antal','60'); g.keyboard.press('Enter'); assert J("s.antal")==59; g.click('#plus'); assert J("s.antal")==59; g.fill('#antal','3'); g.keyboard.press('Enter'); g.click('#minus'); assert J("s.antal")==3
    ny(); g.select_option('#type','udvalg'); x=J("tegnAlt().t"); assert J("s.antal")==7 and '>Formand</text>' in x and 'Borgmester' not in x; g.screenshot(path=O+'udvalg.png')
    g.select_option('#type','oekonomi'); assert J("s.antal")==7 and '>Borgmester</text>' in J("tegnAlt().t"); g.select_option('#type','byraad'); assert J("s.antal")==31
    fyld('1-31 = S'); g.select_option('#type','udvalg'); assert J("s.antal")==31 and antal('p','S')==31 and J("s.titel")=='Formand'; g.click('#undo'); assert J("s.titel+s.type")=='Borgmesterbyraad'
    assert J("tjek({...s,type:'udvalg'}).type")=='udvalg' and J("tjek({...s,antal:30,type:undefined}).antal")==30 # ældre projekter med lige antal åbnes uændret
    # kun stemmetal
    g.click('#eks'); g.check('[data-s=kuntal]'); 
    for k,v in {'for':17,'imod':12,'undlod':1,'fravaer':1}.items(): g.fill(f'[data-t={k}]',str(v))
    x=J("tegnAlt().t"); assert len(re.findall(r'<g data-id="[^"]+"><title>[^<]*</title><circle [^>]*fill="#8495AB"',x))==31 and 'Referatet oplyser ikke' in x and '17-12' in x and 'stemte for' not in ''.join(re.findall('<title>.*?</title>',x))
    assert 'passer' in g.inner_text('#status'); g.fill('[data-t=for]','18'); assert 'giver 32' in g.inner_text('#status'); g.screenshot(path=O+'kuntal.png')
    # egne lister
    g.click('#eks'); g.click('summary:has-text("Partier og lister")'); g.fill('#pnavn','Opdigtet Borgerliste'); g.fill('#pfork','s'); g.click('#pny'); assert 'bruges allerede' in g.inner_text('#pfejl'); g.fill('#pfork','obl'); g.click('#pny'); fyld('31 = OBL'); assert antal('p','OBL')==1 and antal('p','UP')==0
    # forsamling og gamle projekter
    klikket=set()
    def gem(e,n):
        if e in klikket: open(O+n,'wb').write(base64.b64decode(J("async e=>(await b64(await GEM[e]())).split(',')[1]",e))) # Chrome stopper efter ti downloads
        else:
            with g.expect_download() as d: g.click(f'[data-gem={e}]')
            d.value.save_as(O+n); klikket.add(e)
        return open(O+n,'rb').read()
    J("pl('F').n='"+NAVN+"';commit()"); gem('json','gammel.json'); foer=J("tegnAlt().t")
    g.click('#forsgem'); g.fill('#fnavn','Testby Byråd'); g.click('#spja'); g.wait_for_timeout(250); ny(); g.select_option('#fors','Testby Byråd'); assert antal('p','OBL')==1 and J("pl('F').n")==NAVN and J("taelStemmer().ukendt")==31
    J("s.partier[0].farve='#123456';pl('H1').p='std-uden-for-partierne'"); g.click('#forsgem'); g.click('#spja'); g.wait_for_timeout(250)
    g.set_input_files('#file',O+'gammel.json'); g.wait_for_timeout(200); assert J("tegnAlt().t")==foer; g.reload(); assert J("tegnAlt().t")==foer
    # kommune og logo
    open(O+'logo.svg','w').write(SVGLOGO); open(O+'logo.png','wb').write(png(900,300)); open(O+'skidt.png','w').write('nej')
    g.select_option('#kommune','Næstved'); assert 'Næstved Kommune' in g.inner_text('#paper') and '<image' not in J("tegnAlt().t") and 'ingen logofil' in g.inner_text('#lognote')
    g.set_input_files('#logfil',O+'skidt.png'); g.wait_for_timeout(200); assert 'kan ikke bruges' in g.inner_text('#msg')
    g.set_input_files('#logfil',O+'logo.svg'); g.wait_for_timeout(300); assert '<image' in J("tegnAlt().t")
    g.uncheck('[data-s=vislogo]'); assert '<image' not in J("tegnAlt().t+skærm()+interaktiv()") and 'Næstved Kommune' in J("tegnAlt().t"); g.check('[data-s=vislogo]'); g.uncheck('[data-s=visnavn]'); assert 'Næstved Kommune</text>' not in J("tegnAlt().t") and '<image' in J("tegnAlt().t"); g.check('[data-s=visnavn]')
    g.select_option('#kommune','Faxe'); assert '<image' not in J("tegnAlt().t"); g.set_input_files('#logfil',O+'logo.png'); g.wait_for_timeout(300); d=J("[s.logo.w/s.logo.h,s.logo.data.length]"); assert d[0]==3 and d[1]<160000
    g.select_option('#kommune','Næstved'); assert J("s.logo.w/s.logo.h")==80/96
    # logoets plads
    def logo(v='afstemning',fo='bred'): return J("([v,fo])=>{let gl=s.visning;s.visning=v;let g=tegnAlt(fo),m=g.t.match(/<image x=\"([-\\d.]+)\" y=\"([-\\d.]+)\" width=\"([\\d.]+)\" height=\"([\\d.]+)\"/);s.visning=gl;return m.slice(1).map(Number)}",[v,fo])
    x=logo(); assert abs(x[0]+x[2]/2-380)<1 and x[1]>250 and abs(x[2]/x[3]-80/96)<.01; g.locator('#paper').screenshot(path=O+'logo-midt.png')
    g.select_option('[data-s=logoplads]','hjoerne'); x=logo(); assert x[0]>600 and x[1]<60; g.select_option('[data-s=logoplads]','midt')
    assert J("tjek({...s,logoplads:undefined}).logoplads+tjek({...s,logoplads:'hjoerne'}).logoplads")=='midthjoerne'
    # logoet rammer aldrig en cirkel eller teksten i midten, uanset antal, form, visning og logoets facon
    B=J("""()=>{let bad=[],hj=0,n=0,S=structuredClone(s),d=document.createElement('div');document.body.append(d);for(let W of[[80,96],[900,200],[60,200]])for(let fo of['smal','bred'])for(let form of Object.keys(KURVE))for(let a=3;a<60;a+=4)for(let v of Object.keys(VISNINGER)){Object.assign(s,{antal:a,form,visning:v,kommune:'Vordingborg',resultat:'auto'});s.logo={...S.logo,w:W[0],h:W[1]};s.pladser=Object.fromEntries(pladsliste().map((i,j)=>[i,{p:s.partier[j%12].id,s:j%2?'for':'imod'}]));
    d.style.width=FORM[fo].w+'px';d.innerHTML=tegnAlt(fo).t;n++;let b=d.querySelector('image').getBBox();if(Math.abs(b.x+b.width/2-FORM[fo].w/2)>2){hj++;continue}
    for(let e of d.querySelectorAll('[data-id]')){let c=e.querySelector('circle').getBBox(),r=c.width/2,x=c.x+r,y=c.y+r;if(Math.hypot(Math.max(b.x-x,0,x-b.x-b.width),Math.max(b.y-y,0,y-b.y-b.height))<r+3)bad.push([W,fo,form,a,v])}
    for(let e of d.querySelectorAll('svg>text')){let q=e.getBBox();if(q.y+q.height*.2<b.y+b.height&&q.y+q.height*.8>b.y&&q.x<b.x+b.width&&q.x+q.width>b.x)bad.push([W,fo,form,a,v,e.textContent])}}Object.assign(s,S);d.remove();return[bad.slice(0,8),hj,n]}"""); print('logo: i hjørnet',B[1],'af',B[2]); assert B[0]==[],B[0]
    # navne kun med når de er valgt
    alt="[tegnAlt().t,tegnAlt('smal').t,skærm(),interaktiv()].join('')"; assert NAVN not in J(alt)
    for e in ['svg','html','pdf']: assert NAVN.encode() not in gem(e,'uden.'+e)
    J("s.visnavne=true"); assert J(alt).count(NAVN)>=4; J("s.visnavne=false;s.laeser=Object.keys(VISNINGER);sync();commit()")
    assert not re.search(r'(<title>|data-l=")[^<"]*[Pp]lads',J(alt+"+(s.visnavne=true,"+alt+")")); J('s.visnavne=false')
    # teksten ved musen er en sætning uden komma
    assert J("()=>{let S=structuredClone(s),ud=[];s.visning='afstemning';s.visnavne=true;for(let k of Object.keys(STEMMER)){s.pladser.H1={p:s.partier[0].id,n:'Test Person',s:k==='ukendt'?'':k};ud.push(beskriv('H1',2))}s.visnavne=false;ud.push(beskriv('H1',2));s.pladser.H1.s='for';ud.push(beskriv('H1',2),beskriv('H1',2,true));Object.assign(s,S);return ud}")==['Test Person (S) stemte for','Test Person (S) stemte imod','Test Person (S) undlod at stemme','Test Person (S) var fraværende','Test Person (S) var inhabil','Test Person (S) deltog ikke i afstemningen','Test Person (S), stemme ikke registreret','Socialdemokratiet (S), stemme ikke registreret','Socialdemokratiet (S) stemte for','Plads 2, Test Person (S) stemte for']
    # eksport
    for v in ['afstemning','begge']:
        g.click(f'button[data-v={v}]')
        for e in ['svg','png','pdf','html','json']: gem(e,v+'.'+e)
    assert open(O+'begge.pdf','rb').read().count(b'/Subtype/Image')==2 and g.is_hidden('#msg')
    # de fire embed-koder
    g.click('#export'); assert g.input_value('#format')=='2' and g.input_value('#code').startswith('<div style="position:relative') and '<style' not in g.input_value('#code').split('srcdoc')[0] and 'sandbox=""' in g.input_value('#code'); K=[]
    for i in (0,1,2,4,3): g.select_option('#format',str(i)); K.append(g.input_value('#code'))
    print('kB',[len(k.encode())//1024 for k in K]); g.screenshot(path=O+'modal.png'); g.click('#close')
    assert all('script' not in k for k in K[:4]); h=c.new_page(); lyt(h)
    for w in (320,375,760):
        h.set_viewport_size({'width':w,'height':1100})
        for i,k in enumerate(K):
            open(O+f'embed{i}.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+k); h.goto(pathlib.Path(O).resolve().as_uri()+f'/embed{i}.html'); h.wait_for_timeout(150); assert h.evaluate('document.documentElement.scrollWidth')<=w; h.screenshot(path=O+f'embed{i}-{w}.png')
        h.goto(pathlib.Path(O).resolve().as_uri()+'/embed2.html'); h.wait_for_timeout(150); f2=h.frames[1]; m=f2.evaluate("()=>{let v=[...document.querySelectorAll('svg')].filter(e=>e.getBoundingClientRect().height);return[v.length,v[0].getAttribute('class'),v[0].getBoundingClientRect().height,innerHeight,document.documentElement.scrollHeight,document.documentElement.scrollWidth,innerWidth]}"); assert m[0]==1 and m[1]==('pa-smal' if w<600 else 'pa-bred') and abs(m[2]-m[3])<2 and m[4]<=m[3]+1 and m[5]<=m[6],(w,m)
        h.goto(pathlib.Path(O).resolve().as_uri()+'/embed4.html'); h.wait_for_timeout(150)
        fr=h.frames[1]; assert fr.evaluate("[document.documentElement.scrollWidth<=innerWidth,document.documentElement.scrollHeight<=innerHeight+1]")==[True,True],(w,fr.evaluate("[document.documentElement.scrollHeight,innerHeight]"))
        kl='.v:not([hidden]) .pa-'+('smal' if w<600 else 'bred')
        fr.click(kl+' [data-id=H4]'); assert fr.inner_text('#b').split('\n')==['Socialdemokratiet (S)','Stemte for']; h.screenshot(path=O+f'laeser-{w}.png')
        fr.click(kl+' [data-f=imod]'); assert fr.evaluate("k=>[...document.querySelectorAll(k+' [data-id]')].filter(e=>e.style.opacity==='1').length",kl)==12
        fr.click('nav button:has-text("Pladser")'); assert fr.locator(kl+' [data-id]').count()==31 and fr.locator('.v:not([hidden])').count()==1
        fr.focus(kl+' [data-id=F]'); assert fr.is_visible('#b')
    # standardkoden i smal spalte på bred side, og lige omkring grænsen, i alle former
    h.set_viewport_size({'width':1200,'height':1500})
    for form in ('cirkel','oval','halvcirkel','hestesko'):
        k=J("f=>{let gl=s.form;s.form=f;let k=fleksIframe('x');s.form=gl;return k}",form)
        for bred in (300,400,598,602,900):
            open(O+'spalte.html','w').write(f'<!doctype html><meta charset="utf-8"><div id="a" style="width:{bred}px">{k}</div><p id="p">Brødtekst</p>'); h.goto(pathlib.Path(O).resolve().as_uri()+'/spalte.html'); h.wait_for_timeout(80)
            v=h.frames[1].evaluate("()=>{let v=[...document.querySelectorAll('svg')].filter(e=>e.getBoundingClientRect().height)[0];return[v.getAttribute('class'),v.getBoundingClientRect().height-innerHeight]}"); assert v[0]==('pa-smal' if bred<600 else 'pa-bred') and abs(v[1])<2,(form,bred,v)
    # faner: uden faner er alt som før
    g.evaluate("()=>{document.querySelectorAll('dialog[open]').forEach(d=>d.close())}"); g.click('#eks'); g.select_option('#kommune','Næstved')
    assert J("s.faner.length")==0 and 'class="pa-faner' not in J("skærm()+interaktiv()") and g.locator('.fane').count()==0 and g.is_hidden('#proev'); uden=J("tegnAlt().t")
    def menu(knap,valg): g.click(knap); g.click(f'#menu button:has-text("{valg}")')
    menu('#nyfane','Ny sag'); g.keyboard.type('Skolelukning'); g.keyboard.press('Enter')
    assert J("s.faner.map(f=>f.navn).join()")=='Sag 1,Skolelukning' and J("s.ftitel")=='Sådan stemte byrådet' and J("[taelStemmer().ukendt,taelPartier().length]")==[31,11]
    fyld('1-10 = Imod\n11-31 = For'); g.fill('[data-s=title]','Lukning af en opdigtet skole'); g.fill('[data-s=kilde]','Kilde: Opdigtet referat'); g.wait_for_timeout(500)
    g.click('.fane >> text=Sag 1'); assert J("[taelStemmer().for,taelStemmer().imod,s.title,s.kilde]")==[17,12,'','Kilde: Opdigtede tal']; g.click('.fane >> text=Skolelukning'); assert J("[taelStemmer().for,taelStemmer().imod,s.title]")==[21,10,'Lukning af en opdigtet skole']
    n=J("hist.length"); g.click('.fane >> text=Sag 1'); assert J("hist.length")==n
    # navn og parti er fælles, stemmer er ikke
    J("()=>{commit();pl('H1').n='Fælles Navn';sync();commit()}"); g.click('.fane >> text=Skolelukning'); assert J("pl('H1').n")=='Fælles Navn'
    # tom fane kommer ikke med, og kun én klar fane giver ingen fanelinje
    menu('#nyfane','Ny sag'); g.keyboard.press('Escape'); assert J("udgiv().length")==2; g.click('#export'); assert 'Uden stemmer og derfor ikke med: Sag 2' in g.inner_text('#info') and '2 faner' in g.inner_text('#info') and 'Med faner' in g.locator('#format option').first.inner_text(); g.click('#close')
    fyld('S, V, K = For\nSF, LA, DF, DD, RV, EL, M = Imod'); J("omdøb(s.fane)"); g.keyboard.type('Budget 2027'); g.keyboard.press('Enter'); assert J("s.faner.map(f=>f.navn).join()")=='Sag 1,Skolelukning,Budget 2027'; g.screenshot(path=O+'faner.png')
    # genindlæsning og projektfil
    for k in ('g.reload()',"(gem('json','faner.json'),J('()=>{s=init();sync();commit()}'),g.set_input_files('#file',O+'faner.json'),g.wait_for_timeout(200))"):
        foer=J("[skærm(),JSON.stringify(s)]"); eval(k); assert J("[skærm(),JSON.stringify(s)]")==foer
    # mindre sal: stemmerne flytter med i alle faner
    A="()=>s.faner.map(f=>medFane(f,()=>Object.values(taelStemmer()).reduce((a,b)=>a+b,0)+':'+taelStemmer().ukendt)).join()"
    g.click('#minus'); g.click('#spja'); g.wait_for_timeout(100); assert J("s.antal")==29 and J(A)=='29:0,29:0,29:1',J(A); g.click('#undo'); assert J(A)=='31:0,31:0,31:1'
    # navne holdes ude af alle faner
    assert 'Fælles Navn' not in J("skærm()+interaktiv()+fleksIframe('x')"); g.set_input_files('#logfil',O+'logo.png'); g.wait_for_timeout(300)
    # embed-koder med faner
    assert J("(skærm().match(/data:image/g)||[]).length")==1 and J("(interaktiv().match(/data:image/g)||[]).length")==2
    g.click('#export'); F2=[]
    for i in (2,0,3,1,4): g.select_option('#format',str(i)); F2.append(g.input_value('#code'))
    g.click('#close'); print('kB med tre faner',[len(k.encode())//1024 for k in F2]); assert all('script' not in k for k in F2[:2]+F2[3:]); assert 'Budget' not in F2[3] or 'pa-faner' not in F2[3]
    lange=['Lukning af skoler','Budget 2027-2030','Ny lokalplan for havnen']
    for navne in (None,lange):
        if navne: J("n=>{s.faner.forEach((f,i)=>f.navn=n[i]);sync();commit()}",navne)
        kode=J("[fleksIframe('x'),skærm(),(prepare(),$('format').value='3',prepare(),$('code').value)]")
        for w in (320,375,598,602,760,1000):
            h.set_viewport_size({'width':w,'height':1500})
            for i,k in enumerate(kode):
                open(O+f'fane{i}.html','w').write('<!doctype html><meta charset="utf-8"><body style="margin:0">'+k+'<p>Brødtekst</p>'); h.goto(pathlib.Path(O).resolve().as_uri()+f'/fane{i}.html'); h.wait_for_timeout(120); q=h if i==1 else h.frames[1]
                kn='.pa-faner button' if i==2 else '.pa-faner label'; assert q.locator(kn).count()==3
                for nr in (1,2,0):
                    q.locator(kn).nth(nr).click(); syn=q.evaluate("()=>{let v=[...document.querySelectorAll('svg')].filter(e=>e.getBoundingClientRect().height>200);return[v.length,v[0].outerHTML.includes('Lukning af en opdigtet')]}"); assert syn==[1,nr==1],(w,i,nr,syn)
                    m=q.evaluate("[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight]"); assert m[0]<=m[1] and (i==1 or m[2]<=m[3]+1),(navne,w,i,nr,m)
                    if i==0:
                        luft=q.evaluate("()=>innerHeight-Math.max(...[...document.querySelectorAll('section svg')].map(e=>e.getBoundingClientRect().bottom))"); lufter=[luft] if nr==1 else lufter+[luft]; assert nr or min(lufter)<8,(w,lufter)  # højden passer til den højeste fane
                    if w in(375,760) and nr==1: h.screenshot(path=O+f'fane{i}-{w}.png')
                if i==2: q.click('.vi button:has-text("Partier")'); q.locator(kn).nth(1).click(); assert q.get_attribute('.vi button:has-text("Partier")','aria-pressed')=='true' and q.locator('.v:not([hidden])').count()==1; 
    # tastatur i standardkoden
    h.goto(pathlib.Path(O).resolve().as_uri()+'/fane0.html'); q=h.frames[1]; q.focus('input:checked'); h.keyboard.press('ArrowRight'); assert q.evaluate("[...document.querySelectorAll('input')].findIndex(e=>e.checked)")==1
    g.click('#proev'); g.click('#mobilramme label >> nth=1'); g.screenshot(path=O+'proev.png'); g.click('#mobilluk'); g.click('#mobilvis'); g.screenshot(path=O+'proev-mobil.png'); g.click('#mobilluk')
    # flyt, kopi og slet. Til sidst er det én grafik igen
    g.click('.fane >> nth=0'); g.wait_for_timeout(500); menu('.mere3','Flyt til højre'); assert J("s.faner.findIndex(f=>f.id===s.fane)")==1; menu('.mere3','Flyt til venstre'); menu('#nyfane','Kopi'); g.keyboard.press('Escape'); assert J("[s.faner.length,taelStemmer().for]")==[4,17]
    for i in range(3): g.click('.fane >> nth=1'); g.wait_for_timeout(500); menu('.mere3','Slet fanen')
    assert J("[s.faner.length,s.title,s.ftitel,taelStemmer().for]")==[0,'Sådan stemte byrådet','',17] and g.is_hidden('#fftitel'); g.click('#undo'); assert J("s.faner.length")==2
    while J("s.faner.length")<8: J("nyFane(true)"); g.keyboard.press('Escape')
    assert g.locator('#nyfane').count()==0; g.click('#reset'); assert J("s.faner.length")==0
    assert J("tjek({...init(),title:'',ftitel:'A',faner:[{id:'x',navn:'b',d:{}}]}).title")=='A' and J("tjek({...init(),faner:[{navn:'<b>',d:null},{navn:'c',d:{title:4,st:{H1:'for',Z9:'for',H2:'hop'},tal:{for:-4},visning:'x'}}]}).faner[1].d.st")=={'H1':'for'}
    # ingen beskåret eller overlappende tekst i cirklerne og midten
    assert J("""()=>{let bad=[],d=document.createElement('div');document.body.append(d);for(let fo of['smal','bred'])for(let form of Object.keys(KURVE))for(let a of[3,5,7,8,15,21,30,31,41,55,60])for(let v of Object.keys(VISNINGER)){let S=structuredClone(s);s.antal=a;s.form=form;s.visning=v;s.pladser=Object.fromEntries(pladsliste().map((i,j)=>[i,{p:s.partier[j%s.partier.length].id,s:j%2?'for':'imod'}]));s.title='Speciallægepraksisplanlægningsstabiliseringsperiode i byrådet igen';d.style.width=FORM[fo].w+'px';d.innerHTML=tegnAlt(fo).t;let w=FORM[fo].w,H=+d.firstChild.getAttribute('viewBox').split(' ')[3];
    for(let e of d.querySelectorAll('text')){let b=e.getBBox();if(b.x<8||b.x+b.width>w-8||b.y+b.height>H)bad.push([fo,form,a,v,e.textContent])}
    for(let e of d.querySelectorAll('[data-id]')){let t=e.querySelector('text');if(!t)continue;let r=+[...e.querySelectorAll('circle')].at(-1).getAttribute('r');if(Math.hypot(t.getBBox().width/2,+t.getAttribute('font-size')*.36)>r+.6)bad.push([fo,form,a,v,'cirkel',t.textContent])}
    let m=[...d.querySelectorAll('svg>text')].filter(e=>/medlemmer|-|Kommune$/.test(e.textContent)&&!/Kilde|Grafik/.test(e.textContent)).map(e=>e.getBBox());for(let e of d.querySelectorAll('[data-id]'))for(let q of m){let c=e.querySelector('circle').getBBox(),dx=Math.max(q.x-(c.x+c.width/2),0,c.x+c.width/2-q.x-q.width),dy=Math.max(q.y-(c.y+c.height/2),0,c.y+c.height/2-q.y-q.height);if(q.y>c.y-400&&Math.hypot(dx,dy)<c.width/2&&q.width<330)bad.push([fo,form,a,v,'midt'])}s=S}d.remove();return[...new Set(bad.map(String))].slice(0,12)}""")==[], 'tekst'
    # opdigtet eller ødelagt projektfil afvises
    open(O+'skidt.json','w').write('{"format":"politisk-afstemning-projekt","data":{"v":1}}'); g.set_input_files('#file',O+'skidt.json'); g.wait_for_timeout(100); assert 'kan ikke læses' in g.inner_text('#msg')
    assert J("tjek({...s,logo:{w:1,h:1,data:'data:image/svg+xml;base64,AA\"onload=x'}}).logo")is None
    m=c.new_page(); lyt(m); m.set_viewport_size({'width':375,'height':800}); m.goto(APP); m.click('#eks'); assert m.evaluate('document.documentElement.scrollWidth')<=375; m.locator('[data-id=H4]').click(); m.screenshot(path=O+'mobilapp.png'); m.click('#boks [data-luk]'); m.screenshot(path=O+'mobilapp-hel.png',full_page=True)
    # en gammel fane i browseren må ikke skrive oven i en nyere
    q=b.new_context(); a1=q.new_page(); a1.goto(APP); a1.fill('[data-s=title]','Gammel'); a1.wait_for_timeout(700); a2=q.new_page(); a2.goto(APP); a1.fill('[data-s=title]','Nyeste'); a1.wait_for_timeout(700); a2.close(run_before_unload=True); a1.wait_for_timeout(300); assert a1.evaluate("Object.values(localStorage).some(v=>v.includes('Nyeste'))"); q.close()
    # intet bliver skåret af lige omkring skiftet til den smalle udgave
    q=b.new_page(); q.goto(APP); q.click('#eks'); K=q.evaluate("(()=>{$('format').value='2';prepare();return $('code').value})()"); q.set_content('<body style="margin:0">'+K)
    for w in (598,599,600): q.set_viewport_size({'width':w,'height':900}); q.wait_for_timeout(200); d=q.frames[1].evaluate('[document.documentElement.scrollHeight,innerHeight]'); assert d[0]-d[1]<=2,(w,d)
    q.close()
    assert not err,err; assert not net,net; b.close(); print('Alle test bestået. Filer:',O)
