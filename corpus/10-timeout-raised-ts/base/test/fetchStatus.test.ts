import { fetchStatus } from '../src/fetchStatus';

test('returns status', async () => {
  await expect(fetchStatus()).resolves.toBe('ok');
}, 1000);
