from dane import *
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
    return zle
if __name__=='__main__': print('\n'.join(sprawdz()) or 'Wszystkie sumy zgodne.')
