-- Integración portable de Crimson Dots. SUPER es Windows o Command.
local configHome = os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")
local dataHome = os.getenv("XDG_DATA_HOME") or (os.getenv("HOME") .. "/.local/share")
local root = configHome .. "/caelestia/minimal/"
local function quote(value)
    return "'" .. value:gsub("'", "'\\''") .. "'"
end
local ok, colors = pcall(dofile, configHome .. "/hypr/scheme/current.lua")
local primary = (ok and type(colors) == "table" and colors.primary) or "ff5c5c"
local active = "rgba(" .. primary .. "ee)"
local inactive = "rgba(45475a88)"
if primary == "ff5c5c" then
    active = { colors = {"rgba(e32f3cee)", "rgba(701116aa)"}, angle = 45 }
    inactive = "rgba(70202099)"
end
hl.config({
    general = { gaps_in = 5, gaps_out = 10, border_size = 1,
        col = { active_border = active, inactive_border = inactive } },
    decoration = { rounding = 10, blur = { enabled = true, size = 3, passes = 1 } },
})
local cursor = io.open(dataHome .. "/icons/XCursor-Pro-Red/manifest.hl", "r")
if cursor then
    cursor:close()
    hl.env("XCURSOR_THEME", "XCursor-Pro-Red")
    hl.env("HYPRCURSOR_THEME", "XCursor-Pro-Red")
    hl.env("XCURSOR_SIZE", "24")
    hl.env("HYPRCURSOR_SIZE", "24")
end
for _, key in ipairs({"SUPER + R", "SUPER + T", "SUPER + W", "SUPER + SHIFT + M",
                     "SUPER + L", "SUPER + D", "SUPER + N", "SUPER + SHIFT + S",
                     "SUPER + M", "SUPER + SHIFT + U", "SUPER + SHIFT + W"}) do
    hl.unbind(key)
end
local function script(name, arg)
    return hl.dsp.exec_cmd("python3 " .. quote(root .. name) .. " " .. (arg or ""))
end
hl.bind("SUPER + R", script("menu.py", "launcher"))
hl.bind("SUPER + T", script("menu.py", "theme"))
hl.bind("SUPER + W", script("menu.py", "wallpaper"))
hl.bind("SUPER + SHIFT + W", script("wallpaper_motion.py", "toggle --notify"))
hl.bind("SUPER + SHIFT + M", script("menu.py", "session"))
hl.bind("SUPER + L", hl.dsp.global("caelestia:lock"))
hl.bind("SUPER + D", hl.dsp.exec_cmd("caelestia shell drawers toggle dashboard"))
hl.bind("SUPER + N", hl.dsp.exec_cmd("caelestia shell drawers toggle sidebar"))
hl.bind("SUPER + SHIFT + S", hl.dsp.exec_cmd("caelestia screenshot -r"))
hl.bind("SUPER + M", script("minimize.py", "hide"))
hl.bind("SUPER + SHIFT + U", script("minimize.py", "restore"))
hl.on("hyprland.start", function()
    hl.exec_cmd("sh " .. quote(root .. "start-shell.sh"))
end)
