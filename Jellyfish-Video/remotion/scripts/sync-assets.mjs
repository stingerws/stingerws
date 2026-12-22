// Copies ../assets, ../audio, ../renders and ../subtitles into remotion/public + src/data and writes a manifest.
// Remotion falls back gracefully (still image or gradient) when a Blender render is missing.
import fs from 'node:fs'; import path from 'node:path'; import {fileURLToPath} from 'node:url';
const here = path.dirname(fileURLToPath(import.meta.url)); const root = path.resolve(here, '..', '..'); const pub = path.resolve(here, '..', 'public');
const cp = (from, to) => { fs.mkdirSync(path.dirname(to), {recursive: true}); fs.copyFileSync(from, to); };
const walk = (d) => fs.existsSync(d) ? fs.readdirSync(d, {withFileTypes: true}).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]) : [];
const manifest = {videos: {}, stills: {}, audio: {}, assets: {}};
for (const f of walk(path.join(root, 'assets'))) { const rel = path.relative(path.join(root, 'assets'), f); cp(f, path.join(pub, 'assets', rel)); manifest.assets[rel] = true; }
for (const f of walk(path.join(root, 'audio'))) { if (!/\.(mp3|wav|m4a)$/i.test(f)) continue; const rel = path.relative(path.join(root, 'audio'), f); cp(f, path.join(pub, 'audio', rel)); manifest.audio[rel] = true; }
for (const f of walk(path.join(root, 'renders'))) {
  const rel = path.relative(path.join(root, 'renders'), f);
  if (/^s\d\d.*\.mp4$/i.test(rel)) { cp(f, path.join(pub, 'renders', rel)); manifest.videos[rel.slice(0, 3)] = rel; }      // s01.mp4 ...
  if (/^stills\/.*\.png$/i.test(rel)) { cp(f, path.join(pub, 'renders', rel)); manifest.stills[path.basename(rel).slice(0, 3)] = rel; }
}
cp(path.join(root, 'subtitles', 'voiceover.json'), path.resolve(here, '..', 'src', 'data', 'voiceover.json'));
fs.writeFileSync(path.resolve(here, '..', 'src', 'data', 'manifest.json'), JSON.stringify(manifest, null, 2));
console.log('synced:', Object.keys(manifest.videos).length, 'videos,', Object.keys(manifest.stills).length, 'stills,', Object.keys(manifest.audio).length, 'audio,', Object.keys(manifest.assets).length, 'assets');
