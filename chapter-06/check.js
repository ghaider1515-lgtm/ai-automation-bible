'use strict';
function check(value) { if (!value) throw new Error('Lab assertion failed'); }
function rejects(action) {
  try { action(); } catch (error) { return true; }
  return false;
}
const lab = createDesk();
check(rejects(() => lab.receive('wrong', 'glass', false, false)));
lab.receive(' r-104 ', 'glass', false, false);
check(lab.list()[0].id === 'R-104' && lab.list()[0].team === 'Repair');
check(lab.receive('R-104','glass',false,false)[2].startsWith('Repeat'));
check(lab.receive('R-104','charge',true,false)[2].startsWith('Conflicting'));
check(lab.list().length === 1 && lab.list()[0].team === 'Repair');
lab.receive('R-105','charge',true,true);
check(lab.list().length === 1);
lab.receive('R-105','charge',true,false);
check(lab.list()[1].team === 'Shift lead');
check(rejects(() => lab.decide('R-104','Send')));
lab.decide('R-104','Hold');
check(lab.list()[0].state === 'Held');
check(rejects(() => lab.decide('R-104','Confirm')));
lab.decide('R-105','Confirm');
check(lab.list()[1].state === 'Confirmed');
const copy = lab.list();
copy[1].state = 'Pending';
check(lab.list()[1].state === 'Confirmed');
lab.receive('R-106','other',false,false);
check(lab.list()[2].team === 'Shift lead');
