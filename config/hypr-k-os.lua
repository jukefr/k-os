-- K-OS Hyprland overrides.
--
-- Omarchy's default/hypr/envs.lua prepends $OMARCHY_PATH/bin to PATH via
-- hl.env(), which otherwise overrides ~/.config/uwsm/env.d/99-k-os before
-- hyprland.start launches omarchy-launch-shell. Re-prepend K-OS's wrapper bin
-- directory here so Hyprland starts K-OS's startup-cover.qml and terminals
-- resolve K-OS's omarchy-show-logo.

local home = os.getenv("HOME")
if home and home ~= "" then
  local omarchy_path = os.getenv("OMARCHY_PATH")
  if not omarchy_path or omarchy_path == "" then
    omarchy_path = "/usr/share/omarchy"
  end

  local kos_bin = home .. "/.local/share/k-os/bin"
  local omarchy_bin = omarchy_path:gsub("/+$", "") .. "/bin"
  local kept = { kos_bin, omarchy_bin }
  for entry in (os.getenv("PATH") or "/usr/local/bin:/usr/bin"):gmatch("[^:]+") do
    if entry ~= kos_bin and entry ~= omarchy_bin then
      table.insert(kept, entry)
    end
  end
  hl.env("PATH", table.concat(kept, ":"))
end

-- Prevent Chromium (including DevTools MCP) from stealing focus / switching workspaces.
o.window("chromium", { focus_on_activate = false })
