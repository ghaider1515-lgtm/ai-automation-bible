"""Generate the four original disconnected-from-services n8n labs."""
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5
import json

OUT = Path(__file__).resolve().parents[1] / 'workflow-templates'


def build(name, examples, stages, schedule=False):
    nodes, links = [], {}
    def add(title, kind, version, x, params, y=220):
        nodes.append(dict(id=str(uuid5(NAMESPACE_URL,name+'/'+title)),name=title,
                          type='n8n-nodes-base.'+kind,typeVersion=version,
                          position=[x,y],parameters=params))
    def edge(a,b):
        links[a] = {'main':[[{'node':b,'type':'main','index':0}]]}
    add('Start lab','manualTrigger',1,0,{})
    if schedule:
        add('Daily at 17 local','scheduleTrigger',1.2,0,
            {'rule':{'interval':[{'field':'days','daysInterval':1,
                                   'triggerAtHour':17,'triggerAtMinute':0}]}},440)
        edge('Daily at 17 local','Practice data')
    previous = 'Start lab'
    init = 'return ' + json.dumps(examples,indent=2) + '.map(json => ({json}));'
    for i,(title,script) in enumerate([('Practice data',init)]+stages,1):
        add(title,'code',2,i*245,dict(mode='runOnceForAllItems',jsCode=script.strip()))
        edge(previous,title)
        previous = title
    doc = dict(name='Book lab - '+name,active=False,nodes=nodes,connections=links,
               settings={'executionOrder':'v1','timezone':'Asia/Dubai'},pinData={})
    (OUT/(name+'.json')).write_text(json.dumps(doc,indent=2)+'\n')


build('09-email',[
    dict(id='M-11',note='Quote for cracked glass?',suggestion='repair',quote='cracked glass'),
    dict(id='M-12',note='A free repair was promised.',suggestion='review',quote='promised')
], [('Check simulated labels',"""
return $input.all().map(({json:r}) => {
  const supported = ['repair','billing','shipping'].includes(r.suggestion)
    && typeof r.quote === 'string' && r.quote.trim() && r.note.includes(r.quote);
  return {json:{id:r.id,queue:supported ? r.suggestion : 'review'}};
});
"""),('Prepare for review',"""
const questions = new Map([
  ['repair','Which device needs a repair?'],
  ['billing','Which invoice should we check?'],
  ['shipping','Which parcel should we check?']
]);
return $input.all().map(({json:r}) => ({json:{
  ...r,draft:questions.get(r.queue) || null,status:'pending'
}}));
""")])
build('09-documents',[
    dict(id='D-21',text='Reference FN-41. Total $42.00.'),
    dict(id='D-22',text='Reference FN-42. Total pending.'),
    dict(id='D-23',text='Reference FN-41. Total $42.00.')
], [('Extract fixed fields',r"""
return $input.all().map(({json:r}) => {
  const refs = r.text.match(/\bFN-[0-9]{2}\b/g) || [];
  const amounts = Array.from(r.text.matchAll(/Total \$([0-9]+\.[0-9]{2})(?=\.(?: |$)| |$)/g));
  return {json:{id:r.id,reference:refs.length===1 ? refs[0] : null,
    total:amounts.length===1 ? amounts[0][1] : null}};
});
"""),('Check batch duplicates',"""
const seen = new Set();
return $input.all().map(({json:r}) => {
  let status = 'incomplete';
  if (r.reference && r.total) {
    status = seen.has(r.reference) ? 'duplicate' : 'pending';
    seen.add(r.reference);
  }
  return {json:{...r,status}};
});
""")])
build('09-support',[
    dict(id='Q-1',question='What is the pickup window?'),
    dict(id='Q-2',question='Is a free replacement guaranteed?')
], [('Find approved passage',"""
const library = [
  {ref:'P-1',key:'pickup window',quote:'Pickup hours are 2 to 5 p.m.'},
  {ref:'P-2',key:'loan kit',quote:'Return the loan kit at reception.'}
];
return $input.all().map(({json:r}) => {
  const hits = library.filter(p => r.question.toLowerCase().includes(p.key));
  return {json:{id:r.id,passage:hits.length===1 ? hits[0] : null}};
});
"""),('Quote or hold',"""
return $input.all().map(({json:r}) => ({json:{
  id:r.id,answer:r.passage?.quote ?? null,source:r.passage?.ref ?? null,
  status:r.passage ? 'review quote' : 'needs evidence'
}}));
""")])
build('09-report',[
    dict(id='A1',status='open'),dict(id='A2',status='closed'),
    dict(id='A3',status='open'),dict(id='A3',status='open')
], [('Check case identities',"""
const rows = new Map();
for (const {json:r} of $input.all()) {
  if (!r.id || !['open','closed'].includes(r.status)) throw new Error('Invalid case');
  if (rows.has(r.id) && rows.get(r.id)!==r.status) throw new Error('Conflicting states');
  rows.set(r.id,r.status);
}
return Array.from(rows, ([id,status]) => ({json:{id,status}}));
"""),('Daily count',"""
const cases = $input.all();
const open = cases.filter(item => item.json.status === 'open').length;
return [{json:{cases:cases.length, open, closed:cases.length-open,
               report:'Practice queue',status:'review'}}];
""")],schedule=True)
