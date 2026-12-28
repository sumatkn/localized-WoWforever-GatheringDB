# Restricted GUIDs in unit tooltips

LocalizedGatheringDB 0.1.0, WoW Forever 1.60.1 build 71619, interface 16001.

A tooltip can supply a restricted `data.guid` directly. The previous string type check let it reach `guid:match` in `npcID`. Reject restricted values before parsing. A public unit token or mouseover GUID can still supply the creature ID through the existing guarded `UnitGUID` path. No changes to data, import behavior or `LocalizedGatheringDBSettings` are required.

## Evidence

The December 28 troubleshooting session found 2,502 LocalizedGatheringDB errors and 95 separate Glimpse_Gathering errors in the earlier log. After applying both local fixes, the combined session recorded zero Lua errors over about 67 minutes. This did not isolate the two fixes or establish that all taint was resolved. The separate Glimpse_Gathering issue involved checking a restricted value after a string comparison in `Core/Data/DataNames.lua`. This project does not patch that dependency.

The [tooltip handler](https://github.com/Gethe/wow-ui-source/blob/2b3f09328bec9bc7ccc08aa3a15090d0307d86ac/Interface/AddOns/Blizzard_SharedXMLGame/Tooltip/TooltipDataHandler.lua) and generated [unit](https://github.com/Gethe/wow-ui-source/blob/2b3f09328bec9bc7ccc08aa3a15090d0307d86ac/Interface/AddOns/Blizzard_APIDocumentationGenerated/UnitDocumentation.lua) and [tooltip](https://github.com/Gethe/wow-ui-source/blob/2b3f09328bec9bc7ccc08aa3a15090d0307d86ac/Interface/AddOns/Blizzard_APIDocumentationGenerated/TooltipInfoDocumentation.lua) API files match the [71037 baseline](https://github.com/Gethe/wow-ui-source/tree/734f065329cff4992835b01a84f210a297db91b6/Interface/AddOns). The local error and successful retest are the evidence for this guard.

## Regression check

Run `lua5.1 tests/tooltip_guid.lua` from the repository root. The test uses synthetic records and a string-like sentinel that fails on method access. It exercises the registered callback, public fallbacks, missing and malformed input, and clients without the secret API.

Only a live client can verify actual restrictions. After installation, check that a known skinnable creature still shows materials and attribution, then check the error log after hovering units in restricted situations. Do not infer import compatibility from this tooltip test.
