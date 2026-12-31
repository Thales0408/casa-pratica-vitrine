# Testa a trava EXIGE_V do sync (A28/CPL-A28): python3 scripts/test_sync.py -> 4/4
import json,subprocess,sys,copy
import os,tempfile; os.chdir(tempfile.mkdtemp()); S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'sync_from_library.py')
H=['id','status','link_afiliado']
base={'produtos':[{'id':'SHP-0001','link':'https://s.shopee.com.br/VIT1','ativo':True},{'id':'SHP-0003','link':'https://s.shopee.com.br/VIT3','ativo':True}]}
def run(rows):
    json.dump([H]+rows,open('r.json','w')); json.dump(copy.deepcopy(base),open('p.json','w'))
    subprocess.run([sys.executable,S,'r.json','p.json'],check=True,capture_output=True)
    return {p['id']:(p['link'],p['ativo']) for p in json.load(open('p.json'))['produtos']}
meta=['SHP-0001','ATIVO','https://s.shopee.com.br/META']; s3=['SHP-0003','ATIVO','https://s.shopee.com.br/VIT3']
c={
 'com V ativa':run([meta,['SHP-0001V','ATIVO','https://s.shopee.com.br/VIT1'],s3]),
 'sem V':run([meta,s3]),
 'V suspensa':run([meta,['SHP-0001V','SUSPENSO','https://s.shopee.com.br/VIT1'],s3]),
 'V restaurada':run([meta,['SHP-0001V','ATIVO','https://s.shopee.com.br/VIT1'],s3]),
}
exp={'com V ativa':('https://s.shopee.com.br/VIT1',True),'sem V':('https://s.shopee.com.br/VIT1',False),'V suspensa':('https://s.shopee.com.br/VIT1',False),'V restaurada':('https://s.shopee.com.br/VIT1',True)}
ok=0
for k,v in c.items():
    g=v['SHP-0001']==exp[k] and v['SHP-0003']==('https://s.shopee.com.br/VIT3',True)
    ok+=g; print(k,v,'OK' if g else 'FALHOU')
print(f'{ok}/4')
