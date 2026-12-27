# Ben's Arcade launch kit

The goal is simple: put a playable game in front of someone within ten seconds, then make it easy for them to share it.

## The pitch

**One line:** 60+ free browser games. No download, no sign-in, just play.

**Short version:** Ben's Arcade has quick sports and arcade games you can finish on a break. Start with Golden Goal, a 60-second street football match, or try today's three-game Daily Arcade Run.

**Best first games to promote**

- Golden Goal: instantly understandable football, a strong 10-second video clip.
- Guess the Game: a daily habit and an easy "Can you get today's?" social post.
- Turbo Soccer and Pong Arena: fast, competitive matches with obvious rematch appeal.
- Music Studio and Starlash: visually distinctive clips for short-form video.

Always link to the specific game first, with `https://benarcade.com/` in the post or bio. People are more likely to click "play this football game" than "visit my website."

## Week 1: get the first real players

1. **Text ten people who like games.** Ask each person to try one specific game and reply with their score. This gives immediate traffic, feedback, and a reason for them to tell someone else.
2. **Post one public launch message.** Use your own social account and include a link or the strongest gameplay clip. Do not mass-message people or post the same text in many communities.
3. **Publish three short videos.** Keep each under 20 seconds: hook, gameplay, invitation. Post the same clip to TikTok, YouTube Shorts, and Instagram Reels.
4. **Make Guess the Game a daily habit.** Share the daily puzzle link each day with a simple prompt such as "Today's cover is tricky. Reply with your score."
5. **Ask for specific feedback.** "Can you score in Golden Goal?" gets more replies than "Please check out my website."
6. **Check analytics after 48 hours.** Find which game and which channel produced the most `game_page_view` and `game_click` events, then make two more posts about that game.

## Ready-to-post messages

### Text or group chat

> I made a free browser arcade with 60+ quick games. No app, download, or sign-in. Try this 60-second football game and tell me if you can score: https://benarcade.com/games/golden-goal/

### Public launch post

> I built Ben's Arcade: 60+ free quick-play browser games with no download or sign-in.
>
> Start with Golden Goal, a 60-second street football match: https://benarcade.com/games/golden-goal/
>
> There is also a new three-game Daily Arcade Run and a daily Guess the Game puzzle. I would love to know which game gets your highest score.

### Community post

> I made a free browser arcade for quick breaks. It has 60+ small sports, arcade, action, music, and puzzle games. Everything runs in the browser without an account or install.
>
> I am looking for honest feedback on the first-minute experience. This 60-second football game is the best place to start: https://benarcade.com/games/golden-goal/
>
> Which game loads or controls worst on your phone?

Use this only where self-promotion is allowed, read the community rules first, and answer comments as a real person. One good thread is better than ten ignored posts.

### Guess the Game daily post

> Today's Guess the Game cover is up. You reveal the picture one piece at a time, so guessing early protects your score. Can you beat my streak? https://benarcade.com/games/guess-the-game/

### Score challenge

> I got [score] on [game]. Beat it: [specific game URL]. Free in your browser, no sign-up.

## Short-video scripts

### Golden Goal: the last-second winner

- **0–2 seconds:** Show a near-goal or shot with the text "Can you score before the timer hits zero?"
- **2–10 seconds:** Show a goal, a tackle, and the score changing. Keep the action full-screen.
- **10–15 seconds:** Show the result screen and say "One minute. Free in your browser."
- **Caption:** "A full football match in 60 seconds. Link in bio. No download."

### Guess the Game: the obvious clue that wasn't

- **0–2 seconds:** Show only a tiny part of a cover: "This is all you get at first."
- **2–12 seconds:** Reveal clues as guesses appear, leaving the final title unseen.
- **12–18 seconds:** Reveal the title. "Today's puzzle is live. How many clues do you need?"

### Pong Arena: rally

- **0–2 seconds:** Start during a fast rally.
- **2–12 seconds:** Show one long point and the moment it ends.
- **12–16 seconds:** "First to seven. Free in your browser."

Film vertically, use game audio when it helps, and put the clearest instruction in the first two seconds. Post the individual game link with tracking so each platform can be measured.

## Links and tracking

Use campaign parameters when posting outside the site:

```text
https://benarcade.com/games/golden-goal/?utm_source=tiktok&utm_medium=social&utm_campaign=launch
https://benarcade.com/games/guess-the-game/?utm_source=instagram&utm_medium=social&utm_campaign=daily-puzzle
https://benarcade.com/games/pong-arena/?utm_source=youtube&utm_medium=social&utm_campaign=shorts
```

Change `utm_source` for each platform. Keep the same campaign name for one launch so results can be grouped.

## What to measure

The site already sends events to Google Analytics 4:

| Event | What it means |
| --- | --- |
| `game_page_view` | Someone opened a playable game page |
| `game_click` | Someone chose a game from the arcade |
| `daily_run_game_click` | Someone followed the Daily Arcade Run |
| `daily_run_complete` | Someone played all three daily picks |
| `favorite_add` | Someone saved a game to return to |
| `share_game` | Someone shared a specific game |
| `share_site` | Someone shared the homepage |

Check GA4 Realtime after each post. After 48 hours, compare Acquisition reports by session source and landing page. Double down on the channel and game that produce `game_page_view` and return visits, not just homepage clicks.

## Search engine setup

1. Add `https://benarcade.com/` as a Domain property in Google Search Console.
2. Verify it with the DNS TXT record in Cloudflare, then submit `https://benarcade.com/sitemap.xml`.
3. Add and verify the site in Bing Webmaster Tools and submit the same sitemap.
4. Use URL Inspection for the homepage, Guess the Game, and Golden Goal, then request indexing.
5. In Cloudflare DNS, add a proxied `CNAME` named `www` pointing to `benjunuzi.github.io` so `www.benarcade.com` also reaches the site.

## Weekly rhythm after launch

- Three short videos featuring one game each.
- One genuinely useful community post or feedback request.
- One daily-puzzle check-in.
- One improvement chosen from player feedback or the slowest-loading popular game.

Do not spend money on ads until at least a few dozen players have arrived organically and the analytics show which game keeps people playing longest.
