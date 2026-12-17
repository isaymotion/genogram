# Genogram: handoff (updated 2026-12-17 18:25: 1.8.2 Waiting for Apple review; 1.9.0 (Android free + Plus) on `store` `b4fafa0` (no app change this session); payout bank ADDED; Google Group made; Play “Finish setting up your app” in progress: done = financial features, health, store listing (text + icon + feature graphic + 6 phone + 6 tablet shots), countries (all); she was doing the 6 quick tasks (section 7 step 4a); NEXT: confirm those, then content rating, target audience, data safety, then fix testers + rename/send the draft (step 4c))

## 1. Project and audience
- Family genogram maker for psychiatry residents and nurses, now sold as a phone app (App Store and Google Play). **Price: PAID (one-time) on the App Store** (she confirmed 2026-12-17; the review notes say so). **Google Play (decided 2026-12-17): FREE app + one-time in-app purchase “Genogram Plus”**, so closed testers need not buy anything. iOS stays paid upfront with everything unlocked; Plus exists only in the Android build. Owner: Ma. Isabella P. Navarro, MD (GitHub `isaymotion`). She does not code: explain plainly, one step at a time, short replies (often on her phone).
- Repo `isaymotion/genogram` (public). Branches:
  - `main` = **landing page only** (since 2026-11-25, `c991881`, PR #2): `index.html`, `privacy.html` (store privacy URL https://isaymotion.github.io/genogram/privacy.html), `sw.js` that retires the old offline web app (visitors with saved genograms get a button that downloads them as an app backup), `fonts/`, `icons/`. GitHub Pages publishes it.
  - `store` = **the app** (root: `index.html css js data fonts icons sw.js`) + `native/` (Capacitor 8 wrapper) + `.github/workflows/{android,ios,ios-listing}.yml`. HEAD 1.9.0 (`b4fafa0`, 2026-12-17): Genogram Plus. **Never merge `main` into `store`** (it would delete the app).
  - `dev-tools` = this file and the test tools; never published.
  - Old feature branches (`ios-cloud-build`, `ios-listing`, `listing-keep-name`, `claude/play-upload`, `fix-save`, `landing-page`) are merged; ignore them.
- Sister app: PsychInterview, `isaymotion/case-psychinterview` (main `8beee9d`, v50, 2026-12-17). It carries the same genogram drawing code (still in step).

## 2. Fixed rules
- **Parallel development (her standing instruction):** every genogram drawing change goes to BOTH apps in the same release. Edit the shared block only in `js/genogram-engine.js` on `store`, never in PsychInterview.
- **Every push to `store` that touches app files uploads a new build to TestFlight and to Google Play closed testing (draft).** Run all tests before pushing. Pushing straight to `store` works; the other chat used PRs (#1-#6).
- Attribution, exact: `App created by Isabella Navarro, MD. Latest version <Month YYYY>. isaymotion@gmail.com`.
- Storage prefix `g:v1:`, cache prefix `genogram-`. Never change them.
- No accounts, servers, tracking or outside requests (fonts bundled).
- Design follows the `isaymotion-app-design` skill; `check_design.py` must pass.
- Sample families are invented (Reyes, Santos, Dela Cruz, Villanueva, Lim). Never a real family in a repo.
- She prefers subagents for simpler work; design, clinical content and final review stay with the main session.
- Tagalog is a draft until she reviews it; the chart itself stays English.
- Existing genograms must draw exactly the same (`regress.js`).
- **Store wording rule (her standing instruction, all her apps):** the iOS build must never mention Google Play / Android; the Android build must never mention Apple, App Store, iOS, iPhone, iPad, Face ID, Touch ID. In-app text stays neutral ("phone app", "face or fingerprint"). `native/build-web.js ios|android` removes Apple web tags (apple-* meta, apple-touch-icon, `-apple-system`) and FAILS the build on banned words in `www` (skips Capacitor's own `js/capacitor.js`). Store listings: the Play description uses its own passcode line (see `listing.md`).
- **Free vs Plus split (her decision 2026-12-17, Android only):** Free = patient, parents, siblings, partner, children, grandparents; sex, age, deceased, psychiatric disorder, substance use, lives with patient; couple lines married/separated/divorced; relationship lines close/distant/conflictual/cut off; automatic layout; Save picture with a small “Made with Genogram” line. Plus = all other relatives (great-grandparents, aunts/uncles, cousins, in-laws, pets, others), all other symbols (twins, adopted/foster, pregnancy/losses, gender identity, medical illness, year born/died), all couple kinds, all relationship lines (incl. enmeshed, hostile, abuse, neglect, caregiver: she was told abuse/neglect are in Plus and may move them to Free), Move people, household outline, notes under the chart, Save PDF, Share file, clean pictures. ALWAYS free: passcode + face/fingerprint lock, backup/restore, Tagalog, guide. Locked items stay visible with a lock; samples show everything; files from Plus users open and draw fully, only editing locked parts is blocked. Drawing engine unchanged (PsychInterview unaffected).
- **How Plus is built (1.9.0):** `native/build-web.js android` adds `window.GENO_FREEMIUM = true` to `www/index.html`; iOS and the website never set it, so everything stays open there and no Plus text is shown (changelog entries carry `only: 'freemium' | 'full'`; the Plus privacy row has a 3rd element `'plus'`). `js/app.js` “Genogram Plus” block: `FREE_ROLES` / `FREE_COUPLE` / `FREE_LINKS`, `plusOn()`, `plusOpts()` (marks locked `<option>`s “· Plus”, the selected one never), `lockAttr()` / `lockRO()` (`data-plus` buttons / read-only fields), a capture click listener that opens `showPlus()`, `markCanvas()` (the “Made with Genogram” strip under free pictures), About card `plusCard()`. `native/js/native.js` part 4: plugin `@capgo/native-purchases` 8.11.2 (Play Billing on the phone, no server), product ID **`genogram_plus`** (in-app, one-time), `GenoNative.plus / plusPrice / buyPlus() / restorePlus()`, cache key `geno-plus` in Preferences, store re-checked 1.5 s after start (refund turns Plus off), event `genoplus`. `capacitor.config.json` `ios.includePlugins` leaves the purchase plugin out of the iOS app. Test: `t_190.py <android www> <ios www>` (33 of 33, in `run_all.sh`).
- App ID `com.isaymotion.genogram` on both stores (permanent). Seller: her legal name, Ma. Isabella Pamintuan Navarro (Apple individual account, Philippines).

## 3. Architecture and data
- `js/genogram-engine.js`: layout and SVG (`window.Geno`); shared code between `BEGIN shared block` / `END shared block` (same marks in PsychInterview's `index.html`). Drawing pieces only `line`, `poly`, `shape` (rect, ellipse, diamond), `text` (PsychInterview's slide export understands only those).
- `js/app.js` (ES5): home, `#/chart/<id>` (Family), `/lines`, `/view`, `#/symbols`, `#/guide`, `#/about`, `#/privacy`. Tagalog: `data/content-tl.js` (`tx()`, `txf()`, `txh()`), shell strings `t('key')` in `data/strings.js`.
- Saved data `g:v1:charts` = `{order:[ids], byId:{id: chart}}`. Chart fields: `title, ptName, ptAge, ptSex, ptOcc, ptCond, ptFill, ptSubst, ptBond, ptDead, ptBorn, ptDied, ptMed, ptGid, parentsRel, ptRel, byAge, showTitle, initials, household, notes, pos, family[], links[{a,b,type}]`. Member: `{id, name, rel, age, sex, status, occ, cond, count, of, relStatus, psych, subst, withPt, twin, bond, preg, born, died, med, gid}`. Example member: `{id:'m1', name:'Ramon', rel:'Father', age:62, sex:'M', psych:'Alcohol use disorder'}`.
- Couple kinds: `G.FAM_COUPLE` (27), `FAM_COUPLE_GROUPS` (25 offered), `FAM_COUPLE_KIND[name] = {c, dash, house, mark}`. A new line pattern must be added in `genoDash()`, PsychInterview `slides.js` (prstDash/custDash) and `pdf.js` (`dashOf`).
- Relationship lines: `FAM_LINKS` (13 kinds). Move people sideways: chart `pos`. Household outline: chart `household`.
- Share file `{app:'genogram', kind:'chart', format:1, chart}` as `*.genogram.json`; backups as before. Passcode lock: PBKDF2 hash `g:v1:lock` (screen lock, not encryption).
- **Phone app (`native/`):** `build-web.js` copies the app into `native/www`, bundles Capacitor's runtime `js/capacitor.js` (fix of 2026-11-26: without it Save PDF / Save picture / Share file / Face ID did nothing) and `js/native.js`, which mirrors `g:v1:` storage into Capacitor Preferences, provides `window.GenoNative = {bio, save(data,name), bioCheck(reason)}` and then loads the app scripts. `app.js` uses `GenoNative` only when present; `PRIVACY_APP` and `backup.textApp` give phone wording when `window.Capacitor`.
- Icons: “option C” (genogram symbols on teal, 2026-11-25): `icons/icon-source.png` (1024) and `icons/icon-glyph.png`; `native/make-assets.py` makes every icon, splash and the Play feature graphic (background `#165F66`).
- Store text: `native/store/listing.md` (all fields), `native/store/fastlane/metadata/` (uploaded by `ios-listing.yml`; no `name.txt` because “Genogram” is taken on the App Store, so the name is whatever she set in App Store Connect). Screenshots `native/store/screenshots/{iphone-6.9,ipad-13,android-phone}/1..6.png`, `play-icon-512.png`, `play-feature-1024x500.png`.
- Workflows on `store`: `android.yml` (build, checks app ID / API 36 / bundled files; signs with the upload key and sends the .aab to Play track `alpha` = closed testing as a **draft**; versionCode = 11000 + run number), `ios.yml` (Mac runner, automatic signing via API key, uploads to App Store Connect / TestFlight; build number = run number; build 7 = 1.8.2 uploaded 2026-12-17. `native/ci/clean_dev_certs.py` deletes "Apple Development: Created via API" certificates before and after each run, because every fresh Mac made a new one and Apple's limit was hit on 2026-12-17; approved by her), `ios-listing.yml` (listing text + screenshots, no build). Secrets set in the repo: `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`, `APPLE_TEAM_ID`, `ANDROID_KEYSTORE_B64`, `ANDROID_KEYSTORE_PASSWORD`, `PLAY_SERVICE_ACCOUNT_JSON`. Xcode on her Mac is no longer needed.

## 4. Recipe for one release
1. Restore tools, run the baseline (section 5) on a fresh `store` checkout.
2. Make the change on `store`. If the shared block changes: `python3 <dev-tools>/tools/sync_engine.py ../case-psychinterview` from the `store` checkout, then add new fields to BOTH forms (Genogram `memberEditor` in `js/app.js`; PsychInterview `familyHTML` in `index.html` plus its family table export/import).
3. New text: `tx()` + Tagalog in `data/content-tl.js`; `check_tagalog.js` 0 missing.
4. Version: `data/app-meta.js` `version`, `sw.js` `VERSION`, top entry in `data/changelog.js`, `versionName` in `native/android/app/build.gradle`, `MARKETING_VERSION` (2 places) in `native/ios/App/App.xcodeproj/project.pbxproj`. Build numbers are automatic. Update `README.md`.
5. PsychInterview (only for drawing changes): its `sw.js` `CACHE` + 1 (now v50 → v51), top `CHANGELOG` entry in `index.html`. Its chat pushes often: apply on a fresh `origin/main` just before pushing.
6. Run every test, push both. Then tell her: new TestFlight build in about 15 minutes; on Play, roll out the draft (Play Console > Test and release > Closed testing).
7. Update this file on `dev-tools` and in the claude.ai Project (`claude/handoff.md`).

## 5. Commands
```
git clone https://github.com/isaymotion/genogram && git clone https://github.com/isaymotion/case-psychinterview
cd genogram && git fetch origin +store:refs/remotes/origin/store +dev-tools:refs/remotes/origin/dev-tools
git worktree add ../genogram-store origin/store && git worktree add ../genogram-dt origin/dev-tools
cd ../genogram-store; T=../genogram-dt/tools/tests; P=../case-psychinterview; export GENO_QA=/tmp/geno-qa
python3 -I $T/t_features.py "$PWD"       # 34 of 35 (known wrong check: "undo disabled at first")
python3 -I $T/t_psych.py $P              # 9 of 9; run AFTER t_features
python3 -I $T/t_tagalog.py "$PWD"        # 24 of 24
node $T/check_tagalog.js "$PWD"          # missing: 0, unused keys: 0
python3 -I $T/t_couples.py "$PWD" $P     # 14 of 14
python3 -I $T/t_samples.py "$PWD"        # 6 of 6
python3 -I $T/t_150.py "$PWD" $P         # 10 of 10
python3 -I $T/t_160.py "$PWD" $P         # 16 of 16
python3 -I $T/t_170.py "$PWD" $P         # 13 of 13
python3 -I $T/t_181.py "$PWD"            # 8 of 8
# t_190 (Genogram Plus) needs the android and ios www folders: see run_all.sh   # 33 of 33
python3 $T/t_app.py "$PWD" /tmp/geno-out # errors []
git -C ../genogram show e244a08:js/genogram-engine.js > /tmp/old-engine.js   # or the last release
node $T/regress.js /tmp/old-engine.js js/genogram-engine.js         # IDENTICAL
node $T/regress_random.js /tmp/old-engine.js js/genogram-engine.js  # different: 0 of 300
python3 ../genogram-dt/tools/sync_engine.py $P --check              # In step
python3 <isaymotion-app-design skill>/scripts/check_design.py .     # PASS
python3 <skill>/scripts/check_sw.py $P                              # PASS
cd native && npm ci && node build-web.js android && node build-web.js ios && python3 -I ../../genogram-dt/tools/tests/t_native.py "$PWD/www"   # 11 of 11
# screenshots: python3 -I ../genogram-dt/tools/store/shots.py <store checkout> /tmp/shots
# Plus screenshots (free Android app): python3 -I ../genogram-dt/tools/store/plus_shots.py <android www copy> <out folder>
# CI: gh run list --repo isaymotion/genogram --limit 10 ; gh run view <id> --log   (artifacts cannot be downloaded here)
# PsychInterview's own tests: worktree of its dev-tools, bash tools/tests/run_all.sh <app>
```
All of the above in one go: `bash ../genogram-dt/tools/tests/run_all.sh genogram-store` (from the parent folder: `cd .. && bash genogram-dt/tools/tests/run_all.sh genogram-store`).
Release helpers: `tools/release/` on this branch (`tl_add.py`, `psych_apply.py`, README).

## 6. Status (2026-12-17)
| Item | State |
|---|---|
| App features 1.0 to 1.9.0 | done (see `data/changelog.js` on `store`); 1.9.0 = Genogram Plus on Android |
| PsychInterview genogram in step | yes (checked on v50) |
| Landing page on `main`, web app retired | done 2026-11-25 |
| Icons (option C), splash, listing text, screenshots, privacy page | done |
| Apple Developer account | active since 2026-11-24 |
| iOS cloud build + TestFlight upload | working; build 7 (1.8.2) uploaded 2026-12-17 (the one under review); 1.9.0 build from the 17:00 run is for TestFlight only (iOS shows no change) |
| App Store listing upload | working (name set by her in App Store Connect) |
| Google Play account, upload key, Play upload | working; signed draft in closed testing 2026-11-26 |
| Save PDF / picture / Share / Face ID in the phone app | fixed 2026-11-26 |
| Her test on a real iPhone/iPad (TestFlight), incl. “Move people” | build 7 on iPad 2026-12-17: Save PDF, Save picture, Share file, passcode + Face/Touch ID, Move people all OK. iPhone not tried (same build) |
| Play closed test running (12+ testers opted in, 14 days) | Group genogram-testers@googlegroups.com made 2026-12-17; 4 invited; testers tab to re-check; draft not yet sent for review (Dashboard setup in progress, step 4); 14-day clock not started |
| Play payout bank | added by her 2026-12-17 (watch for a test deposit) |
| App Store submission / review | 1.8.1 (build 5) rejected 2026-12-17 (2.3.10). **1.8.2 (build 7) resubmitted 2026-12-17 16:43, Waiting for Review**; reply sent to App Review; release set to automatic after approval. First version, so App Store Connect has no “What's New” field |
| Play draft | 1.9.0 draft (free + Plus) uploaded 2026-12-17 17:00 (Android build succeeded): roll out the NEWEST draft only |
| iOS 1.9.0 build | queued on GitHub at 17:15 (TestFlight only; iOS looks the same; NOT for the review) |
| Play listing, data safety, content rating, production access | listing DONE 2026-12-17; financial + health DONE; content rating, target audience, data safety, and the 6 quick tasks: see step 4. Play price must be **Free**. Payments profile + product `genogram_plus` (USD 8.99) + license testing done 2026-12-17; payout bank added 2026-12-17; 15% fee enrollment still open. `listing.md` has the Play-only GENOGRAM PLUS paragraph |
| Privacy page on `main` (Plus paragraph) | published 2026-12-17 (`b98c67e`, her OK): section “Genogram Plus (Android app)”, effective 17 December 2026 |
| Her Tagalog review | not done as far as known |

## 7. Next steps (one question at a time, plain words; she is often on her phone)
1. DONE 2026-12-17: payments profile (merchant account) created, legal name MA. ISABELLA PAMINTUAN NAVARRO. Public business info: name Isabella Navarro, business name isaymotion, support isaymotion@gmail.com, statement name isaymotionAPP, address of her choosing. Account group created (isaymotion only, primary, no other accounts). **Still open:** the 15% service fee “Review and enroll” banner had not appeared yet (profile minutes old): ask her to check Associated developer accounts (bottom of page) on a later day and accept; without it Google takes 30%. Payout bank: added 2026-12-17 (step 3b).
2. DONE 2026-12-17: one-time product `genogram_plus`, name “Genogram Plus”, description “Unlocks every relative and symbol, all couple kinds and relationship lines, Move people, household outline, notes, Save PDF, Share file and clean pictures. One payment, yours for good.”, tax “Digital app sales”, purchase option `buy` (Buy, **Backwards compatible**, digital content, single quantity), **USD 8.99** for all regions (174), **Active**. App pricing stays Free.
3. DONE 2026-12-17: License testing: email list “Isay emails” (isabellanavarroMD@, isaymotion@, isaynavi@, maisabellanavarro@ gmail.com), ticked, RESPOND_NORMALLY, saved. Her Android device: **Redmi Pad (9.7)**, signed in as isaymotion@gmail.com.
3b. DONE 2026-12-17 18:00 (she added it herself). Path that works: developer account icon (top bar, ID-card icon, NOT the Google account picture) > Manage isaymotion > **Play apps settings** (expand) > Payments profile. Still open: Google may send a small test deposit (she enters the amount when asked); ask on a later day if the 15% “Review and enroll” banner has appeared (Associated developer accounts, bottom of Payments profile).
4. IN PROGRESS 2026-12-17. Google Group **genogram-testers@googlegroups.com** (https://groups.google.com/g/genogram-testers) created (anyone can join, members visible to owners only); she invited 4 Gmail friends (pending until they accept). Viber invite (“Hi friends!”, group link + opt-in link https://play.google.com/apps/testing/com.isaymotion.genogram, which works only after Google approves the release) given in chat; Facebook/Instagram text in `tools/store/tester-post.md`.
   - **Play draft facts:** the closed-testing track is “Closed testing - Alpha”. The draft is still NAMED **1.8.1** but CI (run 50015686816, 2026-12-17 09:02 UTC) put **versionCode 11013 = 1.9.0** into it: rename it to 1.9.0 in Edit release. Path: Genogram > rocket icon (Test and release) > Testing > Closed testing > Manage track. Its checklist showed **“Select testers” NOT ticked** although she said she added the group: re-check the Testers tab (Google Groups, genogram-testers@googlegroups.com, Save; feedback email isaymotion@gmail.com; copy “Join on web” link).
   - Send-for-review errors seen 18:12 and their state: countries DONE (all countries); financial features DONE (“doesn't provide any”); health declaration DONE (Medical > Healthcare services and management); full description DONE (store listing, see below); “complete the Dashboard steps” = 4a/4b.
   - Store listing DONE (saved as draft): name “Genogram: Family Map”, short + full description from `listing.md` (Play version: fingerprint/face line + GENOGRAM PLUS block), icon, feature graphic, 6 phone shots, and the same 6 **tablet** shots (1600x2560, `tools/store/android-tablet/` on dev-tools, made with `shots.py` set `android-tablet-10`) in both 7-inch and 10-inch slots (she uses the Redmi Pad).
   - **4a (she was doing these at handoff, answers given):** privacy policy URL; Sign in details = all functionality available without restrictions; Ads = No; Government apps = No; category App / Medical, email isaymotion@gmail.com, website https://isaymotion.github.io/genogram/; price Free. Ask her whether all 6 are ticked.
   - **4b (next):** Content rating (IARC; email isaymotion@gmail.com, category “All other app types”/reference-utility, No to everything; purchases: yes, in-app purchases if asked) → Everyone. Target audience: 18 and over only; not designed for children. Data safety: no data collected or shared (purchases handled by Google Play; the app makes no network requests; data on device only).
   - **4c:** Dashboard all ticked → Closed testing > Manage track > Edit release (rename 1.9.0) > Next > Save > Send for review / Start rollout. Then Testers tab opt-in link; tell her friends can use step 2 of the Viber message after approval (hours to 1-2 days). Record the 14-day start date once 12+ are opted in.
   - Original plan: groups.google.com > Create group, name “Genogram testers”, email e.g. genogram-testers@googlegroups.com, who can join: **anyone can ask / anyone on the web can join** (so Facebook/Instagram people join themselves), who can view members: owners only. Then add it under Test and release > Closed testing > Testers, roll out the NEWEST draft (1.9.0, from the 2026-12-17 17:00 run), copy the opt-in link. Her post (Facebook + Instagram) is in `tools/store/tester-post.md` on this branch: fill in the two links. 12+ testers must stay opted in 14 days in a row (aim 15-20); record the start date.
5. Ask her to try Plus on her own Android phone once the draft is live: locks show “Plus”, Unlock opens Google Play's payment sheet, Restore works after reinstall. Fix anything on `store` (1.9.1).
6. Ask whether Apple approved 1.8.2 (email). If rejected, fix on `store` (1.9.1 also works for iOS).
7. Rest of Play: whatever step 4 has not finished, then “Apply for production” after the 14 days.
8. Tagalog: the Plus strings are new drafts; her review is still pending.
- Ideas not built: sexual orientation marks, moving people up or down, Tagalog on the chart, Tagalog search, linking from her other apps; abuse/neglect lines may move to Free if she asks.

## 8. Pitfalls learned
- Other chats work on this repo too (the 25-26 November store work came from other sessions and did not update this file). Always `git fetch` all branches and read `git log origin/store` first.
- `main` no longer has the app: tests must run against a `store` checkout.
- `t_native.py` must stub `js/capacitor.js` (route) or the real runtime replaces the pretend phone (fixed 2026-12-17).
- `t_psych.py` picks the largest sample genogram: PsychInterview v48+ has several sample cases (fixed 2026-12-17).
- PsychInterview's own test set: its v49 (2026-12-15) broke several of its tests; its handoff on its `dev-tools` (2026-12-16) owns that. Not ours, but expect a crash line there.
- Shallow clones: fetch branches with explicit refspecs (`+refs/heads/X:refs/remotes/origin/X`) or `origin/X` stays stale.
- `add_repo` with push access to `case-psychinterview` was refused once by the session's safety check; read access (anonymous clone) suffices for tests. Ask her if a PsychInterview push is needed.
- WebFetch of her live site needed her approval; the Pages API is blocked by the proxy.
- GitHub Actions artifacts cannot be downloaded here: put checks inside workflows, read logs with `gh run view --log`.
- `rm -rf *` after `cd` is blocked: use `mktemp -d`.
- Tapping a symbol: `pzUp` finds the person from layout coordinates (SVG hit targets are covered).
- PsychInterview redraws 250 ms after a change: wait 600 ms in tests.
- Store screenshots: `shots.py` scrolls `#canvas` under the top bar on phones; Android shots are 1080x2160.
- Resubmitting after a rejection: change the version number and build on the version page, Save, reply under App Review, then version page > **Update Review**, then **Resubmit to App Review** on the submission page (greyed until Update Review).
- A purchase can only be tested on a real Android phone from the Play Store (closed test) with the product active; in tests here the plugin is mocked (t_190). If “Unlock” says the store cannot be reached, the product ID or the Play setup is the first suspect.
- Auto mode refuses a push to `main` (the public website) until she approves it in chat, and a combined `checkout -B` + push; push `store` alone with `git push origin HEAD:store` from the worktree.
- Apple reviews the What's new page: never name a store or platform in app text (see rule in section 2).
- iOS SDK warning: from April 2027 uploads need the iOS 27 SDK; `ios.yml` picks the newest Xcode on the runner, check the runner image then.
- `make_couple_chart.js` now loads the engine from the current folder (run tests from the `store` checkout).
- Apple enrollment: the “unknown error” came from a US-store Apple Account; moving it to the Philippines store fixed it.
- Play Console navigation (new UI): Payments profile = developer-account icon (ID card, top bar; NOT the Google account picture) > Manage isaymotion > expand **Play apps settings**. The shield icon is “Protected with Play”, NOT App content; use the **Dashboard** (grid icon) task list for policy declarations.
- CI uploads into the existing Play draft and keeps its old release name: rename the release before sending.
- `gh` needs `add_repo` (push) for isaymotion/genogram first, or it returns 403.

## 9. Files to re-attach
None. Not kept anywhere: the one-off patch scripts of 1.9.0 (already applied and committed). Everything is in the two repos and this branch. Older detail (1.0-1.7 history, earlier store steps) is in this file's git history on `dev-tools`.
