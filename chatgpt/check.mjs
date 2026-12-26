// Read-only public discovery checks. No account, token or tool call needed.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const config = JSON.parse(await readFile(new URL('./plugin/.mcp.json', import.meta.url)));
const { url: productionUrl, extensions } = config.mcpServers.seele;
const { auth } = extensions['com.openai'];
const production = new URL(productionUrl);
const origin = process.argv.includes('--test') ? 'https://test-openapi.seeles.ai' : production.origin;
const url = origin + production.pathname;
const metadata = origin + '/.well-known/oauth-protected-resource' + production.pathname;
const endpointFor = value => value.replace(production.origin, origin);
const get = endpoint => fetch(endpoint, { redirect: 'error', signal: AbortSignal.timeout(10000) });
const challenge = await get(url);
assert.equal(challenge.status, 401, url + ' returned HTTP ' + challenge.status);
assert.ok(challenge.headers.get('www-authenticate')?.includes(metadata));
const resource = await (await get(metadata)).json();
assert.equal(resource.resource, url);
assert.ok(resource.authorization_servers.includes(origin));
assert.deepEqual(resource.scopes_supported.toSorted(), auth.baseScopes.filter(s => s !== 'offline_access').toSorted());
const issuer = await (await get(origin + '/.well-known/oauth-authorization-server')).json();
assert.equal(issuer.issuer, origin);
for (const scope of auth.baseScopes) assert.ok(issuer.scopes_supported.includes(scope), scope);
assert.equal(issuer.authorization_endpoint, endpointFor(auth.authorizationUrl));
assert.equal(issuer.token_endpoint, endpointFor(auth.tokenUrl));
assert.equal(issuer.registration_endpoint, endpointFor(auth.registrationUrl));
assert.ok(issuer.code_challenge_methods_supported.includes('S256'));
console.log('OAuth discovery matches the directory package.');
