import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp, mkdir, writeFile, readFile, rm} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {packageNotices} from './package-notices.mjs';

async function fixture(t, version = '1.0.0') {
  const root = await mkdtemp(path.join(tmpdir(), 'waraqa-notices-'));
  t.after(() => rm(root, {recursive: true, force: true}));
  const dependency = path.join(root, 'node_modules/example');
  await mkdir(dependency, {recursive: true});
  await writeFile(path.join(root, 'package-lock.json'), JSON.stringify({packages: {'': {}, 'node_modules/example': {version: '1.0.0'}}}));
  await writeFile(path.join(dependency, 'package.json'), JSON.stringify({name: 'example', version, license: 'MIT'}));
  return {root, dependency, output: path.join(root, 'out')};
}

test('retains lowercase license and NOTICE with exact byte hashes', async t => {
  const {root, dependency, output} = await fixture(t);
  await writeFile(path.join(dependency, 'license.txt'), 'License fixture\n');
  await writeFile(path.join(dependency, 'NOTICE'), 'Notice fixture\n');
  const [entry] = await packageNotices(root, output);
  assert.equal(entry.retained.length, 3);
  for (const item of entry.retained) assert.equal(createHash('sha256').update(await readFile(path.join(output, item.file))).digest('hex'), item.sha256);
});
test('fails closed on missing license notice', async t => {
  const {root, output} = await fixture(t);
  await assert.rejects(packageNotices(root, output), /No license notices/);
});
test('rejects package version drift', async t => {
  const {root, output} = await fixture(t, '2.0.0');
  await assert.rejects(packageNotices(root, output), /Version drift/);
});
