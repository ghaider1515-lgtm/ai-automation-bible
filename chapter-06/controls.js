'use strict';
let desk = createDesk();
const byId = id => document.getElementById(id);
function element(tag, text) {
  const node = document.createElement(tag);
  node.textContent = text;
  return node;
}
function show(lines) {
  const log = byId('log');
  log.replaceChildren(...lines.map(line => element('li', line)));
  const queue = byId('queue');
  queue.replaceChildren();
  const cards = desk.list();
  if (!cards.length) queue.textContent = 'No cards yet.';
  for (const card of cards) {
    const article = document.createElement('article');
    article.append(element('strong', card.id + ' · ' + card.team + ' · ' + card.state));
    article.append(element('p', card.kind + (card.promised ? ' · disputed commitment' : '')));
    if (card.state === 'Pending') {
      for (const choice of ['Confirm', 'Hold']) {
        const button = element('button', choice);
        if (choice === 'Hold') button.className = 'secondary';
        button.onclick = () => run(() => desk.decide(card.id, choice));
        article.append(button);
      }
    }
    queue.append(article);
  }
}
function run(action) {
  try { show(action()); }
  catch (error) { show([error.message]); }
}
byId('run').onclick = () => run(() =>
  desk.receive(byId('case').value, byId('kind').value,
               byId('promise').checked, byId('failure').checked));
byId('batch').onclick = () => run(() => {
  const batch = [['R-201','parcel',false],['R-202','charge',true],['R-203','other',false]];
  return batch.flatMap(item => desk.receive(...item, false));
});
byId('reset').onclick = () => {
  desk = createDesk();
  byId('case').value = 'r-104';
  byId('kind').value = 'glass';
  byId('promise').checked = byId('failure').checked = false;
  show(['Exercise reset']);
};
