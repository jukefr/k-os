-- K-OS Dracula Hyprland overrides: Dracula purple-to-green active borders,
-- frosted background blur, translucent top bar/shell layers, and moderately
-- transparent windows (staying opaque in fullscreen and games).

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

-- Frosted glass blur behind translucent windows and shell surfaces.
require("default.hypr.glass")()

hl.layer_rule({
  match = { namespace = "^(omarchy-bar|omarchy-menu|omarchy-notifications|omarchy-osd|omarchy-polkit|omarchy-reminders|omarchy-clipboard|omarchy-emojis|omarchy-image-selector|omarchy-keyboard-panel|omarchy-network-qr)$" },
  blur = true,
  ignore_alpha = 0.2,
})

-- Moderately transparent windows (active / inactive / fullscreen).
o.window(".*", { opacity = "0.90 override 0.84 override 1.0 override" })
o.transparent_window({ tag = "terminal" }, "0.86 override 0.80 override 1.0 override")
o.window({ tag = "game" }, { opacity = "1.0 override 1.0 override 1.0 override" })
