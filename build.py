"""Buduje public/index.html i public/budzet-2027.csv. Przerywa, jeśli sumy nie zgadzają się z uchwałą."""
import csv, html, sys
from decimal import ROUND_HALF_UP
from dane import *
from dane2026 import *
from historia import *
from sprawdz import sprawdz
if (z:=sprawdz()+sprawdz_historie()): sys.exit('\n'.join(z))
N='\u00a0'; e=html.escape
def lk(x,m=0):
    s=f'{D(x).quantize(D(1).scaleb(-m),ROUND_HALF_UP):,.{m}f}'.replace(',',N).replace('.',','); return s
def os(x):                       # na mieszkańca rocznie
    v=D(x)/MIESZKANCY; return lk(v,0 if v>=10 else 2)+N+'zł'
def mln(x):
    x=D(x); z=lambda v,m: lk(v,m).removesuffix(',0')
    if x>=1000000: return z(x/1000000,1)+N+'mln'+N+'zł'
    if x>=1000: return z(x/1000,0 if x>=10000 else 1)+N+'tys.'+N+'zł'
    return lk(x)+N+'zł'
def kw(x,tag='span',c='kw'): return f'<{tag} class="{c}" data-v="{x}">{os(x)}</{tag}>'

for g in WYD: g[5].sort(key=lambda r:-D(r[3]))
G=sorted(((g,sum(D(r[3]) for r in g[5])) for g in WYD),key=lambda x:-x[1])
# --- 100 monet: metoda największych reszt, piąta grupa i dalsze razem jako "pozostałe"
# kolejność z WYD, bo sąsiednie kolory są dobrane tak, żeby rozróżniał je daltonista
gl=[(g[1],s,g[3]) for g,s in sorted(G,key=lambda x:x[0][3]) if g[3]!='c0']
gl.append(('Pozostałe: kultura, grunty, straż, odsetki, rezerwy',sum(s for g,s in G if g[3]=='c0'),'c0'))
q=[s*100/WYDATKI for _,s,_ in gl]; n=[int(x) for x in q]
for i in sorted(range(len(q)),key=lambda i:q[i]-n[i],reverse=True)[:100-sum(n)]: n[i]+=1
assert sum(n)==100
monety=''.join(f'<i class="{c}" data-g="{c}"></i>'*k for (_,_,c),k in zip(gl,n))
legenda=''.join(f'<li data-g="{c}"><b>{k}{N}zł</b><i class="{c}"></i><span>{e(t)}</span></li>' for (t,_,c),k in zip(gl,n))

mx=max(s for _,s in G)
wyd=''
for g,s in G:
    m=max(D(r[3]) for r in g[5])
    li=''.join(f'<li><div class="n">{e(r[1])}'+(f'<small>{e(r[2])}</small>' if r[2] else '')+f'</div>{kw(r[3])}<div class="b"><i class="{g[3]}" style="width:{max(D(r[3])/m*100,D("0.4")):.2f}%"></i></div></li>' for r in g[5])
    wyd+=f'''<details class="w"><summary><div class="n"><h3>{e(g[1])}</h3><small>{e(g[2])}</small></div>{kw(s)}<div class="b"><i class="{g[3]}" style="width:{s/mx*100:.2f}%"></i></div></summary><ul>{li}</ul></details>'''

DS=sorted(((t,o,sum(D(x) for x in l)) for t,o,l in DOCH),key=lambda r:(r[0]=='Pozostałe wpływy',-r[2]))
md=DS[0][2]
doch=''.join(f'<li><div class="n"><h3>{e(t)}</h3>'+(f'<small>{e(o)}</small>' if o else '')+f'</div>{kw(s)}<div class="b"><i class="in" style="width:{s/md*100:.2f}%"></i></div></li>' for t,o,s in DS)

# --- dług: do 2025 stan faktyczny, od 2026 prognoza
d={y:D(v) for y,v in DLUG_HIST.items()}
d|={2026:D(DLUG[2026]),2027:D(DLUG[2027])}
for y,s in SPLATY.items(): d[y]=d[y-1]-D(s)
dm=max(d.values())
dlug=''.join(f'<li tabindex="0" class="{"by" if y<2026 else ""}" aria-label="Koniec {y}: {mln(v)}"><span class="tip"><b>{mln(v)}</b><br>{"na koniec" if y<2026 else "prognoza na koniec"} {y}</span><i style="height:{v/dm*100:.1f}%"></i>'+(f'<em>{y}</em>' if y in(2020,2027,2033,2039,2045) else '')+'</li>' for y,v in d.items())
dtab=''.join(f'<tr><td>{y}{"" if y<2026 else " (prognoza)"}<td>{mln(v)}' for y,v in d.items())

# --- codzienne dochody minus codzienne wydatki
sal=[(y,D(x[0])-D(x[1]),'') for y,x in CODZIENNE.items()]
nad=[v for _,v,_ in sal]; assert min(nad)>0
sal+=[(2026,DOCH_BIEZACE26_PW-BIEZACE26_PW,'prognoza'),(2027,DOCH_BIEZACE-BIEZACE,'plan')]
sm=max(abs(v) for _,v,_ in sal)
saldo=''.join(f'<li><span>{y}{f" <small>{o}</small>" if o else ""}</span><div class="os0" aria-hidden="true"><i class="{"pl" if v>0 else "mi"}" style="width:{abs(v)/sm*75:.2f}%"></i></div><b>{"zostało" if v>0 else "brakuje"} {mln(abs(v))}</b></li>' for y,v,o in sal)

# --- plan a wykonanie
def wyn(plan,wyk):
    a=f'Dochody były o <b>{mln(abs(wyk))} {"wyższe" if wyk>0 else "niższe"}</b> od wydatków'
    return a+f' (w planie {"wyższe" if plan>0 else "niższe"} o {mln(abs(plan))})'
def poz(y):
    p,s=map(D,FINANSOWANIE[y]); z=p-s
    return (f'Gmina pożyczyła {mln(p)} i spłaciła {mln(s)} długu' if p else f'Gmina nic nie pożyczyła i spłaciła {mln(s)} długu')+f', więc dług {"wzrósł" if z>0 else "spadł"} o {mln(abs(z))}.'
pmx=max(D(w) for t in PLANY.values() for _,w in t)
plany=''
for y,t in sorted(PLANY.items(),reverse=True):
    r=[D(a)-D(w) for a,w in t]
    assert r[2]>r[0] and D(t[2][1])<min(D(t[0][1]),D(t[1][1])),y
    pa=''.join(f'<span>{n}</span><div class="pas2" aria-hidden="true"><i class="{c}" style="width:{D(w)/pmx*100:.2f}%"></i></div><b>{mln(w)}</b>' for n,c,(_,w) in zip(('plan','po zmianach','wydane'),('p1','p2','wy'),t))
    plany+=f'<li><h3>{y}</h3><p class="wynik">{wyn(r[0],r[2])}</p><div class="lata">{pa}</div><small>{poz(y)}</small></li>'
plany_t=''.join(f'<tr><td>{y}'+''.join(f'<td>{mln(t[k][j])}' for j in(0,1) for k in range(3)) for y,t in PLANY.items())

# --- oświata (dział 801)
o801=[(y,D(a),D(m),'') for y,(a,m,_) in OSWIATA.items()]
a26=sum(D(x) for r,(_,x) in ROZ26.items() if r[:3]=='801'); m26=D(DZIALY26['801'])-a26
m27=sum(D(v[0]) for r,v in INW.items() if r[:3]=='801'); w27=next(D(g[4]['801']) for g in WYD if '801' in g[4])
o801+=[(2026,a26,m26,'plan'),(2027,w27-m27,m27,'plan')]
omx=max(a+m for _,a,m,_ in o801)
osw=''.join(f'<div class="ow"><span>{y}{f" <small>{p}</small>" if p else ""}</span><div class="pas2" aria-hidden="true"><i class="co" style="width:{a/omx*100:.2f}%"></i><i class="iw" style="width:{m/omx*100:.2f}%"></i></div><b>{mln(a+m)}</b><span>{lk(UCZNIOWIE[y]) if y in UCZNIOWIE else "–"}</span></div>' for y,a,m,p in o801)
grw=lambda *g:[sum(x) for x in zip(*(WIEK[k] for k in g))]
L04,L514,L65=grw('0-4'),grw('5-9','10-14'),grw('65-69','70+'); i21=list(LATA_L).index(2021)
assert LUDNOSC[-1]==MIESZKANCY and L04[-1]<L04[i21]
ludn=''.join(f'<tr><td>{y}'+''.join(f'<td>{lk(x[i])}' for x in (LUDNOSC,L04,L514,L65)) for i,y in enumerate(LATA_L))
pr=lambda a,b:lk((D(b)/D(a)-1)*100)+'%'

# --- inwestycje
inw=[(D(k),t,mj,te,f) for r,(s,te,l) in INW.items() for t,mj,k,f in l]
inw.sort(key=lambda r:-r[0])
il=''.join(f'<li data-m="{e("|".join(mj))}" data-k="{k}"><div class="n">{e(t)}<small>{e(", ".join(mj) or "cała gmina")}'+(' <mark>pieniądze sołectwa</mark>' if f else '')+f'</small></div><span class="kw2">{mln(k)}</span></li>' for k,t,mj,te,f in inw)
opt=''.join(f'<label><input type="radio" name="m" value="{e(v)}"{" checked" if not v else ""}><span>{e(t)} <b>{k}</b></span></label>'
  for v,t,k in [('','Cała gmina',len(inw))]+[(m,m,sum(m in r[2] for r in inw)) for m in SOL])

# --- porównanie z 2026
def lata(a,b,m,s=None):          # dwa paski: 2026 i 2027; a, b = (codzienne, inwestycje) albo (całość,)
    r=''
    for y,v in ((2026,a),(2027,b)):
        kl=('co','iw') if len(v)==2 else ('in',)
        r+=f'<span>{y}</span><div class="pas2" aria-hidden="true">'+''.join(f'<i class="{c}" style="width:{x/m*100:.2f}%"></i>' for c,x in zip(kl,v) if x)+f'</div>{kw(sum(v))}'
    return f'<div class="lata">{r}</div>'
def zmiana(a,b): return f'<p class="zm">o {kw(abs(b-a))} {"więcej" if b>a else "mniej"}</p>'
def wiersz(t,u,a,b,m): return f'<li><h3>{e(t)}</h3>{zmiana(sum(a),sum(b))}{lata(a,b,m)}'+(f'<small>{e(u)}</small>' if u else '')+'</li>'
def grupa(r): return next((g[0] for g in WYD if r[:3] in g[4]),None) or GRUPA_DODATKOWA[r[:3]]
MAJ27={r:D(v[0]) for r,v in INW.items()}
por=[]
for g,s in G:
    r26=[(D(a),D(b)) for r,(a,b) in ROZ26.items() if grupa(r)==g[0]]
    b26=sum(b for _,b in r26); m26=sum(a for a,_ in r26)-b26; m27=sum(MAJ27.get(r[0],0) for r in g[5])
    por.append((g,(b26,m26),(s-m27,m27)))
assert sum(sum(a) for _,a,_ in por)==WYDATKI26 and sum(b[0] for *_,b in por)==BIEZACE
pm=max(max(sum(a),sum(b)) for _,a,b in por)
por_g=''.join(wiersz(g[1],UWAGI26.get(g[0]),a,b,pm) for g,a,b in por)
por_r=wiersz('Wszystkie wydatki','',(BIEZACE26,MAJATKOWE26),(BIEZACE,MAJATKOWE),WYDATKI26)
por_t=''.join(f'<tr><td>{e(g[1])}'+''.join(f'<td>{mln(x)}' for x in (a[0],b[0],a[1],b[1])) for g,a,b in por)
por_t+=''.join(['<tr><td>Razem']+[f'<td>{mln(x)}' for x in (BIEZACE26,BIEZACE,MAJATKOWE26,MAJATKOWE)])
d27={t:s for t,_,s in DS}
dr=[(t,u,sum(D(x) for x in l),d27[t]) for t,u,l in DOCH26]
dr.append(('Pozostałe wpływy','Inne podatki, opłaty rodziców, czynsze, podatek CIT i drobne wpływy.',DOCHODY26-sum(r[2] for r in dr),DOCHODY-sum(r[3] for r in dr)))
dm26=max(max(r[2:]) for r in dr)
por_d=''.join(wiersz(t,u,(a,),(b,),dm26) for t,u,a,b in dr)

with open('public/budzet-2027.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['rodzaj','grupa','kod rozdziału','nazwa','miejscowość','kwota zł','na mieszkańca zł','kwota 2026 zł'])
    p=lambda x:str(D(x).quantize(D('0.01'))).replace('.',',')
    for g in WYD:
        for r in g[5]: w.writerow(['wydatek',g[1],r[0],r[1],'',p(r[3]),p(D(r[3])/MIESZKANCY),p(ROZ26[r[0]][0]) if r[0] in ROZ26 else '0,00'])
    for t,o,s in DS: w.writerow(['dochód',t,'',t,'',p(s),p(s/MIESZKANCY)])
    for r,(s,te,l) in INW.items():
        for t,mj,k,fl in l: w.writerow(['inwestycja (zawarta w wydatkach)',te,r,t,', '.join(mj),p(k),p(D(k)/MIESZKANCY)])

pc=lambda x:f'{D(x)/WYDATKI*100:.3f}%'
T=open('szablon.html',encoding='utf-8').read()
R=dict(MONETY=monety,LEGENDA=legenda,WYD=wyd,DOCH=doch,DLUG=dlug,DTAB=dtab,INW=il,OPT=opt,NINW=str(len(inw)),
 W_MLN=mln(WYDATKI),W_OS=os(WYDATKI),D_MLN=mln(DOCHODY),D_OS=os(DOCHODY),DEF_MLN=mln(DEFICYT),DEF_OS=os(DEFICYT),
 P_D=pc(DOCHODY),P_K=pc(KREDYT),P_O=pc(DEFICYT-KREDYT),KR_MLN=mln(KREDYT),OSZ_MLN=mln(DEFICYT-KREDYT),
 BRAK_B=mln(BIEZACE-DOCH_BIEZACE),MAJ=mln(MAJATKOWE),LUDZIE=lk(MIESZKANCY),
 POR_R=por_r,POR_G=por_g,POR_T=por_t,POR_D=por_d,V_MNIEJ=str(WYDATKI26-WYDATKI),MNIEJ=os(WYDATKI26-WYDATKI),V_COD=str(BIEZACE-BIEZACE26),COD=os(BIEZACE-BIEZACE26),
 PW26=mln(BIEZACE26_PW),PLAN26=mln(BIEZACE26),WZR_PW=mln(BIEZACE-BIEZACE26_PW),
 SALDO=saldo,LUDN=ludn,L15=lk(LUDNOSC[0]),L_PR=pr(LUDNOSC[0],LUDNOSC[-1]),L65_PR=pr(L65[0],L65[-1]),M21=lk(L04[i21]),M25=lk(L04[-1]),NAD_MIN=mln(min(nad)),NAD_MAX=mln(max(nad)),PLANY=plany,PLANY_T=plany_t,OSW=osw,
 OSW_PR=pr(OSWIATA[2021][0],OSWIATA[2025][0]),OSW21=mln(OSWIATA[2021][0]),OSW25=mln(OSWIATA[2025][0]),UCZ_PR='tylko '+pr(UCZNIOWIE[2021],UCZNIOWIE[2025]),
 PL26=mln(WYDATKI26),PL26IX=mln(PLAN26_IX[1]),WY26IX=mln(WYK26_IX[1]),DL25=mln(d[2025]),DLIX=mln(DLUG_IX26),
 DL27=mln(d[2027]),DL27OS=os(d[2027]),DL26=mln(d[2026]),V_W=str(WYDATKI),V_D=str(DOCHODY),NL=str(MIESZKANCY))
for k,v in R.items(): T=T.replace('{{'+k+'}}',v)
assert '{{' not in T, T[T.find('{{'):][:40]
open('public/index.html','w',encoding='utf-8',newline='\n').write(T)
print('OK',len(T)//1024,'KB, monety',n,'inwestycji',len(inw))
