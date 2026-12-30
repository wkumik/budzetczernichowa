"""Buduje public/index.html i public/budzet-2027.csv. Przerywa, jeśli sumy nie zgadzają się z uchwałą."""
import csv, html, sys
from dane import *
from sprawdz import sprawdz
if (z:=sprawdz()): sys.exit('\n'.join(z))
N='\u00a0'; e=html.escape
def lk(x,m=0):
    s=f'{x:,.{m}f}'.replace(',',N).replace('.',','); return s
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

# --- dług
d={2026:D(DLUG[2026]),2027:D(DLUG[2027])}
for y,s in SPLATY.items(): d[y]=d[y-1]-D(s)
dm=max(d.values())
dlug=''.join(f'<li tabindex="0" class="{"on" if y==2027 else ""}" aria-label="Koniec {y}: {mln(v)}"><span class="tip"><b>{mln(v)}</b><br>na koniec {y}</span><i style="height:{v/dm*100:.1f}%"></i>'+(f'<em>{y}</em>' if y in(2027,2031,2036,2041,2045) else '')+'</li>' for y,v in d.items())
dtab=''.join(f'<tr><td>{y}<td>{mln(v)}<td>{os(v)}' for y,v in d.items())

# --- inwestycje
inw=[(D(k),t,mj,te,f) for r,(s,te,l) in INW.items() for t,mj,k,f in l]
inw.sort(key=lambda r:-r[0])
il=''.join(f'<li data-m="{e("|".join(mj))}" data-k="{k}"><div class="n">{e(t)}<small>{e(", ".join(mj) or "cała gmina")}'+(' <mark>pieniądze sołectwa</mark>' if f else '')+f'</small></div><span class="kw2">{mln(k)}</span></li>' for k,t,mj,te,f in inw)
opt=''.join(f'<option>{e(m)}</option>' for m in SOL)

with open('public/budzet-2027.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f,delimiter=';'); w.writerow(['rodzaj','grupa','kod rozdziału','nazwa','miejscowość','kwota zł','na mieszkańca zł'])
    p=lambda x:str(D(x).quantize(D('0.01'))).replace('.',',')
    for g in WYD:
        for r in g[5]: w.writerow(['wydatek',g[1],r[0],r[1],'',p(r[3]),p(D(r[3])/MIESZKANCY)])
    for t,o,s in DS: w.writerow(['dochód',t,'',t,'',p(s),p(s/MIESZKANCY)])
    for r,(s,te,l) in INW.items():
        for t,mj,k,fl in l: w.writerow(['inwestycja (zawarta w wydatkach)',te,r,t,', '.join(mj),p(k),p(D(k)/MIESZKANCY)])

pc=lambda x:f'{D(x)/WYDATKI*100:.3f}%'
T=open('szablon.html',encoding='utf-8').read()
R=dict(MONETY=monety,LEGENDA=legenda,WYD=wyd,DOCH=doch,DLUG=dlug,DTAB=dtab,INW=il,OPT=opt,NINW=str(len(inw)),
 W_MLN=mln(WYDATKI),W_OS=os(WYDATKI),D_MLN=mln(DOCHODY),D_OS=os(DOCHODY),DEF_MLN=mln(DEFICYT),DEF_OS=os(DEFICYT),
 P_D=pc(DOCHODY),P_K=pc(KREDYT),P_O=pc(DEFICYT-KREDYT),KR_MLN=mln(KREDYT),OSZ_MLN=mln(DEFICYT-KREDYT),
 BRAK_B=mln(BIEZACE-DOCH_BIEZACE),MAJ=mln(MAJATKOWE),LUDZIE=lk(MIESZKANCY),
 DL27=mln(d[2027]),DL27OS=os(d[2027]),DL26=mln(d[2026]),V_W=str(WYDATKI),V_D=str(DOCHODY),NL=str(MIESZKANCY))
for k,v in R.items(): T=T.replace('{{'+k+'}}',v)
assert '{{' not in T, T[T.find('{{'):][:40]
open('public/index.html','w',encoding='utf-8',newline='\n').write(T)
print('OK',len(T)//1024,'KB, monety',n,'inwestycji',len(inw))
