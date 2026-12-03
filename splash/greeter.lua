-- Minimal Hyprland config for the K-OS login screen (greetd).
-- Mirrors /usr/share/omarchy/default/splash/greeter.lua while launching the
-- K-OS splash UI directory containing K-OS's Logo.qml.

hl.config({
  input = {
    kb_layout = os.getenv("OMARCHY_SPLASH_XKBLAYOUT") or "us",
    kb_variant = os.getenv("OMARCHY_SPLASH_XKBVARIANT") or "",
    kb_options = "",
  },

  misc = {
    disable_hyprland_logo = true,
    disable_splash_rendering = true,
    background_color = "rgb(21222c)",
    force_default_wallpaper = 0,
    disable_watchdog_warning = true,
  },

  animations = {
    enabled = false,
  },

  cursor = {
    invisible = true,
    inactive_timeout = 3,
    hide_on_key_press = true,
  },

  ecosystem = {
    no_update_news = true,
    no_donation_nag = true,
  },
})

if hl.get_config("misc.startup_hold_layer") ~= nil then
  hl.config({ misc = { startup_hold_layer = "overlay:omarchy-splash" } })
end

hl.on("hyprland.start", function()
  hl.exec_cmd("quickshell --path /usr/local/share/k-os/splash/ui/greeter.qml; hyprctl dispatch 'hl.dsp.exit()'")
end)
