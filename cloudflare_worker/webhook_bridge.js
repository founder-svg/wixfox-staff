/**
 * Cloudflare Worker: 100% Free Edge Webhook Proxy (100,000 req/day free)
 * Catches incoming webhooks from:
 * 1. wixfox.com lead forms
 * 2. Telegram Bot callback queries ([Approve] / [Reject] and /assign commands)
 * 3. Razorpay payment captured webhooks
 * And dispatches them to GitHub Actions via repository_dispatch (Zero Server Cost).
 */

export default {
  async fetch(request, env) {
    if (request.method !== 'POST') {
      return new Response(JSON.stringify({ status: 'ok', service: 'wixfox-edge-proxy' }), {
        headers: { 'Content-Type': 'application/json' }
      });
    }

    const url = new URL(request.url);
    const path = url.pathname;
    let payload = {};

    try {
      payload = await request.json();
    } catch (e) {
      payload = { text: await request.text() };
    }

    // Determine target GitHub dispatch event type
    let eventType = 'trigger_sales_run';
    const messageText = payload?.message?.text || '';

    if (messageText.startsWith('/assign')) {
      // Offline Task Assignment from Telegram!
      eventType = 'assign_agent_task';
    } else if (path.includes('telegram')) {
      eventType = 'trigger_telegram_action';
    } else if (path.includes('quote') || path.includes('docs')) {
      eventType = 'trigger_quote_request';
    } else if (path.includes('razorpay') || path.includes('payment')) {
      eventType = 'trigger_pm_finance';
    }

    // Dispatch to GitHub Actions API
    const repoOwner = env.GITHUB_OWNER || 'founder-svg';
    const repoName = env.GITHUB_REPO || 'wixfox-staff';
    const githubToken = env.GH_PAT_TOKEN; // Personal Access Token stored in Cloudflare Worker secret

    if (!githubToken) {
      return new Response(JSON.stringify({ error: 'GH_PAT_TOKEN not configured in Worker' }), { status: 500 });
    }

    const githubApi = `https://api.github.com/repos/${repoOwner}/${repoName}/dispatches`;
    const ghResponse = await fetch(githubApi, {
      method: 'POST',
      headers: {
        'Accept': 'application/vnd.github.v3+json',
        'Authorization': `token ${githubToken}`,
        'User-Agent': 'WixFox-Cloudflare-Worker'
      },
      body: JSON.stringify({
        event_type: eventType,
        client_payload: payload
      })
    });

    return new Response(JSON.stringify({
      status: 'dispatched_to_github',
      event: eventType,
      github_status: ghResponse.status
    }), {
      headers: { 'Content-Type': 'application/json' }
    });
  }
};
