-- Lua 5.1 simulation. Load the shipped module and use its registered unit callback.
local frame, callbacks = {}, {}
function frame.RegisterEvent(_, event) assert(event == "PLAYER_LOGIN") end
function frame:SetScript(key, fn) self[key] = fn end

local creature = "Creature-0-1-2-3-41-00000001"
local vehicle = "Vehicle-0-1-2-3-42-00000002"
-- WoW can report type "string" while forbidding string operations. A plain
-- table alone would pass the original type guard without exercising the bug.
local restricted = setmetatable({}, {
    __index = function() error("attempted to parse a restricted GUID") end,
})
local units = {}
local env = setmetatable({
    type = function(value)
        if value == restricted then return "string" end
        return type(value)
    end,
    issecretvalue = function(value) return value == restricted end,
    CreateFrame = function() return frame end,
    SlashCmdList = {},
    UnitGUID = function(token) return units[token] end,
    Enum = {TooltipDataType = {Unit = 1, Item = 2}},
    TooltipDataProcessor = {
        AddTooltipPostCall = function(kind, fn) callbacks[kind] = fn end,
    },
    LocalizedGatheringDBData = {
        creatures = {
            [41] = {items = {[1] = {name = "Test hide"}}},
            [42] = {items = {[2] = {name = "Test scale"}}},
        },
        items = {},
    },
}, {__index = _G})

setfenv(assert(loadfile("LocalizedGatheringDB/Tooltip.lua")), env)("LocalizedGatheringDB")
frame:OnEvent("PLAYER_LOGIN")
local unit = assert(callbacks[env.Enum.TooltipDataType.Unit])
local count = 0
local function check(label, guid, lookups, expected)
    units = lookups
    local tip = {lines = {}, shown = false}
    function tip.GetUnit(_) return "Test", "target" end
    function tip:AddLine(text) table.insert(self.lines, text) end
    function tip:Show() self.shown = true end
    unit(tip, {guid = guid})
    if expected then
        assert(tip.shown and tip.lines[2] == "  " .. expected, label)
        assert(tip.lines[3]:find("ForeverDB.net", 1, true), label)
    else
        assert(not tip.shown and #tip.lines == 0, label)
    end
    count = count + 1
end

check("restricted tooltip GUID", restricted, {})
check("restricted on every path", restricted, {target = restricted, mouseover = restricted})
check("public target fallback", restricted, {target = vehicle}, "Test scale")
check("public mouseover fallback", nil, {target = restricted, mouseover = creature}, "Test hide")
check("direct creature wins", creature, {target = vehicle}, "Test hide")
check("direct vehicle", vehicle, {}, "Test scale")
check("absent", nil, {})
check("empty", "", {})
check("malformed", "Creature-unknown", {})
check("non-string", 41, {})
env.issecretvalue = nil
check("client without secret API", creature, {}, "Test hide")
print("PASS tooltip GUID checks: " .. count)
