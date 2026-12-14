/**
 * Return a proposed disposition for four columns, without network calls.
 * @param {Array<Array<string>>} rows ID, service, permission, commitment.
 * @return {Array<Array<string>>} One status per incoming record.
 * @customfunction
 */
function BENCHROUTE(rows) {
  if (!Array.isArray(rows) || rows.length > 200) {
    throw new Error('Supply a range of at most 200 rows.');
  }
  const counts = new Map();
  for (const row of rows) {
    if (!Array.isArray(row) || row.length !== 4) {
      throw new Error('Select exactly four columns.');
    }
    const id = String(row[0]).trim().toUpperCase();
    counts.set(id, (counts.get(id) || 0) + 1);
  }
  return rows.map(row => {
    const [id, service, permission, dispute] = row.map(v => String(v).trim().toLowerCase());
    if (!id && !service && !permission && !dispute) return [''];
    if (permission !== 'yes') return ['Hold locally'];
    if (!/^r-[0-9]{3}$/.test(id) || counts.get(id.toUpperCase()) !== 1) {
      return ['Check ID'];
    }
    if (dispute !== 'no') return ['Shift lead'];
    if (service === 'screen' || service === 'battery') return ['Repair'];
    return ['Check service'];
  });
}
