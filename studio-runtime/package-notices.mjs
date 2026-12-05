import {readFile, readdir, mkdir, copyFile, writeFile} from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';

// Retain the notices actually shipped by each locked, installed package.
// GSAP 3.13.0 ships its license reference in package.json and README.md,
// plus a proprietary notice in dist/gsap.js, rather than a LICENSE file.
export async function packageNotices(root, output) {
  const lock = JSON.parse(await readFile(path.join(root, 'package-lock.json'), 'utf8'));
  const destination = path.join(output, 'licenses');
  await mkdir(destination, {recursive: true});
  const packages = [];
  for (const [location, locked] of Object.entries(lock.packages)) {
    if (!location) continue;
    assert.ok(location.startsWith('node_modules/') && !location.split('/').includes('..'));
    const directory = path.join(root, location);
    let metadata;
    try { metadata = JSON.parse(await readFile(path.join(directory, 'package.json'), 'utf8')); }
    catch (error) {
      if (error.code === 'ENOENT' && locked.optional) continue;
      throw error;
    }
    assert.equal(metadata.version, locked.version, `Version drift: ${location}`);
    assert.ok(metadata.license, `Missing license metadata: ${location}`);
    const files = (await readdir(directory)).filter(name => /^(licen[cs]e|copying|notice|copyright)([.-]|$)/i.test(name));
    const gsap = metadata.name === 'gsap' && metadata.version === '3.13.0';
    assert.ok(files.length || gsap, `No license notices: ${location}`);
    const folder = path.join(destination, location.replaceAll('/', '__'));
    await mkdir(folder, {recursive: true});
    const retained = [];
    for (const name of ['package.json', ...files, ...(gsap ? ['README.md'] : [])]) {
      const bytes = await readFile(path.join(directory, name));
      assert.ok(bytes.length, `Empty notice: ${location}/${name}`);
      await copyFile(path.join(directory, name), path.join(folder, name));
      retained.push({file: path.relative(output, path.join(folder, name)).split(path.sep).join('/'), sha256: createHash('sha256').update(bytes).digest('hex')});
    }
    if (gsap) {
      const readme = await readFile(path.join(directory, 'README.md'), 'utf8');
      const source = await readFile(path.join(directory, 'dist/gsap.js'), 'utf8');
      const notice = source.match(/\/\*![\s\S]*?\*\//)?.[0];
      assert.match(metadata.license, /gsap\.com\/standard-license/);
      assert.match(readme, /license/i);
      assert.ok(notice && /GSAP 3\.13\.0/.test(notice) && /license/i.test(notice), 'GSAP upstream notice missing');
      await writeFile(path.join(folder, 'source-notice.txt'), notice + '\n');
      retained.push({file: path.relative(output, path.join(folder, 'source-notice.txt')).split(path.sep).join('/'), sha256: createHash('sha256').update(notice + '\n').digest('hex')});
    }
    packages.push({name: metadata.name, version: metadata.version, license: metadata.license, source: locked.resolved, integrity: locked.integrity, retained});
  }
  assert.ok(packages.length, 'No installed dependencies found');
  await writeFile(path.join(destination, 'manifest.json'), JSON.stringify({packages, scope: 'Notices supplied by installed npm packages; GSAP terms are referenced, not re-licensed. Browser binaries and node_modules are not redistributed.'}, null, 2) + '\n');
  return packages;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const packages = await packageNotices(process.cwd(), path.resolve(process.env.OUTPUT || 'out'));
  console.log(`PASS: retained notices and package provenance for ${packages.length} dependencies`);
}
