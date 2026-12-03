-- K-OS Dracula Hyprland overrides: Dracula purple-to-green active borders,
-- completely transparent top bar (no bar blur), subtle frosted blur behind
-- popups and almost-solid windows, and fully opaque browsers/media/games.

local active_border_color = { colors = { "rgba(bd93f9ee)", "rgba(50fa7bee)" }, angle = 45 }
local inactive_border_color = "rgba(44475aaa)"

hl.config({
  general = {
    col = {
      active_border = active_border_color,
      inactive_border = inactive_border_color,
    },
  },

  group = {
    col = {
      border_active = active_border_color,
      border_inactive = inactive_border_color,
    },
  },
})

-- Subtle blur behind slightly translucent windows and shell popups (bar stays clear).
require("default.hypr.glass")()

hl.layer_rule({
  match = { namespace = "^(omarchy-menu|omarchy-notifications|omarchy-osd|omarchy-polkit|omarchy-reminders|omarchy-clipboard|omarchy-emojis|omarchy-image-selector|omarchy-keyboard-panel|omarchy-network-qr)$" },
  blur = true,
  ignore_alpha = 0.2,
})

-- Almost solid active windows with ~10% more translucent inactive windows (active / inactive / fullscreen).
o.window(".*", { opacity = "0.96 override 0.83 override 1.0 override" })
o.transparent_window({ tag = "terminal" }, "0.95 override 0.81 override 1.0 override")

-- Keep browsers, Chromium web apps, media players/viewers, and games completely solid.
-- NOTE: o.window mutates its rules table in place, so each rule needs a fresh table.
local function make_solid(match)
  o.window(match, { opacity = "1.0 override 1.0 override 1.0 override", opaque = true })
end

make_solid({ tag = "chromium-based-browser" })
make_solid({ tag = "firefox-based-browser" })
make_solid(o.chromium_browsers)
make_solid("^(chrome-.*|chromium-.*|brave-.*|org\\.ladybird\\.Ladybird|mpv|vlc|imv|omaview|com\\.obsproject\\.Studio|gimp.*|krita|blender|steam)$")
make_solid({ tag = "game" })

-- Open Files (folio) and Omawrite floating and centered by default,
-- clamped to the monitor so they fit cleanly on smaller laptop screens (e.g. 1366x768).
o.window("^folio$", { float = true, center = true, size = { "min(1100,monitor_w*0.80)", "min(700,monitor_h*0.80)" } })
o.window("^omawrite$", { float = true, center = true, size = { "min(1000,monitor_w*0.76)", "min(760,monitor_h*0.84)" } })
