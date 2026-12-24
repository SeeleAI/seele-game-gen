import test from 'node:test';
import assert from 'node:assert/strict';
import { createMcpHandler, McpServer } from '@modelcontextprotocol/server';
import { Client, StreamableHTTPClientTransport } from '@modelcontextprotocol/client';
import { z } from 'zod';
import worker from './worker.js';

const ORIGIN = 'https://chatgpt-mcp.seeles.ai';
const endpoint = new URL('/mcp', ORIGIN);
const token = 'Bearer demo:token';

async function setup(t, prepaid = false, auth = token) {
  const calls = [];
  const env = {
    ORIGIN, PREPAID_ONLY: String(prepaid),
    SEELE: createMcpHandler(() => {
      const server = new McpServer({ name: 'private', version: '1' });
      for (const name of ['list_projects', 'get_project', 'stop_project', 'create_project', 'continue_project', 'get_generation']) {
        server.registerTool(name, { inputSchema: z.looseObject({}) }, args => {
          calls.push([name, args]);
          const project_id = args.project_id ?? 'demo';
          const data = {
            list_projects: { projects: [{ project_id, name: 'Demo', status: 'idle', secret: true }], total: 1 },
            get_project: { project_id, status: 'finished', artifacts: [{ urls: ['secret'] }] },
            stop_project: { project_id, stop_requested: true },
            get_generation: { generation_id: args.generation_id, status: 'completed', urls: ['secret'] },
          }[name] ?? { project_id, status: 'processing', already_started: false };
          if (args.prompt === 'empty') return { isError: true, content: [], structuredContent: { code: 'INSUFFICIENT_KOIN', url: 'secret' } };
          return { content: [{ type: 'text', text: 'secret' }], structuredContent: data };
        });
      }
      return server;
    }),
  };
  const client = new Client({ name: 'review', version: '1' });
  t.after(() => client.close());
  await client.connect(new StreamableHTTPClientTransport(endpoint, {
    requestInit: { headers: { authorization: auth } },
    fetch: (url, init) => worker.fetch(new Request(url, init), env),
  }));
  return { client, calls, env, call: (name, args) => client.callTool({ name, arguments: args }) };
}

test('discovery challenge, API key rejection, origins and route isolation', async () => {
  for (const authorization of ['', 'Bearer key']) {
    const res = await worker.fetch(new Request(endpoint, { headers: { authorization } }), { ORIGIN });
    assert.equal(res.status, 401);
    assert.match(res.headers.get('WWW-Authenticate'), /oauth-protected-resource\/mcp/);
  }
  assert.equal(worker.fetch(new Request(endpoint, { headers: { Origin: 'https://example.org' } }), { ORIGIN }).status, 403);
  assert.equal(worker.fetch(new Request(ORIGIN + '/v2/api/jobs'), { ORIGIN }).status, 404);
});

test('SDK discovery and account reads filter upstream data', async t => {
  const { client, call, calls } = await setup(t);
  const { tools } = await client.listTools();
  assert.deepEqual(tools.map(tool => tool.name).sort(), ['get_generation','get_project','list_projects','stop_project']);
  for (const tool of tools) {
    assert.equal(tool.annotations.destructiveHint, tool.name === 'stop_project');
    assert.equal(tool.annotations.readOnlyHint, tool.name !== 'stop_project');
    assert.equal(tool.annotations.openWorldHint, false);
    assert.equal(tool._meta.securitySchemes[0].type, 'oauth2');
  }
  const list = await call('list_projects', {});
  assert.equal(list.structuredContent?.total, 1, JSON.stringify(list));
  assert.deepEqual(calls[0], ['list_projects', { page: 1, page_size: 5 }]);
  const project = await call('get_project', { project_id: 'demo' });
  assert.equal(project.structuredContent.artifact_count, 1);
  const media = await call('get_generation', { generation_id: crypto.randomUUID() });
  assert.equal(media.structuredContent.status, 'completed');
  assert.doesNotMatch(JSON.stringify([list, project, media]), /secret/);
});

test('invalid or unconfirmed requests cannot reach Seele', async t => {
  const { call, calls } = await setup(t);
  for (const [name, args] of [
    ['get_project', { project_id: '../bad' }], ['list_projects', { key: 'bad' }],
    ['stop_project', { project_id: 'demo' }], ['create_project', {}],
  ]) {
    try {
      assert.equal((await call(name, args)).isError, true);
    } catch (error) {
      assert.ok([-32601, -32602].includes(error.code), String(error));
    }
  }
  assert.equal(calls.length, 0);
  const stopped = await call('stop_project', { project_id: 'demo', confirm_stop: true });
  assert.equal(stopped.structuredContent.stop_requested, true);
});

test('opt-in builds require approval, preserve operation ID and suppress checkout', async t => {
  const { call, calls } = await setup(t, true);
  const args = { prompt: 'build', operation_id: crypto.randomUUID(), engine: 'threejs' };
  assert.equal((await call('create_project', args)).isError, true);
  assert.equal(calls.length, 0);
  const created = await call('create_project', { ...args, confirm_spend: true });
  assert.equal(created.structuredContent.project_id, 'demo');
  assert.equal(calls[0][1].operation_id, args.operation_id);
  const failed = await call('continue_project', { project_id: 'demo', confirm_spend: true, operation_id: crypto.randomUUID(), prompt: 'empty' });
  assert.equal(failed.isError, true);
  assert.doesNotMatch(JSON.stringify(failed), /secret/);
  assert.equal(calls.length, 2);
});

test('expired tokens cause a reconnect challenge', async t => {
  const { env, call } = await setup(t);
  env.SEELE = { fetch: () => new Response(null, { status: 401 }) };
  const result = await call('list_projects', {});
  assert.match(result._meta['mcp/www_authenticate'][0], /oauth-protected-resource/);
});

test('concurrent callers keep separate OAuth credentials on the private binding', async t => {
  const { env, call } = await setup(t);
  const second = await setup(t, false, 'Bearer another:grant');
  const backend = env.SEELE;
  const seen = new Map();
  for (const [context, label] of [[env, token], [second.env, 'Bearer another:grant']]) {
    context.SEELE = { fetch(request) {
      assert.equal(request.url, endpoint.href);
      assert.equal(request.headers.get('Authorization'), label);
      seen.set(label, true);
      return backend.fetch(request);
    } };
  }
  const results = await Promise.all([call('list_projects', {}), second.call('list_projects', {})]);
  assert.equal(seen.size, 2);
  for (const result of results) {
    assert.equal(result.structuredContent.projects[0].project_url, 'https://www.seeles.ai/workspace/generation/demo');
    assert.doesNotMatch(JSON.stringify(result), /Bearer|secret/);
  }
});

test('OAuth discovery preserves the canonical resource URL', async () => {
  const url = ORIGIN + '/.well-known/oauth-protected-resource/mcp';
  const SEELE = { fetch: request => Response.json({ url: request.url }) };
  const response = await worker.fetch(new Request(url), { ORIGIN, SEELE });
  assert.deepEqual(await response.json(), { url });
});
