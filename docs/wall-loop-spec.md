# AIMS Wall — The Loop (attract mode)

Spec rev 1. Add-on to the AIMS Wall living spec. Target: AIMS-OS, Python/Tk, Debian 13 box, 1080p TV.

## Goal

When the monitor goes idle, the wall runs as the screensaver and loops:

1. The full tile wall (overview).
2. One tile at a time grows to fill the screen (slide).
3. Back to the wall. Next tile.

Real events jump the queue. Any input wakes the desktop, straight into the tile on screen.

Not a slideshow. A slide is a glance, three numbers at most, readable from across the room.

## States

```
WALL  --(wall_hold elapsed)-->  SWEEP_OUT  -->  GROW  -->  SLIDE
SLIDE --(slide_hold elapsed)--> SHRINK     -->  SWEEP_IN -->  WALL
any state --(input)--> WAKE
any state --(interrupt)--> queue; handled at next WALL or SLIDE boundary
```

- Never cut a slide short for an interrupt unless priority is `urgent`.
- WAKE opens the active tile's full window on the desktop. If in WALL, wake to desktop only.

## Timing (defaults, all in config)

| Setting | Default |
|---|---|
| wall_hold | 20 s |
| slide_hold | 10 s |
| interrupt_slide_hold | 12 s |
| sweep | 600 ms |
| grow / shrink | 400 ms |
| per-tile cooldown after an interrupt slide | 90 s |
| max interrupt slides per loop | 2 |

The cooldown stops one busy tile from hogging the screen.

## Transitions

- **Sweep:** KITT-style red bar, left to right, across the whole canvas. Red only.
- **Grow:** the tile's rectangle animates from its wall position to full screen, then the full view renders. In Tk, animate a plain rectangle on the Canvas with `after()` steps, then draw the slide. Do not try to scale live content.
- Shrink is the reverse.
- No transition may block the Tk main loop. Use `root.after`, never `sleep`.

## Playlist config

`~/aims/config/wall_loop.toml` (read with stdlib `tomllib`, Python 3.11+).

```toml
[loop]
wall_hold = 20
slide_hold = 10
interrupt_slide_hold = 12
cooldown = 90
max_interrupts_per_loop = 2

[[slide]]
tile = "on_air"
order = 1
include = true

[[slide]]
tile = "queue"
order = 2
include = true
hold = 12

[[slide]]
tile = "tally"
order = 3
include = true

[[slide]]
tile = "reach"
order = 4
include = true

[[slide]]
tile = "shop"
order = 5
include = true

[[slide]]
tile = "growth"
order = 6
include = true
```

Order is loop order. `hold` overrides `slide_hold` for that tile. Missing tile in the file means it is not in the loop.

## Tile contract

Every tile provides two views and optional interrupt rules.

```python
class Tile:
    id: str                 # "on_air", "queue", ...
    label: str
    sensitivity: str        # "public" | "internal" | "private"
    poll_s: int             # how often data refreshes
    stale_after_s: int      # default 2 * poll_s

    def compact(self, canvas, rect, data): ...   # wall view
    def full(self, canvas, rect, data): ...      # slide view, 3 numbers max
    def interrupt(self, prev, now):              # return None or Interrupt
        return None

class Interrupt:
    tile: str
    reason: str             # shown small on the slide: "New request"
    priority: str           # "normal" | "urgent"
```

Data comes from the local AIMS store (the pollers already write it). Tiles never call external APIs directly and never read credentials.

## Slide content (v1)

Three numbers at most each. Text sized for 1080p TV, readable at 3 m.

| Tile | Slide shows |
|---|---|
| on_air | Show name, DJ, time left |
| queue | Count waiting, next 3 requests, next free break slot |
| tally | Requests today, Visitors this month, Listener sessions (midnight to midnight HST) |
| reach | Listeners now, peak today, countries listening now, top device |
| shop | Orders this week (counts only, no money) |
| growth | Last post, next post, queue count |

Revenue and finance figures never appear in any slide.

## Interrupts

| Tile | Trigger | Priority |
|---|---|---|
| queue | New request arrives | normal |
| reach | New all-time listener high | normal |
| reach | Listener milestone crossed | normal |
| growth | A post just went out | normal |
| (system) | Securenet or history poller stale > 10 min | urgent |

An interrupt queues its tile as the next slide. `urgent` may cut the current slide after its minimum hold of 4 s.

Respect cooldown and `max_interrupts_per_loop`. Excess interrupts drop to the next loop and are not stacked.

## Privacy rules

- `private` tiles (Finance, client tiles) are never in the loop. Finance is a hard rule: no setting overrides it.
- Client slides are opt-in per client, `include = true` plus `sensitivity = "internal"`, and only while a setting `show_client_slides = true` is on.
- A locked session shows `public` tiles only.
- Do not show a masked full-screen slide. If a tile is excluded, skip it.

## Stale data

- Each tile reports `as_of`. If now − as_of > `stale_after_s`, the slide shows the number dim with "No update since HH:MM".
- If the data is older than 1 hour, skip the slide.
- Never show an old number as current.

## Screensaver integration

- Register the wall as the only xscreensaver program, or run it from a user systemd unit triggered by the idle timer (`xidlehook` or equivalent). Pick one and note it in the build log.
- Hide the cursor while running.
- Any key press or mouse movement beyond 5 px triggers WAKE.
- On WAKE from a slide, open that tile's full window on the desktop.
- Use dark palette and slow drift on static elements to limit burn-in.

## Look

- Theme is a system setting (Appearance): red or blue. Both use dark greys and blacks with one accent color. Every slide reads colors from the active theme tokens and never hard-codes a color. Red: base #d91f26, accent #ff4a3d, hero #8f1a1a, ground #0a0a0b. Blue: base #0b3d91, accent #3aa0ff, hero #0b3d91, ground #050b14.
- No lens or eye icon on the wall. The AIMS-OS mark with its rotating ring sits in the wall footer and the desktop menu bar and Dock.
- Opened tiles use the NeXTSTEP 3.3 look on the desktop. Slides are flat Metro-style, not NeXT chrome.
- Client slides show one business per slide with its metrics, in the active theme, with the same header, progress dots and layout as every other slide.
- Scale everything from a single factor so the wall fits a 1920x1080 TV and the 1280x757 test window.

## Acceptance

1. Wall holds 20 s, then one tile grows, holds 10 s, and returns.
2. Loop order follows the config file.
3. A new request makes the queue slide appear within one boundary and respects cooldown.
4. Finance never appears, in any state, with any setting.
5. A stopped poller gives a "No update since" slide, then a skipped slide after 1 hour.
6. Mouse movement wakes the desktop within 500 ms; from a slide, the tile's window opens.
7. No transition freezes the Tk main loop.
8. Runs 24 hours with no memory growth beyond 50 MB.

## Open questions

- Idle timeout before the loop starts.
- Whether the wall pauses the loop while a show-critical alert is active.
- Whether client slides need a separate password-gated mode for guests in the room.
- Client slide data source: read from the client store or from the shared local API.
