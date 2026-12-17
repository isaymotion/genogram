# Genogram: handoff (updated 2026-12-17 23:00: 1.8.2 Waiting for Apple review; **1.9.1** on `store` `34553be` (baseline re-run 2026-12-17 20:00: all clean); Google Play rejected 2026-12-17 (health apps need an ORGANIZATION account); **DTI business name REGISTERED 2026-12-17 22:36: ISAYMOTION SOFTWARE DEVELOPMENT SERVICES**; NEXT: certificate download, then D-U-N-S (section 7 step 4d, Step 2)). Private details (review code, DTI reference code, business address) are only in the claude.ai Project copy.

## 1. Project and audience
- Family genogram maker for psychiatry residents and nurses, now sold as a phone app (App Store and Google Play). **Price: PAID (one-time) on the App Store** (she confirmed 2026-12-17; the review notes say so). **Google Play (decided 2026-12-17): FREE app + one-time in-app purchase “Genogram Plus”**, so closed testers need not buy anything. iOS stays paid upfront with everything unlocked; Plus exists only in the Android build. Owner: Ma. Isabella P. Navarro, MD (GitHub `isaymotion`). She does not code: explain plainly, one step at a time, short replies (often on her phone).
- Repo `isaymotion/genogram` (public). Branches:
  - `main` = **landing page only** (since 2026-11-25, `c991881`, PR #2): `index.html`, `privacy.html` (store privacy URL https://isaymotion.github.io/genogram/privacy.html), `sw.js` that retires the old offline web app (visitors with saved genograms get a button that downloads them as an app backup), `fonts/`, `icons/`. GitHub Pages publishes it.
  - `store` = **the app** (root: `index.html css js data fonts icons sw.js`) + `native/` (Capacitor 8 wrapper) + `.github/workflows/{android,ios,ios-listing}.yml`. HEAD 1.9.1 (`34553be`, 2026-12-17): review code for Plus (1.9.0 `b4fafa0` = Genogram Plus). **Never merge `main` into `store`** (it would delete the app).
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
- **Review code (1.9.1, Android only):** Google's reviewers cannot pay, and Play's Sign in details form demands full access to paid content. Plus screen > “Have a code?” > code box > Use code (Enter works). `GenoNative.redeemCode(text)` in `native/js/native.js`: uppercases, strips non-alphanumerics, drops a leading GENO, PBKDF2-SHA256 (200 000 iterations, salt in the file) of the 12 characters must match `RC.hash`; then Preferences key `geno-review` = '1' and Plus stays on for that device even though the store says not bought. **The code itself is NOT in any repo** (both are public): it is only in the claude.ai Project copy of this handoff and in Play Console > App content > Sign in details. To change it: new random 12 chars (alphabet without 0/O/1/I/L), new salt + hash in `RC`, new release, update Sign in details. Test `t_191.py` (10 of 10; set `GENO_REVIEW_CODE=<code>` or the right-code checks are skipped). iOS has no Plus and no code. Comment text in native.js must stay store-neutral (build-web ios check failed once on “Play Console”).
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
# t_191 (review code): GENO_REVIEW_CODE=<code from the private Project handoff> ; see run_all.sh   # 10 of 10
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
| App features 1.0 to 1.9.1 | done (see `data/changelog.js` on `store`); 1.9.0 = Genogram Plus on Android; 1.9.1 = review code |
| PsychInterview genogram in step | yes (checked on v50) |
| Landing page on `main`, web app retired | done 2026-11-25 |
| Icons (option C), splash, listing text, screenshots, privacy page | done |
| Apple Developer account | active since 2026-11-24 |
| iOS cloud build + TestFlight upload | working; build 7 (1.8.2) uploaded 2026-12-17 (the one under review); 1.9.0 build from the 17:00 run is for TestFlight only (iOS shows no change) |
| App Store listing upload | working (name set by her in App Store Connect) |
| Google Play account, upload key, Play upload | working; signed draft in closed testing 2026-11-26 |
| Save PDF / picture / Share / Face ID in the phone app | fixed 2026-11-26 |
| Her test on a real iPhone/iPad (TestFlight), incl. “Move people” | build 7 on iPad 2026-12-17: Save PDF, Save picture, Share file, passcode + Face/Touch ID, Move people all OK. iPhone not tried (same build) |
| Play closed test running (12+ testers opted in, 14 days) | Group genogram-testers@googlegroups.com made 2026-12-17; 4 invited; testers tab set and saved; release 1.9.1 sent for review 2026-12-17 18:49; 14-day clock not started |
| Play payout bank | added by her 2026-12-17 (watch for a test deposit) |
| App Store submission / review | 1.8.1 (build 5) rejected 2026-12-17 (2.3.10). **1.8.2 (build 7) resubmitted 2026-12-17 16:43, Waiting for Review**; reply sent to App Review; release set to automatic after approval. First version, so App Store Connect has no “What's New” field |
| Play closed test release | **1.9.1 (11014) submitted for review 2026-12-17 18:49** with everything else (15 changes). Release notes: “First test version of Genogram for Android: free core features, plus the one-time Genogram Plus upgrade.” |
| iOS 1.9.0 / 1.9.1 builds | TestFlight only (iOS looks the same; NOT for the Apple review of 1.8.2). 1.9.1 iOS run 50033727436 queued 18:40 |
| Play listing, data safety, content rating, production access | ALL setup DONE 2026-12-17 (listing, financial, health, privacy policy, ads No, government No, category, sign-in details with review code, content rating Everyone / Brazil 14+ / IARC “All Other App Types”, target audience 18+ only (minor-restriction box left off), data safety no data collected or shared, advertising ID No) and sent for review 18:49; production access after the 14-day test. Play price must be **Free**. Payments profile + product `genogram_plus` (USD 8.99) + license testing done 2026-12-17; payout bank added 2026-12-17; 15% fee enrollment still open. `listing.md` has the Play-only GENOGRAM PLUS paragraph |
| Organization account for Play (step 4d) | Step 1 DTI DONE 2026-12-17 (REGISTERED, ISAYMOTION SOFTWARE DEVELOPMENT SERVICES, National). Certificate PDF download not yet confirmed. Step 2 D-U-N-S not started |
| Privacy page on `main` (Plus paragraph) | published 2026-12-17 (`b98c67e`, her OK): section “Genogram Plus (Android app)”, effective 17 December 2026 |
| Her Tagalog review | not done as far as known |

## 7. Next steps (one question at a time, plain words; she is often on her phone)
1. DONE 2026-12-17: payments profile (merchant account) created, legal name MA. ISABELLA PAMINTUAN NAVARRO. Public business info: name Isabella Navarro, business name isaymotion, support isaymotion@gmail.com, statement name isaymotionAPP, address of her choosing. Account group created (isaymotion only, primary, no other accounts). **Still open:** the 15% service fee “Review and enroll” banner had not appeared yet (profile minutes old): ask her to check Associated developer accounts (bottom of page) on a later day and accept; without it Google takes 30%. Payout bank: added 2026-12-17 (step 3b).
2. DONE 2026-12-17: one-time product `genogram_plus`, name “Genogram Plus”, description “Unlocks every relative and symbol, all couple kinds and relationship lines, Move people, household outline, notes, Save PDF, Share file and clean pictures. One payment, yours for good.”, tax “Digital app sales”, purchase option `buy` (Buy, **Backwards compatible**, digital content, single quantity), **USD 8.99** for all regions (174), **Active**. App pricing stays Free.
3. DONE 2026-12-17: License testing: email list “Isay emails” (isabellanavarroMD@, isaymotion@, isaynavi@, maisabellanavarro@ gmail.com), ticked, RESPOND_NORMALLY, saved. Her Android device: **Redmi Pad (9.7)**, signed in as isaymotion@gmail.com.
3b. DONE 2026-12-17 18:00 (she added it herself). Path that works: developer account icon (top bar, ID-card icon, NOT the Google account picture) > Manage isaymotion > **Play apps settings** (expand) > Payments profile. Still open: Google may send a small test deposit (she enters the amount when asked); ask on a later day if the 15% “Review and enroll” banner has appeared (Associated developer accounts, bottom of Payments profile).
4. DONE 2026-12-17 18:49: everything submitted for review (Publishing overview, “Submit 15 changes for review”; managed publishing OFF, so it goes live to testers by itself once approved).
   - Google Group **genogram-testers@googlegroups.com** (https://groups.google.com/g/genogram-testers): anyone can join; 4 Gmail friends invited (pending). Viber invite given earlier; Facebook/Instagram text in `tools/store/tester-post.md`.
   - Testers tab: Google Groups = that group, feedback isaymotion@gmail.com, saved. “Join on web” link appears only after approval (expected https://play.google.com/apps/testing/com.isaymotion.genogram).
   - Sign in details (new Play wording: payments count as restricted, so **Yes** + instructions + the “full access incl. paid content” box ticked, which needed the review code): name “No sign-in needed”, username/password empty, instructions (459 chars, limit 500) explain About > See Genogram Plus > “Have a code?” > code > Use code, samples show all Plus features, lock optional (About > Privacy).
   - Content rating: All Other App Types; No to all, digital purchases Yes, random items No → ESRB Everyone, Brazil 14+ (in-app purchases).
   - Target audience must wait for Sign in details (Play blocks it otherwise).
   - Advertising ID declaration = No (checked: 1.9.1 permissions are INTERNET, USE_BIOMETRIC, USE_FINGERPRINT, BILLING, ACCESS_NETWORK_STATE, the dynamic receiver one; no AD_ID).
   - Warning “no deobfuscation file” on 11014: harmless (no R8).
   - **REJECTED ~19:50 (email “Action Required”, App Status Rejected):** Play Console Requirements, Developer Account. Cause: our Health declaration (Medical > Healthcare services and management) + category Medical; since 31 Aug 2024 new accounts offering health/medical apps must register as an Organization. Changes were not published; everything stays in Play Console.
   - Options given to her: (1) organization account (business registration, e.g. DTI sole proprietorship online, then free D-U-N-S number, then change account type / transfer the app), (2) re-declare as not a health app (NOT recommended: the app records psychiatric disorders and substance use for clinical work, misrepresentation risks suspension of the whole account), (3) appeal (unlikely). **She chose (1) on 2026-12-17 19:52.**
4d. IN PROGRESS: organization account. Status 2026-12-17 19:55: she decided to go ahead (personal/employment notes are in the private Project copy only). Public on Google Play for org accounts: org name, D-U-N-S, address, phone, website (choose an address she is fine making public).
   - **STEP 1 DONE 2026-12-17 22:36: DTI status REGISTERED.** Business name **ISAYMOTION SOFTWARE DEVELOPMENT SERVICES**, sole proprietorship, scope National, PHP 2,030 paid. PSIC: Information and communication > Computer programming, consultancy and related activities > Computer programming activities > descriptor SOFTWARE DEVELOPMENT SERVICES. Business address in Parañaque WITHOUT house number (exact text in the Project copy; use it exactly for D-U-N-S and Google). Still to do: download certificate PDF; BIR registration within 30 days.
   - **Step 2 (CURRENT):** D-U-N-S, see below.
   - Step 1 (done): DTI BNRS (bnrs.dti.gov.ph): register/log in > New Registration > Sole Proprietorship > business name = dominant + descriptor, e.g. `ISAYMOTION` + `SOFTWARE DEVELOPMENT SERVICES` or `APP DEVELOPMENT` > check availability. Fee by scope: barangay 200, city/municipality 500, regional 1000, national 2000, + 30 documentary stamp; pay online; certificate by email; valid 5 years. Waiting for her chosen name.
   - Step 2: D-U-N-S from Dun & Bradstreet (free; beware paid middlemen) with the exact DTI name and address.
   - Step 3: Play Console > Developer account > About you (account owner) > Change account type > Organization: new organization payments profile with D-U-N-S (personal payments profile cannot be reused; may need to redo merchant/payout bank); apps stay on the same account (no transfer). One-way change.
   - Step 4: Publishing overview > send the same changes again.
   - Original plan: Steps to guide one at a time: business name registration (DTI BNRS online, sole proprietorship, business name e.g. “isaymotion”), D-U-N-S number for that business (free; Google links to the D&B lookup/request page), then in Play Console either change the account type to Organization (if offered for her account) or create a new Organization developer account and transfer the app (Help Center: transfer apps). The organization's legal name/address must match D-U-N-S exactly. Then re-submit the same changes (Publishing overview). Re-check if Play Integrity / payments profile / genogram_plus product need redoing after a transfer.
   - Old NEXT, after approval: ask whether Google approved (email / Publishing overview). Then Closed testing > Testers > copy “Join on web” link; she sends the Viber/Facebook posts; record the date 12+ testers are opted in (14 days in a row, aim 15-20).
5. Ask her to try Plus on her Redmi Pad once the test is live: locks show “Plus”, Unlock opens Google Play's payment sheet (license tester, so no real charge), Restore works after reinstall; also try the review code on a second install if she wants. Fix anything on `store` (1.9.1).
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
- Play's Sign in details now treats in-app purchases as restricted access and will not save without ticking “full access … including premium or paid content”: hence the review code. The “Any other information” box takes 500 characters max.
- Play's Releases / Countries / Testers tabs sit at the top of Closed testing > Manage track; on a phone she may need to scroll up to see them.
- `.plus-sheet__code{display:flex}` overrode `[hidden]`; keep the `[hidden]{display:none}` rule next to any flex class that is toggled with `hidden`.
- `gh` needs `add_repo` (push) for isaymotion/genogram first, or it returns 403.

## 9. Files to re-attach
None. Not kept anywhere: the one-off patch scripts of 1.9.0 (already applied and committed). Everything is in the two repos and this branch. Older detail (1.0-1.7 history, earlier store steps) is in this file's git history on `dev-tools`.
