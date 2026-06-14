# Setting up remote OAuth with WorkOS AuthKit + ngrok

This walks through running the bridge in `oauth` + `remote` mode against a real
identity provider (WorkOS AuthKit), exposed publicly via ngrok so MCP clients
can complete a real login.

> **Why a public URL?** With a real IdP, the bridge advertises a *resource URL*
> (`<BRIDGE_PUBLIC_URL>/mcp`) that you must register with the provider, and the
> MCP spec requires it to be a public **HTTPS** URL. `http://localhost` is
> normally rejected. AuthKit never connects *to* your bridge — the public URL is
> only needed as a valid, registerable resource identifier. ngrok is just the
> easiest way to get a free public HTTPS URL for local development.

---

## One-time setup

### 1. WorkOS AuthKit

1. Sign up at <https://workos.com> (free up to 1M monthly active users).
2. **Get your AuthKit domain**: Dashboard → **Domains** (or Overview). It looks
   like `https://your-project-12345.authkit.app`.
3. **Enable Dynamic Client Registration (DCR)**: Dashboard →
   **Connect → Configuration** → **MCP Auth settings** → turn on
   **Dynamic Client Registration** (optionally **Client ID Metadata Document**).
   DCR is what lets MCP clients (Inspector, Claude) self-register.

   Verify it's on — this should return a `registration_endpoint`:
   ```bash
   curl -s https://your-project-12345.authkit.app/.well-known/oauth-authorization-server \
     | python3 -m json.tool | grep registration_endpoint
   ```

### 2. ngrok

1. Install: `brew install ngrok`
2. Sign up at <https://dashboard.ngrok.com/signup> and copy your authtoken from
   <https://dashboard.ngrok.com/get-started/your-authtoken>.
3. Register it once:
   ```bash
   ngrok config add-authtoken <YOUR_TOKEN>
   ```

### 3. `.env`

Set the bridge to remote OAuth and fill in your AuthKit values
(`BRIDGE_PUBLIC_URL` is filled in per-session below):

```bash
AUTH_MODE=oauth
OAUTH_PROVIDER=remote

BRIDGE_PUBLIC_URL=        # filled in each session (see below)

OAUTH_ISSUER=https://your-project-12345.authkit.app
OAUTH_JWKS_URI=https://your-project-12345.authkit.app/oauth2/jwks
# OAUTH_AUTH_SERVER  -> leave blank (defaults to OAUTH_ISSUER)
# OAUTH_AUDIENCE     -> leave blank to skip the audience check
OAUTH_ALGORITHM=RS256
```

> **`.env` gotcha:** keep comments on their own lines. A comment after a blank
> value (`OAUTH_AUDIENCE=   # ...`) gets parsed *as the value* by dotenv.

---

## Each session: set up the URL

ngrok's free tier gives a **new URL every time it starts**, so these steps
(and the resource registration) must be repeated whenever you restart ngrok.

### 1. Start the bridge

```bash
uv run -m mcp_auth_bridge
```

### 2. Start the tunnel (separate terminal)

```bash
ngrok http 8000
```

Copy the `Forwarding https://XXXX.ngrok-free.dev -> http://localhost:8000` URL.
(Or read it programmatically: `curl -s http://localhost:4040/api/tunnels`.)

### 3. Point the bridge at the public URL

Edit `.env`:

```bash
BRIDGE_PUBLIC_URL=https://XXXX.ngrok-free.dev
```

Then **restart the bridge** so it re-reads `.env`. Confirm it advertises the
right resource + your AuthKit as the authorization server:

```bash
curl -s https://XXXX.ngrok-free.dev/.well-known/oauth-protected-resource/mcp \
  -H "ngrok-skip-browser-warning: 1" | python3 -m json.tool
# resource           -> https://XXXX.ngrok-free.dev/mcp
# authorization_servers -> ["https://your-project-12345.authkit.app/"]
```

### 4. Register the resource URL in WorkOS

Dashboard → **Connect → Configuration** → MCP **resource indicators** → add the
**exact** resource URL the bridge advertises:

```
https://XXXX.ngrok-free.dev/mcp
```

It must match exactly (scheme, host, `/mcp` path). Re-do this each time the
ngrok URL changes.

### 5. Connect a client

```bash
npx @modelcontextprotocol/inspector
```

- Transport: **Streamable HTTP**
- URL: `https://XXXX.ngrok-free.dev/mcp`  ← the **public** URL, not localhost
- Connect → it discovers AuthKit, self-registers (DCR), and shows the real
  AuthKit login page. Log in → tools list.

---

## Troubleshooting

**"Protected resource `https://…/mcp` does not match expected
`http://localhost:8000/mcp`"**
You connected the client to `localhost` but the bridge advertises the ngrok URL.
Once `BRIDGE_PUBLIC_URL` is set, connect the client to the **public URL**.

**`invalid_token` / client hits the bridge's `/token` or
`/.well-known/oauth-authorization-server` (404)**
Stale OAuth state cached in the client from an earlier in-memory test (when the
bridge was its own authorization server). Clear the client's OAuth state and
reconnect:
- Inspector: **Auth Settings → Clear**, or DevTools → Application →
  **Clear site data**, then hard-reload.

**Resource mismatch after restarting ngrok**
New ngrok URL → update `BRIDGE_PUBLIC_URL` in `.env`, restart the bridge, and
re-register the new resource URL in WorkOS (steps 3–4).

**Using a different provider (Descope, Keycloak, …)**
The remote path is provider-agnostic. Point `OAUTH_ISSUER` / `OAUTH_JWKS_URI` at
that provider's OIDC discovery values — no code changes.
