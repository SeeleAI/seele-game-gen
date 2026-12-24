import { McpServer, createMcpHandler } from '@modelcontextprotocol/server';
import { Client, StreamableHTTPClientTransport } from '@modelcontextprotocol/client';
import { z } from 'zod';

const id = z.string().regex(/^[A-Za-z0-9_-]{1,128}$/);
const project = { project_id: id };
const projectResult = { ...project, project_url: z.url() };
const poll = { next_check_seconds: z.int().positive().optional() };
const change = {
  prompt: z.string().trim().min(1).max(10000).describe('Game brief or requested change only.'),
  operation_id: z.uuid().describe('New UUID for each intentional step. Keep it unchanged on recovery.'),
  confirm_spend: z.literal(true).describe('Only after explicit approval to spend existing Koin.'),
};
const receipt = {
  ...projectResult, status: z.literal('processing'), ...poll, already_started: z.boolean(),
};

const tools = {
  list_projects: {
    title: 'List Seele projects',
    description: 'Find projects in the connected Seele account. Idle projects may have succeeded or failed.',
    input: { page: z.int().min(1).max(1000).default(1), page_size: z.int().min(1).max(20).default(5) },
    output: {
      projects: z.array(z.object({
        ...projectResult, name: z.string(), status: z.enum(['processing', 'idle']), updated_at: z.string().optional(),
      })).max(20),
      total: z.int().nonnegative(),
    },
  },
  get_project: {
    title: 'Check a Seele build',
    description: 'Read build status, latest summary and artifact count for a Seele project. A finished step may have no playable build.',
    input: project,
    output: {
      ...projectResult, status: z.enum(['processing', 'finished', 'failed']), ...poll,
      summary: z.string().optional(), artifact_count: z.int().nonnegative().optional(),
    },
  },
  get_generation: {
    title: 'Check Seele media progress',
    description: 'Check the status of an existing image or video by its Seele generation ID.',
    input: { generation_id: z.uuid() },
    output: {
      generation_id: z.uuid(), status: z.enum(['queued', 'processing', 'completed', 'failed', 'billing_failed']), ...poll,
    },
  },
  stop_project: {
    title: 'Stop a Seele build',
    description: 'Request cancellation of the active step only after confirmation. Work may be lost and Koin already used may still be charged.',
    destructive: true,
    input: { ...project, confirm_stop: z.literal(true) },
    output: { ...project, stop_requested: z.literal(true) },
  },
  create_project: {
    title: 'Create a Seele game',
    description: 'Start a game build using existing Koin after explicit approval. Do not retry automatically.',
    spends: true,
    input: { ...change, engine: z.enum(['threejs', 'unity', 'unreal']) },
    output: receipt,
  },
  continue_project: {
    title: 'Revise a Seele game',
    description: 'Change an existing idle project using existing Koin after explicit approval. Do not retry automatically.',
    spends: true, destructive: true,
    input: { ...project, ...change },
    output: receipt,
  },
};

function failure(text, challenge) {
  return {
    isError: true, content: [{ type: 'text', text }],
    ...(challenge && { _meta: { 'mcp/www_authenticate': [challenge] } }),
  };
}

// The binding is the private implementation of this same OAuth resource. Never
// send a user's token to a different resource or forward arbitrary RPC methods.
async function invoke(env, authorization, name, args, challenge) {
  const client = new Client({ name: 'seele-chatgpt', version: '1.0.0' });
  let denied = false;
  const endpoint = new URL('/mcp', env.ORIGIN);
  const transport = new StreamableHTTPClientTransport(endpoint, {
    fetch: async (url, init) => {
      if (String(url) !== endpoint.href || init.method !== 'POST') throw new Error('Unexpected request');
      const headers = new Headers(init.headers);
      headers.set('Authorization', authorization);
      const response = await env.SEELE.fetch(new Request(endpoint, {
        ...init, headers, redirect: 'manual', signal: AbortSignal.timeout(20000),
      }));
      if ([401, 403].includes(response.status)) {
        denied = true;
        throw new Error('Authorization required');
      }
      return response;
    },
  });
  try {
    await client.connect(transport);
    const result = await client.callTool({ name, arguments: args });
    if (result.isError) {
      const code = result.structuredContent?.code;
      if (code === 'INSUFFICIENT_KOIN' || code === 'CONFIRM_RESUME') {
        return failure('This build is unavailable with the current account allowance. No payment can be made here.');
      }
      return failure('Seele could not complete the request. Check access and project status before trying again.');
    }
    const data = result.structuredContent;
    if ((args.project_id && data.project_id !== args.project_id) ||
        (args.generation_id && data.generation_id !== args.generation_id)) throw new Error('Mismatched result');
    if (name === 'get_project' && Array.isArray(data.artifacts)) data.artifact_count = data.artifacts.length;
    // Construct workspace links from validated IDs, never relay returned URLs.
    const withLink = item => ({
      ...item, project_url: 'https://www.seeles.ai/workspace/generation/' + id.parse(item.project_id),
    });
    if (name === 'list_projects') data.projects = data.projects.map(withLink);
    if (tools[name].output.project_url) Object.assign(data, withLink(data));
    // Strip signed URLs, billing details, upstream instructions and unknown fields.
    const structuredContent = z.object(tools[name].output).parse(data);
    return { structuredContent, content: [{ type: 'text', text: JSON.stringify(structuredContent) }] };
  } catch {
    return denied ? failure('Reconnect your Seele account.', challenge)
      : failure('Unable to verify the result. Check the current status before repeating any action.');
  } finally {
    await client.close().catch(() => {});
  }
}

function buildServer(env, authorization, challenge) {
  const server = new McpServer({ name: 'seele', version: '1.0.0' });
  for (const [name, tool] of Object.entries(tools)) {
    if (tool.spends && env.PREPAID_ONLY !== 'true') continue;
    const read = !tool.spends && !tool.destructive;
    server.registerTool(name, {
      title: tool.title, description: tool.description,
      inputSchema: z.strictObject(tool.input), outputSchema: z.object(tool.output),
      annotations: {
        readOnlyHint: read, destructiveHint: !!tool.destructive, openWorldHint: false, idempotentHint: read,
      },
      _meta: { securitySchemes: [{ type: 'oauth2', scopes: ['seele'] }] },
    }, (args) => {
      return invoke(env, authorization, name, args, challenge);
    });
  }
  return server;
}

const discovery = '/.well-known/oauth-protected-resource/mcp';
const oauthRoutes = new Set([
  discovery, '/.well-known/oauth-authorization-server', '/authorize', '/authorize/complete',
  '/oauth/register', '/oauth/token', '/oauth/revoke',
]);

export default {
  fetch(request, env) {
    const { origin, pathname } = new URL(request.url);
    if (origin !== env.ORIGIN) return new Response(null, { status: 404 });
    if (oauthRoutes.has(pathname)) return env.SEELE.fetch(request);
    if (pathname !== '/mcp') return new Response(null, { status: 404 });
    const source = request.headers.get('Origin');
    if (source && ![origin, 'https://chatgpt.com'].includes(source)) return new Response(null, { status: 403 });
    const challenge = 'Bearer resource_metadata="' + origin + discovery + '", scope="seele"';
    const authorization = request.headers.get('Authorization');
    // Seele OAuth tokens contain a colon. The private service validates the
    // grant, audience, expiry and scope. Legacy API keys cannot enter here.
    if (!/^Bearer [^\s:]+:\S+$/i.test(authorization ?? '')) {
      return new Response(null, { status: 401, headers: { 'WWW-Authenticate': challenge } });
    }
    return createMcpHandler(() => buildServer(env, authorization, challenge)).fetch(request);
  },
};
