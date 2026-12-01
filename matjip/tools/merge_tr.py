import re,json,subprocess,glob,sys,os
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')+'/'
# 사용: python3 merge_tr.py <번역 폴더>  (폴더 안의 dish.txt, r*.txt 를 data_i18n.js 에 합침)
os.chdir(sys.argv[1])
js=subprocess.check_output(['node','-e','global.window={};require("%sdata_i18n.js");console.log(JSON.stringify(window.TR))'%D])
TR=json.loads(js)
L=['en','ja','vi','id']
# dishes
for line in (open('dish.txt',encoding='utf8') if os.path.exists('dish.txt') else []):
    line=line.rstrip('\n')
    if not line.strip(): continue
    p=line.split('|'); assert len(p)==5,line
    for i,l in enumerate(L): TR[l]['dish'][p[0]]=p[i+1]
blocks={}
cur=None
for f in sorted(glob.glob('r*.txt')):
    for line in open(f,encoding='utf8'):
        line=line.rstrip('\n')
        if line.startswith('=== '): cur=line[4:].strip(); blocks[cur]={}; continue
        if not line.strip(): continue
        p=line.split('|'); assert len(p)==5,(f,line[:50])
        blocks[cur][p[0]]=p[1:]
def build(kv,li):
    r={}
    for k in ['name','program','episode','title','pill','heroText','note','menuWhat','aroundNote']:
        if k in kv: r[k]=kv[k][li].replace('\\n','\n')
    def seq(prefix):
        out=[];n=1
        while prefix+str(n) in kv: out.append(kv[prefix+str(n)][li]);n+=1
        return out
    r['intro']=seq('i'); r['hist']=seq('h')
    tips=[];n=1
    while 't%dh'%n in kv: tips.append([kv['t%dh'%n][li],kv['t%db'%n][li]]);n+=1
    if tips: r['tips']=tips
    ar=[];n=1
    while 'a%dn'%n in kv: ar.append([kv['a%dn'%n][li],kv['a%dd'%n][li]]);n+=1
    r['around']=ar
    info={}
    for k,n in [('hours','ih'),('off','io'),('tel','it'),('park','ip')]:
        if n in kv: info[k]=kv[n][li].replace('\\n','\n')
    if info: r['info']=info
    return r
for id_,kv in blocks.items():
    for i,l in enumerate(L): TR[l]['r'][id_]=build(kv,i)
lines=open(D+'data_i18n.js',encoding='utf8').read().split('\n')
head=lines[:1]
out=head[:]+['window.TR={};']
for l in L: out.append('window.TR[%s]=%s;'%(json.dumps(l),json.dumps(TR[l],ensure_ascii=False,separators=(',',':'))))
open(D+'data_i18n.js','w',encoding='utf8').write('\n'.join(out)+'\n')
print(len(blocks),'blocks merged')
