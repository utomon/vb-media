# Virtual Binder daily post, runbook

Scheduling runs on **Posterly** (poster.ly MCP, connector "Poster_ly"). Metricool is deprecated since Oct 31 2026: do not use it. Posts are created with a scheduled time and publish BY THEMSELVES. David reviews slides and caption in chat before any post is created; never publish without his go.

- **Phase 1 (scheduled, unattended, ~07:52 Jakarta):** pick today's format and game from the rotation, research it, write a brief into the repo, push, and finish with a short message that works as the push notification. Do NOT build slides or touch Posterly.
- **Phase 2 (interactive, when David writes "run today's post" and attaches an image, or says "no image"):** read the brief, build the slides, show slides + caption + accounts + time, wait for "go", then create the posts.

## Accounts and constants (Posterly)
Workspace f67d2c70-f375-4b22-877a-59087740bd02, timezone Asia/Jakarta. One post per account (account_id, not a list):
- Facebook page "Virtual Binder": 2266
- Instagram @virtualbinder.app: 2267
- TikTok "Virtual Binder on App Store": 2268
- X @virtual_binder: 2269
- Pinterest "Virtual Binder": 2270 (default board "TCG News & Release Dates", board_id 1148699517398033264, public)
- Post times: TWO posts a day. Post A at 10:00 Asia/Jakarta, Post B at 19:00 Asia/Jakarta. If a slot is missed (past 09:45 for A, past 18:45 for B when creating the post), do NOT drop it and do NOT stack posts: use the next free slot (A moves to 19:00 only if B is not already taking it, otherwise to 21:00; B moves to 21:00 or 12:00 next day) and say the new time. Keep posts at least 3 hours apart. If more than one slot is missed, ask David.
- App Store: https://apps.apple.com/app/id6798784324 (bios carry the link; captions say "link in bio").
- Slides 1080x1350 (4:5), JPEG output. Builder: `pipeline/vbslides.py`, see spec format at the bottom. Instagram rejects anything taller than 9:16.

## Card data API (Virtual Binder content API)
Evergreen formats (evolution lines, binder pages, rankings, Debut vs Now) take card names, images and prices from the Virtual Binder content API. Use it from the cloud environment "virtual binder content api prod" (daily task) or "Virtual Binder content (UAT)" (testing only), where CONTENT_API_TOKEN is set as a secret. Never print or commit the token. Read-only, 30 requests a minute (pace about 2.5 s apart, retry once on 429 or a connection reset).
- Base URL (default, prod): https://api.virtualbinder.app/internal/content. UAT (testing only): https://uat.virtualbinder.app/internal/content. Header: `Authorization: Bearer $CONTENT_API_TOKEN`.
- Endpoints (GET): `/cards?game=&q=&set=&number=&rarity=&illustrator=&language=&limit=&offset=`, `/cards/{id}`, `/top-by-price?game=&q=&language=&variant=&limit=`, `/sets?game=&language=`. Games: pokemon, mtg, yugioh, onepiece, digimon, lorcana, gundam, riftbound, unionarena. Languages: en, ja.
- Each card: id, game, language, name, english_name, set, collector_number, printed_total, rarity, variant, finishes, illustrator, image_url, prices.
- **Prices (these get published):** quote ONLY the `prices` entry with `is_default: true`. Say the source and `updated_at` date in the slide `note` and the caption. Never quote `price_type: "unknown"` (Yu-Gi-Oh! set prices, some are placeholders like $999.99). `condition` is always null. A default price may also appear a second time as a finish: do not count it twice.
  - USD market price: TCGplayer via TCGCSV (Pokémon, Yu-Gi-Oh!, English One Piece and Digimon, Lorcana, Gundam, Riftbound, Union Arena); Magic from Scryfall's TCGplayer feed.
  - Japanese One Piece and Digimon: Yuyu-tei shop ASKING price in JPY (`retail`, not a sold price). Quote yen, or say "shop price, about $X". `usd_amount` is our conversion when `usd_converted_from` is "JPY". Never mix shop prices and market prices in one ranking.
  - A ranking needs prices updated within 7 days. Anything older: leave it out or label the date on the slide.
  - Prod prices are fine to publish (Top 5 rankings included) under the rules above. UAT prices come from a test copy of the database: never publish them.
- **Images:** `image_url` is the stored original card-database image (hosts: cards.scryfall.io, assets.tcgdex.net, www.pokemon-card.com, images.ygoprodeck.com, tcgplayer-cdn.tcgplayer.com, product-images.tcgplayer.com, digimoncard.com, images.digimoncard.io, optcgapi.com, www.onepiece-cardgame.com, cards.lorcast.io). TCGdex URLs ending `low.png` are low resolution: use `high.png`. Lorcana images are AVIF (Pillow reads them). Download each image, open it, and check it is the right card and sharp enough at the slide size before building. Credit the source on the slide.
- **Known data problems (verify, do not trust blindly):** skip any card with no default price when the format needs one; only 9 placeholder cards (Yu-Gi-Oh!) are named "???" with no set and no price: skip any card with no set code or a "???" name, but Yu-Gi-Oh! itself is fine to use (an unfiltered search sorts by name, so "???" comes first: always filter with q, set or limit and check results). One Piece set codes are correct: a card's `id` keeps the code PRINTED on the card, while `set` is the product it was released in, so reprints and SP parallels sit in a later set (e.g. ST31-004 Luffy is an SP card in OP-17, and PRB-01/PRB-02 hold OP01 to OP09 reprints). In a post, quote the printed code (from the id) and name the set it came out in. One Piece names mix full-width and half-width characters (e.g. the D in Monkey D. Luffy): normalise when comparing. Magic prices on prod are about 1 day old (a week-old price was UAT's test copy), but keep the 7-day rule.
  - **Unusable image hosts (checked Dec 2026):** images.digimoncard.io is behind a Cloudflare challenge (downloads return an HTML page) and www.digimoncard.com is unreachable from the cloud environment, so Digimon cards cannot be used; skip Digimon for image-led formats. optcgapi.com One Piece images carry a baked-in "SAMPLE" watermark: do not publish them (use another game or text-only slides for One Piece). apps.apple.com is not reachable from the environment either, so app-feature copy comes from `launch_spec.json`.
  - `/top-by-price` requires the `q` parameter (422 otherwise): a Top 5 is "priciest <name/keyword> cards" (e.g. q=Charizard), and note it covers cards in our database, not every card ever printed. Yu-Gi-Oh! ids are the card passcode (image at images.ygoprodeck.com/images/cards/<passcode>.jpg).
  - Always open the downloaded images side by side before building (right card, no watermark, sharp enough).

## Daily rotation (default): 2 posts a day, format + game
Two posts every day: Post A (10:00) and Post B (19:00). Rule of thumb: if one is news, the other is an evergreen format, so the day never has two posts of the same kind. Each post has a FORMAT and a game. If the format cannot be done well (no verifiable facts, no usable image), fall back to a news story for that game, then to the app-feature post. Never repeat a format+topic pair from the last 14 days of `briefs/`, and never use the same story, card or character in A and B on the same day.

| Day | Post A (10:00) | Post B (19:00) |
|---|---|---|
| Mon | News: Pokémon | Binder page of the week (`pair`), any game |
| Tue | Evolution / transformation line ("swipe to evolve"): One Piece, Digimon, Yu-Gi-Oh!, MTG (rotate) | News: One Piece or Digimon |
| Wed | News: Magic: The Gathering | Top 5 ranking (`ranking`), any game |
| Thu | Binder page of the week (`pair`), any game, rotate | News: Yu-Gi-Oh! or Lorcana |
| Fri | Top 5 ranking or Debut vs Now (`pair`), any game | News: Pokémon |
| Sat | Story or meme: "card I regret buying" (David's own story, ask him) or "can't unsee" card-art memes | Evolution line or Debut vs Now, any game |
| Sun | App-feature post (no news, no image needed) | Binder page of the week or Debut vs Now, any game |

News posts keep the old game rotation logic (Riftbound, Union Arena, Gundam, Lorcana, Digimon when a slot has nothing usable). Posterly Starter has no post cap.

**X is the exception:** the plan allows 10 X posts a month (about 2 a week). Do NOT add X to every post. Pick the strongest post of the week for X (usually a news post) and leave X out of the rest. Call `get_x_posting_quota` first and ask David which post if unsure. Facebook, Instagram, TikTok and Pinterest get both posts every day.

### Two runs: daily news, weekly batch for everything else
- **Daily run (07:52 Jakarta): news posts only.** News is fresh, so it is researched, built and approved the same day. It covers today's news slot(s) from the table (Mon A, Tue B, Wed A, Thu B, Fri B). On days with no news slot, the daily run does nothing and sends no notification.
- **Weekly batch run (once a week, Friday): every non-news slot for the next 7 days.** Evergreen formats (binder pages, evolution lines, Top 5 rankings, Debut vs Now, regret/meme, app-feature) are planned, built and approved together, then scheduled on Posterly at their slots (A 10:00, B 19:00) through the week. The batch covers the 7 days starting the day after the batch day (Saturday to the following Friday), so no slot is covered twice. The batch day itself is covered by the previous batch. Friday news slots (B) still come from the daily run. Rotate games across the week so no game repeats in a format.
- **Batch rules:**
  - Same data and image rules as the daily run (Card data API section). Check `briefs/` for the last 14 days and for earlier slots in the same batch so nothing repeats.
  - Briefs are written to `briefs/YYYY-MM-DD-a.md` and `-b.md` for each slot's date, the same naming as the daily run.
  - **Prices go stale:** a ranking slide shows "Prices as of <date>, <source>". A Top 5 slot more than 4 days after the batch day is swapped for Debut vs Now (or built by the daily run that morning if David prefers). Never schedule a ranking with prices older than 7 days at its post time.
  - **Regret / meme Saturday slot:** needs David's own story or the meme images. Ask in the batch notification; if there is no answer, use "can't unsee" card-art from the API or swap the slot for Debut vs Now.
  - **Approval:** show the whole week in one go (post by post: slides, captions, platforms, date and time). David approves all, some, or gives edits. Schedule only what he approves. After scheduling, `get_post` every post and confirm non-empty captions and the right times.
  - X: only the one post chosen for X that week (about 2 a week in total counting news). Check `get_x_posting_quota` and ask David which.
  - Scheduled posts later in the week are not re-verified at post time, so keep claims evergreen (no "just released" or "this week") and keep the facts and prices in the posts dated.

### Format rules
- **Evolution / transformation:** one line per post (e.g. a Digimon digivolution line, a Yu-Gi-Oh! fusion chain, a character's card history). Slide 1 photocover, then one `pair` or `photo` slide per stage, last slide `cta`. Card order and names must be verified against the game's official card database.
- **Binder page of the week:** 2 to 3 `pair` slides of cards that connect for a REASON you can state (an ability that references the other card, same story, one per colour with a shared role, matching art). This is the app's home turf: the caption says it is a binder-page idea, says why the cards belong together, and points to Virtual Binder. See "Caption and slide copy".
- **Top 5 ranking:** every price needs a source and a date. Use sold data (eBay sold or a named price guide), never asking prices, put the source and date in the slide `note` and the caption. If prices cannot be verified in this run, switch to Debut vs Now. No prices from memory.
- **Debut vs Now:** first print next to latest print (or an artist's early vs recent work). Verify both with the official database.
- **Regret / meme formats:** Phase 1 only proposes the angle and asks David for his own story or the images; nothing is invented about David's purchases.
- **Images for evergreen formats:** use the Card data API above when the environment has it (image_url is the stored official card-database image). If the API or an image host is unreachable, fall back to listing the exact card names and the official URL for each image for David to download.

## Phase 1: brief (scheduled run)
1. Attach the repo with add_repo (owner utomon, repo vb-media, access push) and clone it into the session home directory if missing (use the path add_repo and register_repo_root accept, e.g. /home/user/vb-media or /home/claude/vb-media; one clone, generous timeout). No push access: stop and report that clearly.
2. The daily run covers NEWS slots only. Check today's row: prepare each news slot (A and/or B) that today has; if today has none, stop with no notification. Non-news slots are built by the weekly batch (see "Two runs"). Steps 2 to 4 once per news post. For a news day: search for TCG news for today's game from the last ~7 days (releases, product reveals, banlists, results, notable verified sales). Verify the key facts against at least two independent sources, preferring official ones. Facts only from what you verified in this run; paraphrase, never copy text.
3. Pick ONE story or ONE format idea. If nothing verifiable and useful, make it a Sunday-style app-feature brief instead. State the format at the top of the brief.
4. Write `briefs/YYYY-MM-DD-a.md` and `briefs/YYYY-MM-DD-b.md` (Jakarta date), each containing:
   - game, one-line story, the verified facts, and every source with URL;
   - what is uncertain or labeled "reported";
   - the proposed `spec.json` (4 to 6 slides) in a json code block. **Slide 1 is ALWAYS a clickbait `photocover`** (the official image full-bleed, image path left as `IMAGE`, big punchy headline: ONE white line + ONE gradient `accent` line, e.g. "Heroines Edition" / "Vol.2 · Oct 30"; max about 14 characters per line is safe). Do NOT open with a `hook` slide and do NOT use a separate `photo` slide for the same image. With "no image", fall back to a `hook` slide. Headlines must create curiosity or urgency (reveals live, banned, drops Oct 30) while staying factual;
   - the proposed caption (Instagram/Facebook/TikTok), a short X version, and a TikTok title, all written per "Caption and slide copy" (plain keyword-led hook, the reason to care, a question, clean close);
   - **Image to download:** the direct URL of the official page/press image that fits (publisher domain only), which slide it goes on, and the credit line.
5. Delete files in `briefs/` older than 14 days (`git rm`). Commit and push. Never put credentials in files or messages.
6. Final message (it becomes the phone notification): for each of the two posts, the game and format in one line. No long text.

## Phase 2: build and post (interactive)
1. Make sure the repo is attached (add_repo, push) and pulled; read today's `briefs/YYYY-MM-DD-a.md` and `-b.md` (or the latest, check by date, not mtime). Work through post A, then post B. Re-verify any fact that looks time-sensitive.
2. David's attached image goes on slide 1 as the `photocover` (use `focus`/`vfocus`/`zoom` so faces or the product are not cropped; `zoom` 1.2 with `vfocus` 0 hides text baked into the bottom of banners). Credit the publisher in the caption ("Source and image: <publisher>"). Never use a plain `hook` opener when an image exists. With "no image", use a `hook` opener and text-led slides. Small images are fine on the cover but check they are not too soft.
3. Build: `python3 -I pipeline/vbslides.py spec.json out/` (keep spec and out/ outside the repo). Open EVERY slide image and check text fit, overlaps, cropping and numbers against the brief. Fix and rebuild until clean. Send the slides to David.
4. Show David the full caption per platform, the accounts (X only on the post chosen for X) and the time of each post, and wait for his explicit "go" for each post (one "go" may cover both if he says so).
5. Upload the JPEGs to `p/<random16hex>/slide_N.jpg` in the repo, commit, push, confirm each raw.githubusercontent.com URL returns 200 image/jpeg.
6. Posterly `upload_media` with `url` = each raw URL (one call per slide, in order). Use the returned assets.poster.ly URLs as `media_urls`. Then `git rm` the `p/<id>/` folder, commit, push.
7. `validate_post` (dry run) for every account, then `create_post` with `confirm: true` for each (see below). Then `get_post` on each id and confirm the caption is NOT empty and status is scheduled.
8. After the scheduled time, `get_post` each id: all must be published. If one failed, fix and re-post that network only.
9. Report: the published links and anything to double check.

## Posterly rules (learned the hard way)
- The caption field is **`caption`**. `create_post`/`validate_post` silently accept `content` and create the post with an EMPTY caption. Always check with `get_post` after creating.
- One post per account_id. `scheduled_at` as ISO with offset, e.g. 2026-10-31T19:00:00+07:00.
- Instagram, Facebook: carousel of all slides, same caption. Never put a URL in captions; say "link in bio".
- TikTok: photo carousel of all slides as JPEG (it rejects PNG). `platform_settings`: `{"title": "<under 90 chars>", "media_type": "PHOTO", "post_mode": "auto", "privacy_level": "PUBLIC_TO_EVERYONE"}`. Use `SELF_ONLY` only for tests.
- X: max 4 images (drop the CTA slide), short caption, NO URLs (blocked). Starter allows 10 X posts a month (multi-image post = 1); call `get_x_posting_quota` first. David wants about 2 X posts a week: pick the strongest story days and ask him which if unsure.
- Pinterest: ONE pin with slide 1 only, caption as description, `platform_settings` `{"title": "...", "board_id": "..."}`. Two boards exist (`trigger_platform_helper` `pinterest.boards`, account 2270): "Binder Ideas" (1148699517398088424, the account default) for evergreen formats (binder pages, evolution, Top 5, Debut vs Now, can't-unsee, app-feature) and "TCG News & Release Dates" (1148699517398033264) for news posts. If boards ever list empty, the Pinterest account needs to be reconnected in Posterly.
- Staging media: copy the JPEGs to `p/<random16hex>/slide_N.jpg` in the repo on the working branch, push, confirm each `https://raw.githubusercontent.com/utomon/vb-media/<branch>/p/<id>/slide_N.jpg` returns 200 image/jpeg (repo is public), `upload_media` by URL, then `git rm -r p` and push. Uploading 36 slides in parallel batches of about 12 calls worked without rate limiting.
- Creating: `create_posts_batch` (max 25 per call, confirm true after David's go, per-item `idempotency_key`) works well: 12 to 13 posts per batch. Always `get_post` every id afterwards (caption, time, media count).
- Media must be copied into Posterly via `upload_media` (it stores its own copy; the repo copy is then deleted).
- Writes are rate limited (20 an hour on trial; check the plan). Batch carefully: 5 uploads + 5 validates + 5 creates is already 15.
- Trial limits: 25 posts total (each platform counts), trial ends Nov 7 2026. Paid: Starter $7 + Individual API & MCP $3 = $10 a month. David upgrades himself in Posterly billing; never try to charge or upgrade.
- Trial posts and X quota reset monthly; Pinterest and Threads are covered by the plan, Threads needs a higher tier.

## Housekeeping
- Uploaded slide folders are deleted right after Posterly copies them. Briefs older than 14 days are deleted. David's own images are never committed.
- Git history keeps old files (about 1 MB per post as JPEG). If the repo ever nears a few hundred MB, squash history.

## Caption and slide copy (read before writing any brief)
Goal: a first-time viewer who has never heard of the card, set or character must understand in two seconds why the post is worth their swipe. Captions that only label the cards ("Pikachu, then and now") feel robotic. Every post needs a reason to care, taken from facts verified in this run.
- **The reason to care (the story).** Find ONE verifiable hook per post and build the post around it: an ability or card text that links two cards (Anna's ability needs Elsa in play; Dark Magician Girl gains ATK per Dark Magician in the graveyard), a surprising number (HP doubled 40 to 80; three Blue-Eyes fuse into one Ultimate), a ranking surprise, or a visible contrast (same spell, very different art). Read it from the card text/image or the API. No lore, dates or claims from memory. If no hook can be verified, the post is not ready: pick other cards.
- **Line 1 is the hook, plain and keyword-led.** Name the game and the topic in the first ~80 to 100 characters (only the first 1 to 2 lines show before "more"), e.g. "Elsa and Anna on one Lorcana binder page, and why they belong together ❄️", "Which Charizard is worth the most? Here are the top 5 🔥". Put searchable words in it (card, character, game, "binder page", "top 5", "then vs now"). Never assume insider knowledge: no "the Base Set one", no mana colours as the headline ("Black and blue"), no shorthand only players know. If a twist needs the viewer to already know something, drop the twist.
- **Lines 2 to 4: the story, in short factual lines.** Explain the hook in plain words, one idea per line, line breaks between them. Name what the cards are (set, number, artist when useful). Paraphrase, never copy rules text.
- **Then one question** that invites a comment ("Which pair would you put on your page?"). Binder-page posts may add a save prompt ("Save this for your next binder page").
- **Close.** Soft app line: "Keep every pull organized and track what it's worth. Download Virtual Binder on the App Store (link in bio) and follow @virtualbinder.app" (App-feature posts: "Download Virtual Binder on the App Store (link in bio), it's free, and follow @virtualbinder.app"). Source credit line ("Card images: <source>. <Game> (c) <publisher>."). For price posts: "<Source> market prices as of <date>. Prices change daily." 4 to 6 hashtags. Under 1000 characters. No em dashes, no URLs ("link in bio").
- **Slides carry the same story.** Cover (slide 1) headline = the hook in a few words ("Blue-Eyes / 3 become 1", "Pikachu / 40 HP to 80", "Charizard / Top 5"); never a cryptic accent. Each `pair` slide: ONE headline line (a second line collides with the footer when `body` is used) that says what the pair shows ("Anna checks for Elsa", "Her card counts his", "Three become one") plus a one-line `body` (about 50 characters) with the reason. `detail` `big` is 4 to 5 characters max ("Eras", "Moon", "2x HP"). Names/labels in plain words (use "Grave and Frost", not mana colours).
- **App-feature posts:** no repeated phrasing across slides (hook, feature slides and CTA must each say something different). Use `hook` with `chips` for slide 1, then `phones` slides with two screenshots each (`hh` about 640). Copy only from `launch_spec.json`/the App Store listing.
- **Alternatives to test.** Compare carousels of 3 to 4 slides against longer ones only when there is verified material for each extra slide; do not pad. Track what gets saved and commented, and adjust.
- **Self-check before pushing a brief:** (1) could a stranger say why this post exists after reading line 1? (2) is every claim readable on a card or in the API? (3) does line 1 work without knowing the game's jargon? (4) is there a question and a clean close?

## Rules
- Facts only from sources verified in this run. Say "reported" for unconfirmed items. No prices, dates or card details from memory.
- Images: only ones David supplies or official publisher images he downloads; credit the publisher on the slide. Do not use individual card art from third-party sites.
- No lyrics, long quotes or article text. Paraphrase.
- Phase 1 (scheduled run) never creates or publishes a post. In phase 2, create posts only after David's explicit go in chat.
- Never put credentials in files or messages. Repo access comes from add_repo.

## Fallback post (no verified news, or Sunday)
App-feature post: slide 1 hook on one feature (page scan, depth-effect cards, stickers and covers, price tracking, describe-a-card search, every game on one shelf), 1 to 3 `point` slides, last slide `cta`. Features must be real, confirmed on https://apps.apple.com/us/app/virtual-binder/id6798784324.

## spec.json format
```
{"footer": "Source line shown at the bottom of each slide",
 "slides": [
  {"type":"photocover","kicker":"Magic · Star Trek","lines":["One white line"],"accent":"Gradient line","image":"/path/to/davids_image.png","swipe":"Swipe for details","focus":0.5,"vfocus":0.3},
  {"type":"hook","kicker":"One Piece · Release","lines":["Line one","Line two"],"big":"Big word","chips":[["Date","Label"],["Date","Label"]],"swipe":"Swipe for details"},
  {"type":"photo","kicker":"Magic · Reveal","lines":["Two","lines"],"image":"/path/to/davids_image.png","credit":"Wizards of the Coast","body":"One or two short lines"},
  {"type":"detail","kicker":"Coming Oct 23","big":"Oct 23","title":"Product name","rows":[["Label","Value"], ...up to 5]},
  {"type":"point","kicker":"Market","lines":["Two","lines"],"stat":["label","$value","up|down|flat"],"body":["short paragraph"]},
  {"type":"pair","kicker":"Pokémon · Pair #1","lines":["Display them","side by side"],"images":["/path/a.png","/path/b.png"],"labels":["Left tag","Right tag"],"names":["Card A","Card B"],"body":"One or two short lines","credit":"Publisher"},
  {"type":"ranking","kicker":"Top 5","lines":["Most wanted","X cards"],"rows":[["Name","Version","$123"], ...up to 5],"note":"Source and date of the prices"},
  {"type":"cta"}
 ]}
```
Limits: photocover `lines` max 2 but use 1 when `accent` is long (2 lines + accent overlaps the swipe text; always open the rendered slide), `accent` about 14 characters max, hook `lines` max 2, `chips` 2 to 3; photo `lines` max 2, `body` 2 short lines; detail `title` max 2 lines, `rows` max 5; pair `lines` max 2, `body` 1 to 2 short lines, `labels`/`names` about 18 characters each; ranking `rows` max 5, `note` one line. Missing or "PLACEHOLDER" images draw a dry-run frame.
