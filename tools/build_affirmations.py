"""WABV The Living Word Daily Affirmations: assemble, validate and publish the collection.
Reads content/affirmations/batches/*.json, writes master.json, schedule.json, manuscript, editorial metadata,
the compact app.json that the app embeds, and a verification report. Run: python3 tools/build_affirmations.py [--eo PATH]"""
import json,glob,re,sys,datetime,os,itertools
D='content/affirmations'
START=datetime.date(2026,12,29);END=datetime.date(2027,12,31);TOTAL=(END-START).days+1
bible=json.load(open('data/bible.json',encoding='utf-8'))
names={b['n'].lower():i for i,b in enumerate(bible)}
names['psalm']=names['psalms']
REF=re.compile(r'^((?:[123] )?[A-Za-z]+(?: [A-Za-z]+)*) (\d+)(?::(\d+)(?:[\u2013-](\d+))?)?$')
AMER=re.compile(r"\b(honor\w*|favor\w*|color\w*|savior\w*|neighbor\w*|labor\w*|center\w*|behavior\w*|fulfill\b|fulfills\b|fulfillment|defense|program\b|judgment\w*|realiz\w*|recogniz\w*|organiz\w*|emphasiz\w*|civiliz\w*|criticiz\w*|prioritiz\w*|energiz\w*|utiliz\w*|harbor\w*|vigor\w*|rumor\w*|flavor\w*|armor\w*|splendor\w*|endeavor\w*|humor\w*|candor\w*|ardor\w*|valor\w*|theater|meter|gray|practice[sd]?\b(?<=practiced))\b",re.I)
# toward and judgment and practiced are accepted British forms, so they are removed below
ALLOW={'toward','judgment','judgments','practiced','practice','practices','program'}
BAD_THEOLOGY=re.compile(r"\b(i am a god|little gods|god is my servant|force god|demand from god|name it and claim|you can have anything)\b",re.I)
def words(t):return len(t.split())
def parse_ref(r):
    m=REF.match(r.strip())
    if not m:return None,"unparsable"
    nm=m.group(1).lower()
    if nm not in names:return None,"unknown book '%s'"%m.group(1)
    b=names[nm];c=int(m.group(2))
    if c<1 or c>len(bible[b]['c']):return None,"chapter out of range"
    ch=bible[b]['c'][c-1];vs={v for v,_ in ch if v}
    if m.group(3):
        v1=int(m.group(3));v2=int(m.group(4) or v1)
        if v1 not in vs or v2 not in vs or v2<v1:return None,"verse out of range"
    return (b,c),None
def shingles(t,n=5):
    w=re.findall(r"[a-z']+",t.lower());return {' '.join(w[i:i+n]) for i in range(max(0,len(w)-n+1))}
def load():
    items={}
    for f in sorted(glob.glob(D+'/batches/batch-*.json')):
        for x in json.load(open(f,encoding='utf-8')):
            x['batch']=os.path.basename(f)
            if x['n'] in items:print("DUPLICATE day",x['n'],file=sys.stderr)
            items[x['n']]=x
    return items
def main():
    eo=None
    if '--eo' in sys.argv:eo=sys.argv[sys.argv.index('--eo')+1]
    items=load();rep={'errors':[],'warnings':[],'coverage':{},'eo':'not checked'}
    days=[]
    for n in range(1,TOTAL+1):
        x=items.get(n)
        if not x:continue
        d=START+datetime.timedelta(days=n-1)
        w=words(x['b']);x['d']=d.isoformat();x['w']=w;x['id']="WABV-LW-%03d"%n
        if w>175:rep['errors'].append("Day %d: %d words (max 175)"%(n,w))
        elif w<140 or w>160:rep['warnings'].append("Day %d: %d words (target 140-160)"%(n,w))
        if not 3<=len(x['r'])<=4:rep['errors'].append("Day %d: %d references (need 3-4)"%(n,len(x['r'])))
        if len(set(x['r']))!=len(x['r']):rep['errors'].append("Day %d: repeated reference"%n)
        for r in x['r']:
            _,e=parse_ref(r)
            if e:rep['errors'].append("Day %d: reference '%s' %s"%(n,r,e))
        for m in AMER.finditer(x['b']):
            if m.group(0).lower() not in ALLOW:rep['warnings'].append("Day %d: possible American spelling '%s'"%(n,m.group(0)))
        if BAD_THEOLOGY.search(x['b']):rep['errors'].append("Day %d: theology phrase needs review"%n)
        if re.search(r"[\u2014]|--",x['b']):rep['warnings'].append("Day %d: dash in body"%n)
        days.append(x)
    have={x['n'] for x in days};missing=[n for n in range(1,TOTAL+1) if n not in have]
    rep['coverage']={'required':TOTAL,'written':len(days),'missing_count':len(missing),'first':START.isoformat(),'last':END.isoformat()}
    if missing:rep['warnings'].append("%d days not yet written (first missing: Day %d)"%(len(missing),missing[0]))
    # originality inside the collection
    sh={x['n']:shingles(x['b']) for x in days};openers={}
    for x in days:
        op=' '.join(re.findall(r"[a-z']+",x['b'].lower())[:5]);openers.setdefault(op,[]).append(x['n'])
    for op,ns in openers.items():
        if len(ns)>1:rep['warnings'].append("Days %s open alike: '%s'"%(ns,op))
    ns=sorted(sh)
    for a,b in itertools.combinations(ns,2):
        if not sh[a] or not sh[b]:continue
        j=len(sh[a]&sh[b])/len(sh[a]|sh[b])
        if j>0.08:rep['errors' if j>0.2 else 'warnings'].append("Days %d and %d share wording (Jaccard %.2f)"%(a,b,j))
    # first sentences must be unique
    fs={}
    for x in days:fs.setdefault(re.split(r'(?<=[.!?]) ',x['b'])[0].lower(),[]).append(x['n'])
    for s,l in fs.items():
        if len(l)>1:rep['errors'].append("Days %s have the same first sentence"%l)
    # cross-collection check against EO (separate dataset), if supplied
    if eo and os.path.exists(eo):
        eot=open(eo,encoding='utf-8').read();eosh=shingles(eot,6);hits=0
        wab=shingles(' '.join(t for b in bible for c in b['c'] for v,t in c),6)  # Scripture wording shared with WABV itself is not duplication
        for x in days:
            s=shingles(x['b'],6);own=s-wab;c=len(own&eosh)/max(1,len(s))
            if c>0.04:
                runs=sorted(own&eosh)[:4];rep['errors'].append("Day %d overlaps EO text (%.0f%% of 6-word runs): %s"%(x['n'],c*100,runs));hits+=1
        rep['eo']="checked against EO affirmation text (Scripture wording shared with WABV excluded): %d days flagged"%hits
    # outputs
    meta={'name':'The Living Word Daily Affirmations','app':'WABV','independent_of':'EO Multiversion Bible','start':START.isoformat(),'end':END.isoformat(),'total_required':TOTAL,
      'style':{'language':'British English','target_words':'140-160','max_words':175,'references':'3-4','voice':'first-person, revelation-driven declarations','titles':'none'},
      'status':'complete' if not missing and not rep['errors'] else 'in progress','batches':sorted({x['batch'] for x in days}),
      'owner_benchmark':{'days':[1,2,3,4,5,6,7],'file':'source/owner-supplied-benchmark-days-1-7.txt','status':'awaiting owner confirmation'}}
    json.dump(meta,open(D+'/editorial.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    master=[{'id':x['id'],'n':x['n'],'date':x['d'],'words':x['w'],'body':x['b'],'references':x['r'],'status':x.get('status','draft'),'source':x.get('src','original')} for x in days]
    json.dump({'collection':meta['name'],'start':meta['start'],'end':meta['end'],'count':len(master),'affirmations':master},open(D+'/master.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    json.dump({x['d']:x['id'] for x in days},open(D+'/schedule.json','w',encoding='utf-8'),indent=0)
    json.dump({'start':meta['start'],'end':meta['end'],'days':[{'d':x['d'],'b':x['b'],'r':x['r']} for x in days]},open(D+'/app.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    md=['# The Living Word Daily Affirmations','','Word Alive Bible Version (WABV). One affirmation for each day, %s to %s.'%(START.strftime('%d %B %Y').lstrip('0'),END.strftime('%d %B %Y').lstrip('0')),'']
    cur=None
    for x in days:
        d=datetime.date.fromisoformat(x['d']);mk=d.strftime('%B %Y')
        if mk!=cur:md+=['## '+mk,''];cur=mk
        md+=['### '+d.strftime('%A %d %B %Y').replace(' 0',' '),'','*'+x['id']+' · Day %d of %d · %d words*'%(x['n'],TOTAL,x['w']),'',x['b'],'','**Scriptural foundation:** '+'; '.join(x['r'])+'.','']
    open(D+'/WABV-Living-Word-Daily-Affirmations.md','w',encoding='utf-8').write('\n'.join(md))
    json.dump(rep,open(D+'/verification-report.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    ws=[x['w'] for x in days]
    print("written %d/%d  words min/avg/max %s/%s/%s  errors %d  warnings %d  EO: %s"%(len(days),TOTAL,min(ws),round(sum(ws)/len(ws)),max(ws),len(rep['errors']),len(rep['warnings']),rep['eo']))
    for e in rep['errors'][:40]:print("ERROR",e)
    if '-v' in sys.argv:
        for e in rep['warnings'][:80]:print("warn",e)
    return 1 if rep['errors'] else 0
sys.exit(main())
