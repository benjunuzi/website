# Ben's Arcade page counts

The site keeps seven small weekday counters per page in the Realtime Database
under the Firebase project it already uses. There is no server component, no
heartbeat and no event log.

## Database shape

Everything lives below:

```text
artifacts/games-d836d/public/data/analytics/pageCounts/v1
```

Each page has at most seven children, numbered from Monday (`0`) to Sunday
(`6`):

```text
L2dhbWVzL25lb24tZmxhcHB5
  0: { date: "2026-12-28", views: 41, visits: 34, plays: 22 }
  1: { date: "2026-12-29", views: 52, visits: 45, plays: 30 }
  ...
```

The page key is the path encoded as base64url. It has no padding and uses `-`
and `_`, which are safe Realtime Database key characters. The dashboard can
decode it with `atob`; `pathForKey` in `analytics-tracker.js` shows the exact
conversion.

A slot is overwritten in place when the same weekday returns next week. For
example, the first Monday visit next week replaces the old Monday object. A
page therefore uses at most seven records even if it is never cleaned up.
`date` identifies stale slots that have not yet been replaced: a dashboard
should only include dates between the current week's Monday and Sunday.

Days change at midnight UTC so all visitors contribute to the same buckets.

## What the numbers mean

| Counter | Increment |
| --- | --- |
| `views` | Every page view. Reloading counts again. |
| `visits` | At most once per page in a tab session. This is the closest low-storage count to “people browsing”, though someone using several tabs, browsers or devices counts more than once. |
| `plays` | On game pages, at most once per tab session after a pointer or keyboard interaction outside the shared game controls and form fields. Opening a game without interacting does not count. |
| `makers` | On the Game Lab page, at most once per tab session after a deliberate edit/test interaction or a successful creation. |
| `created` | A successful Game Lab creation. The same page session reports this once. |

Only fields that have a value are stored. A browsing page normally has only
`date`, `views` and `visits`; game pages add `plays`; the Game Lab adds
`makers` and possibly `created`. Because there is no list of visitor IDs,
these are counts of views, tab-session visits and actions, not exact unique
people. The counters are also client-written and can be manipulated by
someone with the site's public Firebase configuration; they are appropriate
for lightweight traffic trends, not billing or security decisions.

## Dashboard access

The static admin page is at `/analytics/` (`analytics/index.html`). Its
password is the `ADMIN_PASSWORD` constant in `analytics/dashboard.js`; an
unlock lasts only for the current browser tab. This is a client-side access
screen because the password and the Firebase query both ship to the browser.
It does not make the underlying counter data private.

Read the `v1` node with the Firebase web SDK and decode each page key. For
the live Monday-to-Sunday view, calculate the current week's seven dates in
UTC and ignore a slot whose `date` is not one of them. Summing the valid
weekday values gives the weekly total for a page. To get all games played,
select page paths beginning `/games/` and sum `plays`; to get browsing, use
the other public page paths and sum `visits`.

The tracker uses anonymous Firebase Authentication, which is already enabled
for the forum and practice games. The Realtime Database rules must allow an
authenticated client to read and write this subtree. No rules file is stored
in this website repository, so add the equivalent of this below the existing
`artifacts/games-d836d/public/data` rules without replacing rules used by
the forum or practice games:

```json
{
  "analytics": {
    "pageCounts": {
      "v1": {
        ".read": "auth != null",
        ".write": "auth != null"
      }
    }
  }
}
```

The tracker signs in anonymously, runs an atomic transaction and silently
ignores failures. Localhost, loopback addresses and pages opened from disk
are never counted. Set `window.BEN_ANALYTICS_DISABLED = true` before loading
the tracker to suppress it on any other preview deployment.

## Existing pages and API

The homepage, forum, Game Lab, practice player and game pages already load
`analytics-tracker.js` and configure it. Future pages only need:

```html
<script src="/analytics-tracker.js"></script>
```

They will be counted automatically as browsing pages. Games can optionally
call `window.BenAnalytics.markPlaying()` from their actual start action for a
more precise play signal. The other available calls are
`configure({ activity, path, title })`, `markMaking()` and
`recordGameCreated()`.
