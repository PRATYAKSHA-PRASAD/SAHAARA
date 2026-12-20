// Checks the generated Netlify Function without calling Groq.
// Run from the repository root after pwa/build.py:  node pwa/netlify_check.mjs
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const file = resolve(process.argv[2] || '../netlify-functions/groq.mjs');
const { default: handler, config } = await import(pathToFileURL(file).href);
const SITE = 'https://sahaara-demo.netlify.app';
const calls = [];
let groqReply = null, groqStatus = 200;
globalThis.fetch = async (url, init) => {
  calls.push({ url, init });
  return new Response(JSON.stringify({ model: 'openai/gpt-oss-120b', choices: [{ message: { content: JSON.stringify(groqReply) } }] }), { status: groqStatus });
};
const post = (path, body, origin = SITE) => handler(new Request(SITE + path, {
  method: 'POST', headers: { 'Content-Type': 'application/json', ...(origin ? { Origin: origin } : {}) },
  body: typeof body === 'string' ? body : JSON.stringify(body),
}));
const read = async r => [r.status, await r.json()];

assert.deepEqual(config.path.sort(), ['/api/brief', '/api/intake', '/api/status', '/guide']);

// No key: AI reports off and every feature falls back to local rules.
delete process.env.GROQ_API_KEY;
assert.deepEqual(await read(await handler(new Request(SITE + '/api/status'))), [200, { ai: false }]);
assert.equal((await read(await post('/guide', { query: 'blankets needed' })))[1].fallback, true);
process.env.GROQ_API_KEY = 'your_groq_api_key_here';
assert.deepEqual((await read(await handler(new Request(SITE + '/api/status'))))[1], { ai: false });
assert.equal(calls.length, 0);

process.env.GROQ_API_KEY = 'test-key';
assert.deepEqual((await read(await handler(new Request(SITE + '/api/status'))))[1], { ai: true });

// Only same-site POSTs with small JSON bodies are accepted.
assert.equal((await handler(new Request(SITE + '/guide'))).status, 405);
assert.equal((await post('/guide', { query: 'hi' }, null)).status, 403);
assert.equal((await post('/guide', { query: 'hi' }, 'https://evil.example')).status, 403);
assert.equal((await post('/guide', 'x'.repeat(5000))).status, 413);
assert.equal((await post('/guide', '[1]')).status, 400);
assert.equal((await post('/guide', { query: 'x'.repeat(401) })).status, 400);
assert.equal(calls.length, 0);

// Emergencies are answered by fixed rules and never sent.
for (const [query, lang, id, number] of [['An accident on the road', 'en', 'urgent', '112'], ['एक बच्चा खो गया है', 'hi', 'child', '1098'], ['child trapped after accident', 'en', 'urgentChild', '1098']]) {
  const [, d] = await read(await post('/guide', { query, lang }));
  assert.equal(d.provider, 'safety-rule'); assert.equal(d.id, id); assert.ok(d.reply.includes(number));
}
assert.deepEqual((await read(await post('/api/intake', { message: 'accident near Patna Junction' })))[1], { urgent: true });
assert.equal(calls.length, 0);

// Model output is filtered to the allowed sections, needs and areas.
groqReply = { reply: 'Open Private assistance.', routes: ['private', 'hack', 'civic', 'map'], kind: 'Blankets', area: 'Atlantis' };
let [, d] = await read(await post('/guide', { query: 'Someone needs blankets at Patna Junction' }));
assert.deepEqual([d.provider, d.routes, d.kind, d.area], ['groq', ['private', 'civic'], 'Blankets', null]);
const sent = calls.at(-1);
assert.equal(sent.url, 'https://api.groq.com/openai/v1/chat/completions');
assert.equal(sent.init.headers.Authorization, 'Bearer test-key');
assert.ok(!JSON.stringify(d).includes('test-key'));

groqReply = { kind: 'Blankets', area: 'Patna Junction', qty: 4, band: '2–5' };
[, d] = await read(await post('/api/intake', { message: 'Patna Jn gate 2 pe 4 buzurg bina kambal', channel: 'private' }));
assert.deepEqual([d.kind, d.area, d.qty, d.band], ['Blankets', 'Patna Junction', 4, '2–5']);
groqReply = { kind: 'Open manhole', area: 'Nowhere', qty: 99999, band: 'Lots' };
[, d] = await read(await post('/api/intake', { message: 'something odd', channel: 'private' }));
assert.deepEqual(d, {});

// Dispatch briefs validate their input like the laptop server.
assert.equal((await post('/api/brief', { area: 'Nowhere', kind: 'Blankets', count: 2 })).status, 400);
assert.equal((await post('/api/brief', { area: 'Patna Junction', kind: 'Blankets', count: [2] })).status, 400);
assert.equal((await post('/api/brief', { area: 'Patna Junction', kind: 'Blankets', count: 2, totalQty: '7' })).status, 400);
groqReply = { brief: 'Two reports at Patna Junction need 7 blankets.' };
[, d] = await read(await post('/api/brief', { area: 'Patna Junction', kind: 'Blankets', count: 2, totalQty: 7, lang: 'en' }));
assert.equal(d.provider, 'groq'); assert.ok(d.brief.includes('Patna Junction'));

// Groq errors fall back instead of failing the page.
groqStatus = 500;
assert.equal((await read(await post('/guide', { query: 'how do I donate blankets' })))[1].fallback, true);

console.log('Netlify function passed:', calls.length, 'stubbed Groq calls, no live requests');
