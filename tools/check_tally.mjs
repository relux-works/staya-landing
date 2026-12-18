// Compare the public full-turnout example with draft.3 and independently computed thresholds.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { count } from "../assets/tally.mjs";

const corpus = JSON.parse(readFileSync(process.argv[2], "utf8"));
const example = corpus.cases.find(row => row.id === "vake-7000");
const input = { ...corpus.inputs[example.base], ...example.set };
assert.equal(input.protected, true);
assert.equal(input.eligible, 10000);
assert.deepEqual(input.rows, [[7000, 100, "yes"], [3000, 200, "no"]]);
const actual = count(7000, 100, 200);
assert.equal(actual.code, example.expected.code);
assert.equal(actual.heads, example.expected.facts.heads);
assert.equal(actual.points, example.expected.facts.weight);
assert.equal(actual.total, input.weight);

// Under fixed weights, solve y * a >= 2 * (10000 - y) * b for the first passing integer y.
let cases = 0;
for (const yes of [100, 150, 200]) {
  for (const no of [100, 150, 200]) {
    const cutoff = Math.ceil(20000 * no / (yes + 2 * no));
    for (let n = 0; n <= 10000; n++) {
      const row = count(n, yes, no);
      assert.equal(row.heads, n);
      assert.equal(row.points, n * yes);
      assert.equal(row.total, 10000 * no + n * (yes - no));
      assert.equal(row.code, n < 6667 ? "REJECTED" : n < cutoff ? "RECONFIRM" : "RATIFIED");
      cases++;
    }
  }
}
// The reader cannot count more slots than the roll or accept fractional or out-of-profile weights.
for (const args of [[-1, 100, 100], [10001, 100, 200], [1.5, 100, 100], [1, 99, 150],
                    [0, 100, 201], [1, 150.5, 150], [NaN, 150, 100], ["7000", 100, 200]]) {
  assert.throws(() => count(...args), RangeError);
}
console.log("Verified the pinned example,", cases, "full-turnout splits and 8 invalid inputs.");
