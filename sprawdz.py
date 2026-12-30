from dane import *
from dane2026 import *
def sprawdz():
    zle=[]
    def eq(n,a,b):
        if D(a)!=D(b): zle.append(f'{n}: policzone {a}, w dokumencie {b}, różnica {D(a)-D(b)}')
    for k,n,_,_,dz,roz in WYD:
        for d,s in dz.items(): eq(f'dział {d}',sum(D(r[3]) for r in roz if r[0][:3]==d),s)
        assert all(r[0][:3] in dz for r in roz),k
    eq('wydatki',sum(D(r[3]) for g in WYD for r in g[5]),WYDATKI)
    eq('dochody',sum(D(x) for g in DOCH for x in g[2]),DOCHODY)
    eq('bieżące+majątkowe',BIEZACE+MAJATKOWE,WYDATKI); eq('deficyt',WYDATKI-DOCHODY,DEFICYT)
    eq('dochody bieżące+majątkowe',DOCH_BIEZACE+DOCH_MAJATKOWE,DOCHODY)
    eq('pokrycie deficytu',KREDYT+UNIJNE+WOLNE+POZYCZKI,DEFICYT)
    for r,(s,_,l) in INW.items(): eq(f'inwestycje {r}',sum(D(x[2]) for x in l),s)
    eq('inwestycje razem',sum(D(v[0]) for v in INW.values()),MAJATKOWE)
    roz={r[0]:D(r[3]) for g in WYD for r in g[5]}
    for r,(s,_,_) in INW.items(): assert D(s)<=roz[r],r
    eq('dług: nowy kredyt',D(DLUG[2027])-D(DLUG[2026]),KREDYT)
    d=D(DLUG[2027])
    for y,s in SPLATY.items(): d-=D(s)
    eq('dług po 2045',d,0)
    # --- 2026
    eq('2026 wydatki',sum(D(a) for a,_ in ROZ26.values()),WYDATKI26); eq('2026 bieżące',sum(D(b) for _,b in ROZ26.values()),BIEZACE26)
    for d,s in DZIALY26.items(): eq(f'2026 dział {d}',sum(D(a) for r,(a,_) in ROZ26.items() if r[:3]==d),s)
    eq('2026 bieżące+majątkowe',BIEZACE26+MAJATKOWE26,WYDATKI26); eq('2026 deficyt',WYDATKI26-DOCHODY26,DEFICYT26)
    eq('2026 dotacje na inwestycje',sum(D(x) for x in DOCH26[1][2])+D(DOCH26[6][2][0]),'31277978.61')
    gr={d for g in WYD for d in g[4]}|set(GRUPA_DODATKOWA)
    assert set(DZIALY26)<=gr,set(DZIALY26)-gr
    assert {r[0] for r in DOCH26}<={r[0] for r in DOCH}
    return zle
if __name__=='__main__': print('\n'.join(sprawdz()) or 'Wszystkie sumy zgodne.')
