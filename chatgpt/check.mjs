// Read-only public discovery checks. No account, token or tool call needed.
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

const config = JSON.parse(await readFile(new URL('./plugin/.mcp.json', import.meta.url)));
const { url, extensions } = config.mcpServers.seele;
const { auth } = extensions['com.openai'];
const origin = new URL(url).origin;
const metadata = origin + '/.well-known/oauth-protected-resource/mcp';
const get = endpoint => fetch(endpoint, { redirect: 'error', signal: AbortSignal.timeout(10000) });
const challenge = await get(url);
assert.equal(challenge.status, 401);
assert.ok(challenge.headers.get('www-authenticate')?.includes(metadata));
const resource = await (await get(metadata)).json();
assert.equal(resource.resource, url);
assert.ok(resource.authorization_servers.includes(origin));
assert.ok(resource.scopes_supported.includes('seele'));
const issuer = await (await get(origin + '/.well-known/oauth-authorization-server')).json();
assert.equal(issuer.issuer, origin);
assert.equal(issuer.authorization_endpoint, auth.authorizationUrl);
assert.equal(issuer.token_endpoint, auth.tokenUrl);
assert.equal(issuer.registration_endpoint, auth.registrationUrl);
assert.ok(issuer.code_challenge_methods_supported.includes('S256'));
console.log('OAuth discovery matches the directory package.');
