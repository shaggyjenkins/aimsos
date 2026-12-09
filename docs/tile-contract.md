# AIMS-OS — Tile and Source Contract

Spec rev 1. Built from the AIMS v1 repo (`shaggyjenkins/aims`, GUI Alpha 2, control API, shared DB module, systemd units). Items marked **(v1)** are how v1 works today. Items marked **(new)** are proposed for AIMS-OS.

Not read yet: most daemons, `scripts/`, and the AIMS2 repo. Anything about those is marked **verify**.

---

## 1. Purpose

Make a tile a file you drop in, not code you edit. In v1 a new tile means changing two places: the layout and renderer in `tiles.py`, and a fetch method in `data.py`. AIMS-OS needs tiles for other businesses and other people's accounts, so the contract moves that into a small manifest per tile.

The wall loop spec (`aims-wall-loop-spec.md`) reads the same manifest. One file defines the wall tile, the expanded view and the loop slide.

---

## 2. What v1 does (keep this)

- **(v1)** Small daemons, one job each, run under systemd. They write to one SQLite file, `/mnt/aims-data/aims.db`, in WAL mode through `shared/db.get_connection()`. Daemons never call each other.
- **(v1)** The wall opens the database read-only (`file:...?mode=ro`). A fast pass every 5 seconds reads the newest listener snapshot. A slow pass every 60 seconds reads plays, requests, traffic, shop, geo, map dots and growth.
- **(v1)** The website's REST endpoints every 60 seconds (`/wp-json/hrn/v1/station`, and `solid-10` every fifth pass). `systemctl list-units "aims-*"` every 10 seconds.
- **(v1)** One `State` object holds everything the wall draws. A field of `None` means no data, and the tile says NO DATA. Each change bumps a version number and the canvas redraws.
- **(v1)** A tile is three things: a rectangle in `WALL`, a wall renderer in `REST`, an expanded renderer in `EXP`.
- **(v1)** Faults: a failed always-on service raises a fault. `FAULT_TILE` maps the service to the tile that grows and goes red. A service that is only restarting does not raise one.
- **(v1)** Rule 5, "no data, no number": live mode never fills a gap with a demo value. Per-source override in config (`"sources": {"services": "live", "site": "demo"}`).
- **(v1)** Privacy by column: the wall never selects revenue, requester names or emails, phone numbers, IPs, cities or user agents.
- **(v1)** Ask AIMS runs `scripts.aims_query --once "<question>"` as a subprocess. Other clients use the control API (Flask, port 8420).

Tables the v1 wall reads: `listener_snapshots`, `song_requests`, `website_traffic`, `shopify_snapshots`, `listener_geo`, `live_listeners`, `spl_category_history`, `aims_post_log`.

---

## 3. Principles

1. The store is the bus. Daemons write, tiles read. A tile never calls an outside API itself, with one exception: public endpoints on a short cache (the show schedule).
2. Read-only by default. A tile can only change something through the control API, with a hold-to-confirm.
3. No data, no number. A tile shows NO DATA, CACHED, STALE or OFFLINE. It never shows a guess.
4. Privacy is enforced where the data is read, not in each renderer.
5. A tile declares what it needs, and the system can say what a tile can and cannot see.

---

## 4. Layers

```
Sources      Securenet, SPL, GA4, Shopify, Nuelink, Meta, YouTube, the site's REST
   |
Daemons      one job each, systemd, write only          (v1)
   |
Store        aims.db (station) + client store (clients)  (v1 / new)
   |
aims-core    reads the store through safe views, serves  (new)
             a local API on 127.0.0.1 with a token
   |
Tiles        wall tile, expanded view, loop slide        (new manifest)
```

Why aims-core: in v1 the wall opens the database itself, and so does every other client. In AIMS-OS the desktop tiles, the wall, the loop slides and remote clients should share one reader, so privacy rules and staleness live in one place.

aims-core is a small read service, not a new framework. It is the v1 `LiveProvider` split out of the GUI.

---

## 5. The tile manifest

One TOML file per tile in `~/aims/tiles/` (system tiles ship in `/usr/share/aims-os/tiles/`). Example, from the v1 Now Playing tile:

```toml
id          = "nowplaying"
name        = "Now playing"
class       = "glance"          # glance | act | locked
sensitivity = "public"          # public | internal | private
theme_aware = true

[[source]]
id    = "snap"
type  = "sqlite"
view  = "v_wall_listener_snapshots"   # a safe view, see section 8
query = "select ts, listeners, peak, track from {view} order by id desc limit 40"
every_s       = 5
stale_after_s = 180        # past this the tile shows STALE
offline_after_s = 180      # past this the lens/header shows OFFLINE

[fault]
units = ["aims-securenet"]  # replaces FAULT_TILE

[wall]
size  = [4, 2]              # grid columns, rows
view  = "nowplaying_wall"

[expanded]
view  = "nowplaying_full"

[slide]
view        = "nowplaying_slide"
hold_s      = 10
interrupts  = []
```

A tile for another business has the same shape:

```toml
id          = "client.pain-supplement"
name        = "Pain supplement"
class       = "glance"
sensitivity = "internal"
client      = "pain-supplement"

[[source]]
id    = "pace"
type  = "sqlite"
view  = "v_client_campaign_pace"
query = "select spent, budget, day_of_month, days_in_month from {view} where client = :client"
every_s       = 300
stale_after_s = 7200

[wall]
size = [2, 1]
view = "campaign_pace"

[slide]
view = "campaign_pace_slide"
optin = true               # per-client opt-in, skipped while locked
```

### Field reference

| Field | Meaning |
|---|---|
| `class` | `glance` read-only. `act` has controls (hold to confirm). `locked` needs the password to show anything. |
| `sensitivity` | `public` may go on the wall and any slide. `internal` wall and slides only while unlocked. `private` never on the wall or in the loop (Finance). |
| `source[]` | One or more inputs. Types in section 6. |
| `stale_after_s` | Age at which the tile shows STALE. |
| `offline_after_s` | Age at which the whole wall shows OFFLINE (v1: 3 minutes for the listener feed). |
| `fault.units` | Systemd units whose failure grows and reds this tile. |
| `wall` / `expanded` / `slide` | Names of views. The views are the only code in a tile. |

---

## 5a. Tiles are modules

Decided: a tile is a module inside one cohesive system, not a standalone app. aims-core is the host. A module can be turned off and back on without touching any other module.

A module is a bundle:

- the manifest (section 5)
- its views (wall, expanded, slide)
- optionally, the daemon unit that feeds it (for example `aims-meta` for the Meta tile)
- optionally, its safe database views

Manifest additions:

```toml
[module]
enabled   = true            # the switch
requires  = []              # other modules this one needs, by id
owns_units = ["aims-meta"]  # daemons that start and stop with the module
```

**State machine:** `installed -> enabled -> running`, and back through `disabled`. A module can also be `failed`, which is the fault state in section 7.

**Disable does this:**
1. The tile leaves the wall, the desktop tile layer and the loop. The grid reflows.
2. Units in `owns_units` are stopped, so a disabled module does no polling and spends no API quota.
3. Its data stays in the store. Nothing is deleted.
4. No fault is raised for it. A stopped unit that belongs to a disabled module is not a failure. This replaces v1's `FAULT_TILE` logic, which would have flagged it.
5. The loop skips its slide. The loop spec's slide count adjusts on its own.

**Enable does this:**
1. Units start. The tile returns to the wall in its last grid slot if it is free, otherwise the next free one.
2. It shows its last stored data as STALE until the first fresh pull lands, then goes LIVE. It never shows a number without an age.

**Dependencies:** disabling a module that another one `requires` asks first and lists what goes with it. A module with a missing dependency stays `disabled` and says why.

**Where the switch lives:** System Settings, in a Modules pane (list, toggle, status, last data time). The same switch is available from Ask AIMS and the control API (`POST /modules/<id>/enable`, `/disable`), with the token and audit line from section 9. Disabled state is stored in config, so it survives reboot.

**Isolation:** a crash in one module's views or daemon fails that module only. aims-core catches it, marks the module `failed`, and the rest of the wall keeps running. This answers open question 1: one host, modules inside it, crash containment per module.

---

## 6. Source types

| Type | Reads | Rules |
|---|---|---|
| `sqlite` | A safe view in a store, read-only | Query must select from the declared view. Row cap. 3 s timeout. |
| `http_json` | A public endpoint | Cache the last good answer. After a failure show CACHED, not a blank. Never send credentials. |
| `systemd` | `systemctl list-units` for named units | Maps to up, restarting, failed, scheduled, down. |
| `command` | A local command with fixed arguments | Argument list only, no shell. Timeout. Used for Ask AIMS. |
| `file` | A file or folder | Read-only. Used for things like SPL logs once the SMB fetch lands them locally. |

v1 already does the first three. `command` is how `aims_query --once` works today. `file` is new.

---

## 7. States

A tile is always in one of these. The state is drawn, never hidden.

| State | When | Drawn |
|---|---|---|
| LIVE | Newest data is younger than `stale_after_s` | Normal |
| CACHED | Source failed, last good answer is shown | CACHED tag (v1 does this for On Air Now) |
| STALE | Data older than `stale_after_s` | Value dimmed, "No update since HH:MM" |
| NO DATA | Nothing to read yet | NO DATA, no number |
| FAULT | A unit in `fault.units` failed | Tile grows and goes red, with the last 30 log lines in Ask AIMS (v1) |
| OFFLINE | Nothing new for `offline_after_s` | Header and wall show OFFLINE |

Slides in the wall loop use the same states and skip a tile that has been STALE for an hour.

---

## 8. Privacy at the reader

v1 relies on each query remembering to leave out the private columns. That works until someone adds a query. AIMS-OS moves it into the database.

- **(new)** Create SQL views for everything a tile may read, named `v_wall_*` and `v_client_*`. A view exposes only the safe columns. Example: `v_wall_song_requests` has source, artist, title, status, received_at, handled_at and no requester, email or message.
- **(new)** aims-core opens the database read-only and its tile queries run only against those views. A manifest that names a base table is rejected at load time.
- **(new)** `never_read` stays in the manifest as documentation and as a load-time check.
- **(v1 rule kept)** Revenue and the finance ledger are never in a wall view. Finance is a `locked` tile that opens its own window.

---

## 9. Actions

- **(v1)** Request remove, stream acknowledge and the break controls are drawn but disabled or demo-only. Only Finance lock and Ask AIMS work.
- **(new)** Every action goes through the control API. It requires a token and writes an audit line: who, what, when. Hold-to-confirm in the tile, as in v1 rule 4.
- **(new)** The control API binds to `127.0.0.1` by default. Remote clients are a setting, with a token. v1 binds `0.0.0.0` with no authentication, on purpose, for the home LAN. That is fine at home and should not ship in an OS.
- **(new)** Ask AIMS goes through a sandbox: read-only by default, approval before it spends or edits, no network for code it generates. See the AIMS-OS notes.

---

## 10. Client tiles (from AIMS 2)

- One tile per business. Click it for all of that business's metrics only. Each has a Notes section.
- The data comes from daemons that write to a client store, the same way station data does. Sources named so far: Nuelink (social), GA4 (three sites as of Nov 25), Meta, YouTube, X.
- **verify:** how AIMS2 stores and fetches these today. I have not read `shaggyjenkins/AIMS2`.
- **decided:** Meta (Facebook) and YouTube are pulled straight from their APIs by daemons, not through Supermetrics. Each is its own module with its own unit (`aims-meta`, `aims-youtube`) so either can be turned off alone.
- **consequence:** the OS has to hold API tokens. They live in a root-owned secrets file read by the daemon only. They never reach a tile, a view, the wall process or Ask AIMS. Token expiry (Meta tokens do expire) shows as that module's FAULT with a plain message, not a blank tile.
- **verify:** API quotas and the exact fields pulled; I haven't read the AIMS2 code.
- The client store should not sit in `aims.db`. Station data and other people's data get separate files, so a client tile can never be pointed at station tables or the reverse.

---

## 11. v1 tiles as manifests

| v1 tile | Source | AIMS-OS change |
|---|---|---|
| Now Playing | `listener_snapshots`, `aims-securenet` | None |
| Listener Map | `live_listeners` (lat/lon only), `listener_geo` | None |
| On Air Now | site `/hrn/v1/station` | Becomes the hero tile |
| By the Numbers | `song_requests`, `website_traffic`, `listener_snapshots` | Visitors stays GA sessions summed by day |
| Request Desk | `song_requests` (safe view) | Controls via control API |
| Stream | `aims-stream-health` | Fault source |
| Shout-outs | not wired in v1 | Needs a source. **verify:** table or files |
| Solid 10 | site `/hrn/v1/solid-10` | None |
| Shop | `shopify_snapshots` (orders only) | None |
| Web | `website_traffic` | None |
| History | `spl_category_history` | None |
| Finance | locked, own window | `private`, never in the loop |
| DJ Dashboard | not wired in v1 | `aims-push` fault source |
| Growth | `aims_post_log` + fixed schedule | Shop Promo is paused as of Nov 29 |
| Services | `systemctl` | Moves into `fault.units` |
| **The lens** | listener snapshots | **Removed from the wall** and the loop. Its numbers fold into the reach slide. |

---

## 12. Migration from v1

1. Create the safe views in `aims.db`. Nothing else changes yet.
2. Split `LiveProvider` out of the GUI into aims-core. Same loops, same intervals, now behind a local API.
3. Write manifests for the tiles that already work (Now Playing, Map, Request Desk, Numbers, Web, Shop, History). Keep the v1 renderers as the first views.
4. Move `ALWAYS_ON`, `SCHEDULED` and `FAULT_TILE` out of `data.py` and into the manifests and unit files.
5. Add the token and the audit line to the control API. Bind to localhost.
6. Add the loop slide view to each manifest, then the loop itself.
7. Add the client store and the first client tile (pain supplement pacing).

Each step leaves v1 working. Commit after each, as the README says.

---

## 13. Acceptance checks

1. A new tile file dropped in `tiles/` appears on the wall without editing Python.
2. A manifest that names a base table, or a column outside its view, is refused at load with a plain message.
3. A tile with no rows shows NO DATA. Stopping the securenet poller turns Now Playing STALE after the declared time and the wall OFFLINE after the declared time.
4. Stopping the site endpoint shows CACHED on On Air Now, not a blank.
5. A failed unit in `fault.units` grows and reds exactly that tile.
6. No view, query result or log line contains a requester name, email, IP, city or revenue figure.
7. The control API refuses a request without the token and refuses all remote requests with default settings.
8. A client tile cannot read station tables, and a station tile cannot read client tables.
9. A tile with `sensitivity = "private"` never appears in any wall or loop view.
10. Disabling a module removes its tile and slide, stops its units, raises no fault, and keeps its data.
11. Re-enabling it shows STALE data with its age, then LIVE after the first pull.
12. Disabling a module that others require lists them and asks first.
13. Killing one module's daemon or views fails that module only; the rest of the wall keeps running.
14. A Meta or YouTube token is unreadable from any tile, view or Ask AIMS query.

---

## 14. Known issues found in v1

- Control API: bound to `0.0.0.0`, no authentication. Deliberate for the home LAN.
- Timezone: the GUI guesses whether database timestamps are UTC or HST by comparing the newest row to the clock. It falls back to HST if the data is stale. Better to store timezone in the schema or the config.
- Sessions today undercounts when one listener leaves and another joins between two snapshots. The spec already says so.
- Schema is split. `shared/db.py` defines six tables, but the GUI also reads `live_listeners`, `spl_category_history` and `aims_post_log`. **verify:** where those are created.
- Stream status is inferred from the stream watcher service, so a dead stream and a dead watcher look the same.

---

## 15. Open questions

1. ~~Process model~~ Decided: modules inside one host (section 5a).
2. Where does the client store live, and who can read it on a shared machine?
3. ~~Supermetrics or direct APIs~~ Decided: direct APIs (section 10).
4. Should aims-core also serve the website's DJ Dashboard push, or does `aims-push` stay a daemon?
5. How do Debian apps that are not tiles show up in Ask AIMS, if at all?
