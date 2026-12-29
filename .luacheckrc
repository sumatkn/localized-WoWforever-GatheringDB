std = "lua51"
max_line_length = 150

files["LocalizedGatheringDB/Data.lua"] = {
    globals = {"LocalizedGatheringDBData"},
    max_line_length = false, -- Generated records can contain many zones.
}
files["LocalizedGatheringDB/Tooltip.lua"] = {
    globals = {"LocalizedGatheringDBSettings", "SLASH_LOCALIZEDGDB1", "SlashCmdList"},
    read_globals = {
        "CreateFrame", "Enum", "GameTooltip", "GetItemInfo", "ItemRefTooltip",
        "LocalizedGatheringDBData", "LocalizedGatheringDBImport", "TooltipDataProcessor",
        "UnitGUID", "issecretvalue",
    },
    ignore = {"211/ADDON"}, -- Existing unused addon name binding. Preserve the installed file.
}
files["LocalizedGatheringDB/GlimpseImport.lua"] = {
    globals = {"LocalizedGatheringDBImport"},
    read_globals = {"CreateFrame", "GlimpseDB", "LocalizedGatheringDBData"},
    max_line_length = 210, -- Existing user-facing status messages.
}
