import { expect, test } from 'vitest'
import { snapshotValue } from '../../../src/snapshot-value'

test('object', () => {
  expect(snapshotValue()).toMatchSnapshot()
})
