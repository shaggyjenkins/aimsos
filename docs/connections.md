# Connections: AIMS-OS for anyone's station

Goal: everything v1 does for HRN, done for any station, with nothing hardcoded. A new user enters their own stream, analytics and social accounts in one place, and the tiles light up.

## Rule

No station, site, account or key lives in the image or the repo. Every tile reads from the **connection registry**. A tile whose connection is missing shows "Connect" instead of data.

## Connection types (first pass)

| Type | What the user enters | Used by |
|---|---|---|
| Stream | Server URL and type: Icecast, SHOUTcast, or a hosted service (SecureNet, Live365). Mount, optional admin login for listener stats | Now Playing, listeners, history |
| Analytics | GA4 property ID plus access (service-account key or Google sign-in) | Website traffic tiles |
| Social | Per account: a scheduler (Buffer, Nuelink) or a direct platform (Meta, X, YouTube) | Posting, social metrics |
| Store / other | Added later as modules | Finance, shop tiles |

## Design

- **Provider adapters.** Each service is one small module with the same interface (`test()`, `fetch()`, optionally `post()`). Adding a service means adding an adapter, not touching tiles.
- **Connections app.** One settings screen per type, with a **Test** button on every connection that says plainly what worked or failed.
- **Secrets.** Stored per user on the machine, readable only by that user, never in the repo, never in logs. Encrypted at rest once the keyring is wired in.
- **Presets.** Stream and analytics get presets (Icecast, SHOUTcast, Live365, SecureNet) so users fill in a few fields, not a URL scheme.

## Things to verify before building each adapter

- Which hosted services expose listener and now-playing data, and under what terms. Do not assume; read each one's current docs.
- **Social is the hard part.** Meta and X require each user to register their own developer app and pass review, and API access and pricing change often. Schedulers (Buffer, Nuelink) are simpler for users where their API access is open. Build the scheduler adapters first, direct platforms after.
- GA4 needs either a service-account key the user creates or an OAuth app we would have to register and maintain. Service account first.

## Order

1. Connection registry and storage format.
2. Stream adapter (Icecast/SHOUTcast status) and the Stream connection screen. Feeds Now Playing.
3. GA4 adapter and screen.
4. First scheduler adapter, then direct platforms.
