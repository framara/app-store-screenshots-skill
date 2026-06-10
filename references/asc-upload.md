# Uploading to App Store Connect (and resubmitting for review)

## Locale mapping: app languages → ASC locales

ASC versions can have ~39 localizations; an app usually translates ~10.
Stage an upload tree whose children are **ASC locale codes**, mapping each
app-language screenshot set to every ASC locale it should serve, with English
covering all store-only locales:

| App set | ASC locales served |
|---|---|
| en | en-US, en-GB, en-AU, en-CA **+ every store-only locale** (ar-SA, ca, cs, da, el, fi, he, hi, hr, hu, id, ms, nl-NL, no, pl, ro, ru, sk, sv, th, tr, uk, vi) |
| es | es-ES, es-MX |
| fr | fr-FR, fr-CA |
| pt-BR | pt-BR, pt-PT |
| de / it / ja / ko / zh-Hans / zh-Hant | 1:1 |

Get the authoritative locale list first:
`asc localizations list --version <VERSION_ID> --output json`.

Stage with hardlinks (instant, no disk cost):
```python
os.link(f"v2/{app_loc}/{dev}/{f}", f".upload/{asc_loc}/{dev}/{f}")
```

## Upload (fan-out mode)

```bash
asc screenshots upload --app $APP_ID --version-id $VERSION_ID \
  --path .upload --device-type IPHONE_67 --replace
asc screenshots upload --app $APP_ID --version-id $VERSION_ID \
  --path .upload --device-type IPAD_PRO_3GEN_129 --replace
```

- `--replace` deletes the set's existing screenshots first (clean swap).
- Use the display types the listing ALREADY uses (see sizes-and-devices.md).
- Screenshots are only editable when the version is editable — a version in
  WAITING_FOR_REVIEW must have its review submission canceled first.

## ⚠️ The fan-out abort gotcha (cost us ~20 locales silently)

**On the first asset delivery failure, the CLI abandons ALL remaining locales
in the list — and still exits 0**, writing only a failure artifact for the one
file. `--resume <artifact>` completes only THAT locale, not the rest.

So verification is mandatory, not optional:

```python
for locale, loc_id in localizations:           # all ~39
    sets = asc_screenshots_list(loc_id)
    for display_type in (IPHONE, IPAD):
        assert count == N_SHOTS
        assert filenames == sorted(filenames) and filenames[0] == "01-...png"
        assert all(assetDeliveryState == "COMPLETE")
```

Re-run only the gap locales (stage a second tree with just those). Repeat
verify → fix until all green. Transient `VALIDATION_JOB_FAILED` deliveries
usually succeed on retry; an "ordering" failure after a resume means the
re-uploaded file was appended out of order — re-`--replace` that single set
(`--version-localization <loc_id> --path .upload/<loc>/<dev>`).

## Review submission rebuild (when a submission was already pending)

The order that works:

```bash
# 1. SAVE the pending submission's items before canceling
asc review submissions-items-ids --id $OLD_SUB --output json
#    ids are base64("sub|typecode|itemUUID"); typecodes:
#    6=appStoreVersions 9=achievementVersions 11=challengeVersions 12=leaderboardVersions

# 2. cancel → version becomes editable (DEVELOPER_REJECTED)
asc review submissions-update --id $OLD_SUB --canceled=true

# 3. new build + screenshots while editable
asc xcode version bump --type build       # keep marketing version
xcodebuild clean archive ... && xcodebuild -exportArchive ...
asc builds upload --app $APP_ID --ipa $IPA          # wait for VALID
# (replace screenshots now — see above)

# 4. rebuild the submission
asc versions attach-build --version-id $VID --build $BUILD_ID
asc review submissions-create --app $APP_ID --platform IOS
asc review items-add --submission $NEW_SUB --item-type gameCenterAchievementVersions --item-id <uuid>   # × each saved item
# the appStoreVersions item is REJECTED while screenshot assets are still
# processing ("screenshot ... still in progress") — add it LAST, after the
# per-locale verification passes:
asc review items-add --submission $NEW_SUB --item-type appStoreVersions --item-id $VID

# 5. audit count matches the canceled submission, then submit
asc review submissions-items-ids --id $NEW_SUB
asc review submissions-submit --id $NEW_SUB --confirm
asc review status --app $APP_ID        # expect WAITING_FOR_REVIEW
```

Game Center note: an app's FIRST leaderboard/achievement/challenge versions
can only ship riding an app version in the same submission — never drop them
when rebuilding (an app's first GC content must ride an app version).

## Archive hygiene after upload

Keep the `.xcarchive` (dSYMs for crash symbolication): move it to
`~/Library/Developer/Xcode/Archives/<date>/App X.Y.Z (build).xcarchive` so the
Organizer tracks it. The IPA export dir and DerivedData can be deleted.
