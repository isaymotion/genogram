# Genogram: handoff (updated 2026-12-17 16:05: Apple rejected 1.8.1 (2.3.10, Google Play mention); 1.8.2 fixes it, build 7 uploaded to TestFlight; next: her TestFlight test, then resubmit)

## 1. Project and audience
- Family genogram maker for psychiatry residents and nurses, now sold as a phone app (App Store and Google Play, free). Owner: Ma. Isabella P. Navarro, MD (GitHub `isaymotion`). She does not code: explain plainly, one step at a time, short replies (often on her phone).
- Repo `isaymotion/genogram` (public). Branches:
  - `main` = **landing page only** (since 2026-11-25, `c991881`, PR #2): `index.html`, `privacy.html` (store privacy URL https://isaymotion.github.io/genogram/privacy.html), `sw.js` that retires the old offline web app (visitors with saved genograms get a button that downloads them as an app backup), `fonts/`, `icons/`. GitHub Pages publishes it.
  - `store` = **the app** (root: `index.html css js data fonts icons sw.js`) + `native/` (Capacitor 8 wrapper) + `.github/workflows/{android,ios,ios-listing}.yml`. HEAD 1.8.2 + iOS certificate cleanup (2026-12-17). **Never merge `main` into `store`** (it would delete the app).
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
python3 $T/t_app.py "$PWD" /tmp/geno-out # errors []
git -C ../genogram show e244a08:js/genogram-engine.js > /tmp/old-engine.js   # or the last release
node $T/regress.js /tmp/old-engine.js js/genogram-engine.js         # IDENTICAL
node $T/regress_random.js /tmp/old-engine.js js/genogram-engine.js  # different: 0 of 300
python3 ../genogram-dt/tools/sync_engine.py $P --check              # In step
python3 <isaymotion-app-design skill>/scripts/check_design.py .     # PASS
python3 <skill>/scripts/check_sw.py $P                              # PASS
cd native && npm ci && node build-web.js android && node build-web.js ios && python3 -I ../../genogram-dt/tools/tests/t_native.py "$PWD/www"   # 11 of 11
# screenshots: python3 -I ../genogram-dt/tools/store/shots.py <store checkout> /tmp/shots
# CI: gh run list --repo isaymotion/genogram --limit 10 ; gh run view <id> --log   (artifacts cannot be downloaded here)
# PsychInterview's own tests: worktree of its dev-tools, bash tools/tests/run_all.sh <app>
```
All of the above in one go: `bash ../genogram-dt/tools/tests/run_all.sh genogram-store` (from the parent folder: `cd .. && bash genogram-dt/tools/tests/run_all.sh genogram-store`).
Release helpers: `tools/release/` on this branch (`tl_add.py`, `psych_apply.py`, README).

## 6. Status (2026-12-17)
| Item | State |
|---|---|
| App features 1.0 to 1.8.1 | done (see `data/changelog.js` on `store`) |
| PsychInterview genogram in step | yes (checked on v50) |
| Landing page on `main`, web app retired | done 2026-11-25 |
| Icons (option C), splash, listing text, screenshots, privacy page | done |
| Apple Developer account | active since 2026-11-24 |
| iOS cloud build + TestFlight upload | working; build 7 (1.8.2) uploaded 2026-12-17 |
| App Store listing upload | working (name set by her in App Store Connect) |
| Google Play account, upload key, Play upload | working; signed draft in closed testing 2026-11-26 |
| Save PDF / picture / Share / Face ID in the phone app | fixed 2026-11-26 |
| Her test on a real iPhone/iPad (TestFlight), incl. “Move people” | unknown: ask |
| Play closed test running (12+ testers opted in, 14 days) | unknown: ask (start date decides the earliest public release) |
| App Store submission / review | 1.8.1 (build 5) submitted 2026-11-26, REJECTED 2026-12-17 (2.3.10: Google Play named in What's new). Fixed in 1.8.2: change the version number in App Store Connect to 1.8.2, attach build 7, reply to App Review, resubmit |
| Play draft | 1.8.2 drafts in closed testing 2026-12-17 (two runs; roll out the newest) |
| Play listing, data safety, content rating, production access | unknown: ask |
| Her Tagalog review | not done as far as known |

## 7. Next steps
1. **First message to her (she asked to be reminded of exactly this):** "Once build 7 appears in TestFlight, can you install it on your iPhone and iPad and try Save PDF, Save picture, Share file, unlocking with Face ID, and Move people? Tell me if any of them don't work, or if you haven't been able to use TestFlight yet." She asked to be walked through TestFlight step by step: (a) App Store Connect > Genogram: Family Map > TestFlight: build 7 (1.8.2) shows "Ready to Submit"/"Missing Compliance" → answer export compliance (no encryption beyond Apple's: "None of the algorithms mentioned above"); (b) Internal Testing > + group (e.g. "Me") > add herself (her Apple Account email) > add build 7; (c) on iPhone/iPad install the TestFlight app from the App Store, open the email invite or TestFlight > Genogram > Install; (d) test: open a sample family > Save PDF and Save picture (share sheet opens) > Share file > About > turn on passcode lock > close and reopen, Face ID prompt > Move people (drag a person sideways). Fix what she reports on `store` (fix = 1.8.3).
1b. Then resubmit to Apple: App Store Connect > Distribution > the rejected version: change version number 1.8.1 → 1.8.2, Build section: remove build 5, add build 7, Save; reply to App Review (draft: "Thank you. Version 1.8.2 (build 7) removes every mention of other platforms from the app, including the What's New page."), then Add for Review / Resubmit.
2. Ask whether the Play closed-test draft was rolled out and testers joined, and on what date (12 must stay opted in 14 days in a row before she can apply for production).
3. Then walk her through, one step at a time: App Store details if missing (version 1.8.2 > build 7, App Privacy “Data Not Collected”, age rating, review notes from `listing.md`, Submit); Play: listing text and graphics from `native/store/`, Data safety “no data collected”, content rating, target audience 18+, then “Apply for production” after the 14 days.
4. If the Tagalog is still unreviewed at submission, say so and offer English-first.
5. Next app version if she asks for a feature: Genogram 1.9.0 (or 1.8.3 for a fix); PsychInterview v51 (only for drawing changes).
- Ideas not built: sexual orientation marks, moving people up or down, in-laws beyond a sibling's partner, Tagalog on the chart, Tagalog search, linking from her other apps.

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
- Apple reviews the What's new page: never name a store or platform in app text (see rule in section 2).
- iOS SDK warning: from April 2027 uploads need the iOS 27 SDK; `ios.yml` picks the newest Xcode on the runner, check the runner image then.
- `make_couple_chart.js` now loads the engine from the current folder (run tests from the `store` checkout).
- Apple enrollment: the “unknown error” came from a US-store Apple Account; moving it to the Philippines store fixed it.

## 9. Files to re-attach
None. Everything is in the two repos and this branch. Older detail (1.0-1.7 history, earlier store steps) is in this file's git history on `dev-tools`.
