-- Exercise our adapter with synthetic records and a fake database only.
local frame = {}
function frame.RegisterEvent(_, event) assert(event == "PLAYER_LOGIN") end
function frame:SetScript(key, fn) self[key] = fn end

local message
local env = setmetatable({
    CreateFrame = function() return frame end,
    print = function(text) message = text end,
}, {__index = _G})
setfenv(assert(loadfile("LocalizedGatheringDB/GlimpseImport.lua")), env)("LocalizedGatheringDB")
frame:OnEvent("PLAYER_LOGIN")
local import = assert(env.LocalizedGatheringDBImport)
import()
assert(message:find("not installed", 1, true), "missing optional dependency")

local registrations, imports = 0, 0
local accepts, convert, payload
local db = {}
function db.RegisterImportConverter(_, name, match, build)
    assert(name == "LocalizedGatheringDB")
    registrations = registrations + 1
    accepts, convert = match, build
end
function db.Import(_, header, done)
    imports = imports + 1
    assert(header == "!LocalizedGatheringDB:1!" and accepts(header))
    payload = assert(convert(header))
    done({namespaces = 2})
end
env.GlimpseDB = db
import()
assert(registrations == 1 and imports == 0 and message:find("NO_DATA", 1, true))
assert(not accepts("unrelated input"))

local function measured(attempts, hits, quantity)
    return {observed = {attempts = attempts, hits = hits, quantity = quantity}}
end

local creatures = {
    {name = "Empty", items = {}},
    {name = "Chance only", items = {[10] = {chance = 0.5}}},
    {name = "Partial", items = {[10] = measured(5, 1, 1), [11] = {}}},
    {name = "Inconsistent", items = {[10] = measured(5, 1, 1), [11] = measured(6, 1, 1)}},
    {name = "No attempts", items = {[10] = measured(0, 0, 0)}},
    {name = "Excess hits", items = {[10] = measured(3, 4, 4)}},
    {name = "Negative hits", items = {[10] = measured(5, -1, 0)}},
    {name = "Too few items", items = {[10] = measured(5, 3, 2)}},
}
local excluded = #creatures
env.LocalizedGatheringDBData = {creatures = creatures}
local result, reason = convert()
assert(result == nil and reason == "NO_OBSERVATION_COUNTS")
import()
assert(imports == 0, "invalid or unmeasured data reached the import API")

-- Eligible creatures must survive even when others in the same dataset fail.
creatures[99] = {name = "Sample", items = {[10] = measured(5, 2, 4), [11] = measured(5, 0, 0)}}
import()
assert(registrations == 1 and imports == 1)
assert(payload.origin.realm == "Offline" and next(payload.personal) == nil)
local counts = payload.world.gathering.counts
assert(counts.skinned[99] == 5)
assert(counts["skindrop:99"][10] == 2 and counts["skinloot:99"][10] == 4)
assert(counts["skindrop:99"][11] == 0 and counts["skinloot:99"][11] == 0)
assert(payload.world.names.labels.enUS.npc[99] == "Sample")
for id = 1, excluded do
    assert(counts.skinned[id] == nil and counts["skindrop:" .. id] == nil and counts["skinloot:" .. id] == nil)
    assert(payload.world.names.labels.enUS.npc[id] == nil)
end
print("PASS Glimpse adapter: missing dependency, registration, no data, eight exclusions and measured counters")
