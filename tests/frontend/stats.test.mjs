import assert from 'node:assert/strict';
import { test } from 'node:test';

import { formatEvaluation } from '../../frontend/js/stats.js';

// score is in centipawns, and is positive when White is ahead
const cases = [
    { score: 300, isMate: false, expected: 'White +3.0' },
    { score: -150, isMate: false, expected: 'Black +1.5' },
    { score: 0, isMate: false, expected: 'Even' },
    // Too small to show: these round to 0.0
    { score: 4, isMate: false, expected: 'Even' },
    { score: -4, isMate: false, expected: 'Even' },
    { score: 100001, isMate: true, expected: 'White has mate' },
    { score: -100000, isMate: true, expected: 'Black has mate' },
];

for (const { score, isMate, expected } of cases) {
    test(`score ${score}, isMate ${isMate} shows "${expected}"`, () => {
        assert.equal(formatEvaluation(score, isMate), expected);
    });
}
