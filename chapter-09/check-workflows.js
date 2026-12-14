'use strict';
// Run only on the original, reviewed files. Code-node bodies are executable.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const cases = {
  email: [{id:'M-11',queue:'repair',draft:'Which device needs a repair?',status:'pending'},
          {id:'M-12',queue:'review',draft:null,status:'pending'}],
  documents: [{id:'D-21',reference:'FN-41',total:'42.00',status:'pending'},
              {id:'D-22',reference:'FN-42',total:null,status:'incomplete'},
              {id:'D-23',reference:'FN-41',total:'42.00',status:'duplicate'}],
  support: [{id:'Q-1',answer:'Pickup hours are 2 to 5 p.m.',source:'P-1',status:'review quote'},
            {id:'Q-2',answer:null,source:null,status:'needs evidence'}],
  report: [{cases:3,open:2,closed:1,report:'Practice queue',status:'review'}]
};
for (const [key,expected] of Object.entries(cases)) {
  const file = path.join(__dirname,'..','workflow-templates','09-'+key+'.json');
  const flow = JSON.parse(fs.readFileSync(file,'utf8'));
  const nodes = new Map(flow.nodes.map(n=>[n.name,n]));
  function run(data) {
    let items = data ? data.map(json=>({json})) : [];
    let name = data ? 'Practice data' : 'Start lab';
    const visited = new Set();
    while (flow.connections[name]) {
      assert.ok(!visited.has(name));
      visited.add(name);
      name = flow.connections[name].main[0][0].node;
      const step = nodes.get(name);
      assert.equal(step.type,'n8n-nodes-base.code');
      const execute = new Function('$input',step.parameters.jsCode);
      items = execute({all:()=>items});
    }
    return items.map(r=>r.json);
  }
  assert.deepEqual(run(),expected);
  if (key==='report') {
    assert.throws(()=>run([{id:'A',status:'open'},{id:'A',status:'closed'}]),/Conflicting/);
  }
  if (key==='support') {
    assert.equal(run([{id:'X',question:'Pickup window and loan kit?'}])[0].answer,null);
  }
  if (key==='email') {
    assert.equal(run([{id:'X',note:'A',quote:'B',suggestion:'billing'}])[0].draft,null);
  }
  if (key==='documents') {
    assert.equal(run([{id:'X',text:'FN-41 Total $2.10. Total $3.15.'}])[0].status,'incomplete');
  }
  console.log(key,'passed sample and edge case');
}
