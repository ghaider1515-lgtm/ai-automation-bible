'use strict';
// A local, temporary queue. No network, storage or outbound actions.
function createDesk() {
  const cards = new Map();
  const teams = new Map([['glass','Repair'], ['parcel','Shipping'], ['charge','Billing']]);
  function receive(raw, kind, promised, offline) {
    if (typeof raw !== 'string' || typeof promised !== 'boolean' ||
        typeof offline !== 'boolean' || !(teams.has(kind) || kind === 'other')) {
      throw new Error('Check the intake fields.');
    }
    const id = raw.trim().toUpperCase();
    if (!/^R-[0-9]{3}$/.test(id)) throw new Error('Use an ID such as R-104.');
    const trace = ['Received ' + raw, 'Normalized to ' + id];
    const existing = cards.get(id);
    if (existing) {
      trace.push(existing.kind === kind && existing.promised === promised ?
        'Repeat delivery. Existing card kept.' :
        'Conflicting data. Check the original. No overwrite.');
      return trace;
    }
    if (offline) {
      trace.push('Simulated lookup failed. No card saved. Retry after recovery.');
      return trace;
    }
    const team = promised ? 'Shift lead' : teams.get(kind) || 'Shift lead';
    trace.push('Suggested ' + team, 'Waiting for human review');
    cards.set(id, {id, kind, promised, team, state: 'Pending'});
    return trace;
  }
  function decide(id, choice) {
    const item = cards.get(id);
    if (!item || item.state !== 'Pending') throw new Error('Select a pending card.');
    if (choice !== 'Confirm' && choice !== 'Hold') throw new Error('Unknown decision.');
    item.state = choice === 'Confirm' ? 'Confirmed' : 'Held';
    return [id + ' · ' + item.state, 'Only the local card changed.'];
  }
  return {receive, decide, list: () => Array.from(cards.values(), card => ({...card}))};
}
