const fs = require('node:fs'), assert = require('node:assert/strict')
const read = path => JSON.parse(fs.readFileSync(path, 'utf8'))
const a = 1903967291919501696n
assert.equal(Number(a), Number(a+1n))
assert.deepEqual(JSON.parse(JSON.stringify([String(a),String(a+1n)])).map(BigInt), [a,a+1n])
const proof = read(process.argv[2])
const wire = read(0)
const s = wire.page.rows[0].product_selection
assert.equal(typeof s.member.tag, 'string')
assert.equal(s.member.tag, s.anchor.size)
assert.equal(BigInt(s.member.tag).toString(), s.member.tag)
process.stdout.write(JSON.stringify(wire))
for (const n of [proof.extract.product_selection.member.tag, proof.extract.product_selection.anchor.size]) {
  assert.equal(BigInt(n), 1903967291919501824n)
  assert.equal(JSON.stringify(n), '1903967291919501800')
}
assert.equal(s.member.tag, String(a))
for (const candidate of wire.page.rows[0].archive_candidates) {
  assert.equal(typeof candidate.member.tag, 'string')
  if (candidate.anchor) assert.equal(candidate.member.tag,candidate.anchor.size)
}
