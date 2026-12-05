-- Perfil completo opcional. Requiere la API Lua de Hyprland 0.57+.
hl.monitor({ output = "", mode = "preferred", position = "auto", scale = "auto" })
hl.config({
    general = { layout = "dwindle", resize_on_border = true },
    decoration = {
        shadow = { enabled = true, range = 10, render_power = 3, color = 0x5511111b },
    },
    animations = { enabled = true },
    dwindle = { preserve_split = true },
    input = { kb_layout = @KEYBOARD_LAYOUT@, follow_mouse = 1,
        touchpad = { natural_scroll = true, tap_to_click = true } },
    misc = { force_default_wallpaper = 0, disable_hyprland_logo = true },
})
hl.on("hyprland.start", function()
    hl.exec_cmd("/usr/lib/hyprpolkitagent/hyprpolkitagent")
end)
local mod = "SUPER"
hl.bind(mod .. " + Return", hl.dsp.exec_cmd("kitty"))
hl.bind(mod .. " + Q", hl.dsp.exec_cmd("kitty"))
hl.bind(mod .. " + E", hl.dsp.exec_cmd("thunar"))
hl.bind(mod .. " + C", hl.dsp.window.close())
hl.bind(mod .. " + V", hl.dsp.window.float({ action = "toggle" }))
hl.bind(mod .. " + J", hl.dsp.layout("togglesplit"))
hl.bind(mod .. " + SHIFT + R", hl.dsp.reload_config())
for _, dir in ipairs({"left", "right", "up", "down"}) do
    hl.bind(mod .. " + " .. dir, hl.dsp.focus({ direction = dir }))
end
for i = 1, 10 do
    local key = i % 10
    hl.bind(mod .. " + " .. key, hl.dsp.focus({ workspace = i }))
    hl.bind(mod .. " + SHIFT + " .. key, hl.dsp.window.move({ workspace = i }))
end
hl.bind(mod .. " + mouse:272", hl.dsp.window.drag(), { mouse = true })
hl.bind(mod .. " + mouse:273", hl.dsp.window.resize(), { mouse = true })
hl.bind("XF86AudioRaiseVolume", hl.dsp.exec_cmd("wpctl set-volume -l 1 @DEFAULT_AUDIO_SINK@ 5%+"), { locked = true, repeating = true })
hl.bind("XF86AudioLowerVolume", hl.dsp.exec_cmd("wpctl set-volume @DEFAULT_AUDIO_SINK@ 5%-"), { locked = true, repeating = true })
hl.bind("XF86AudioMute", hl.dsp.exec_cmd("wpctl set-mute @DEFAULT_AUDIO_SINK@ toggle"), { locked = true })
hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })
