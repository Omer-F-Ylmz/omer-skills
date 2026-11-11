import csv,re,sys
T=("DOGRULANDI","BILESEN","ADAY","UYGULAMA","HESAP","API-MODEL","KAPANDI","ZATEN","YOK")
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8',newline=''),delimiter='\t'))
d={x['kalem']:x for x in rd('rapor/denetim-coz7.tsv')}
u=0;n=0
for x in rd('rapor/coz8-kalib.tsv'):
    dg=d[x['kalem']]['dogrusu'].upper().replace('Ç','C').replace('İ','I').replace('Ğ','G').replace('Ü','U').replace('Ş','S').replace('Ö','O')
    m=re.search(r'(DOGRULANDI|BILESEN|API-MODEL|UYGULAMA|HESAP|KAPANDI|ZATEN|ADAY|YOK)',dg)
    t=m.group(1) if m else '?'
    ok=t==x['sonuc']; u+=ok; n+=1
    print(('OK ' if ok else 'XX '),x['kalem'][:35],'| coz8',x['sonuc'],'| denetci',t)
print(f'uyum {u}/{n} = %{100*u/n:.0f}')
