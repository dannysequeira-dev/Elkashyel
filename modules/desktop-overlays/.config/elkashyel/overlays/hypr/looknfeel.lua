-- BEGIN ELKASHYEL

local midnight_effects = not (
  o and
  type(o.software_rendering_defaults) == "function" and
  o.software_rendering_defaults()
)

hl.config({
  general = {
    gaps_in = 6,
    gaps_out = 12,
    border_size = 2,

    col = {
      active_border = {
        colors = {
          "rgba(d4a94dff)",
          "rgba(a67c2eff)",
        },
        angle = 45,
      },

      inactive_border = "rgba(34547d99)",
    },
  },

  decoration = {
    rounding = 12,
    rounding_power = 2,

    shadow = {
      enabled = midnight_effects,
      range = 12,
      render_power = 3,
      color = "rgba(04081099)",
    },

    blur = {
      enabled = midnight_effects,
      size = 5,
      passes = 1,
    },

    dim_inactive = false,
  },

  group = {
    col = {
      border_active = "rgba(d4a94dff)",
      border_inactive = "rgba(34547d99)",
    },

    groupbar = {
      gradient_rounding = 6,
    },
  },
})

-- END ELKASHYEL

-- BEGIN MIDNIGHT MOTION

-- Smooth deceleration.
hl.curve("midnightEaseOut", {
  type = "bezier",
  points = {
    { 0.22, 1.0 },
    { 0.36, 1.0 },
  },
})

-- Balanced movement.
hl.curve("midnightEaseInOut", {
  type = "bezier",
  points = {
    { 0.40, 0.0 },
    { 0.20, 1.0 },
  },
})

-- Fast exit.
hl.curve("midnightEaseIn", {
  type = "bezier",
  points = {
    { 0.40, 0.0 },
    { 1.00, 1.0 },
  },
})

-- Window transitions.

hl.animation({
  leaf = "windows",
  enabled = true,
  speed = 1.8,
  bezier = "midnightEaseOut",
})

hl.animation({
  leaf = "windowsIn",
  enabled = true,
  speed = 2.2,
  bezier = "midnightEaseOut",
  style = "popin 94%",
})

hl.animation({
  leaf = "windowsOut",
  enabled = true,
  speed = 1.4,
  bezier = "midnightEaseIn",
  style = "popin 96%",
})

hl.animation({
  leaf = "windowsMove",
  enabled = true,
  speed = 1.8,
  bezier = "midnightEaseOut",
})

-- Opacity transitions.

hl.animation({
  leaf = "fadeIn",
  enabled = true,
  speed = 1.8,
  bezier = "midnightEaseOut",
})

hl.animation({
  leaf = "fadeOut",
  enabled = true,
  speed = 1.4,
  bezier = "midnightEaseIn",
})

-- Workspace transitions.

hl.animation({
  leaf = "workspaces",
  enabled = true,
  speed = 2.0,
  bezier = "midnightEaseInOut",
  style = "slidefade 25%",
})

hl.animation({
  leaf = "specialWorkspace",
  enabled = true,
  speed = 2.0,
  bezier = "midnightEaseOut",
  style = "slidefadevert 15%",
})

-- Desktop panels.

hl.animation({
  leaf = "layersIn",
  enabled = true,
  speed = 1.8,
  bezier = "midnightEaseOut",
  style = "fade",
})

hl.animation({
  leaf = "layersOut",
  enabled = true,
  speed = 1.2,
  bezier = "midnightEaseIn",
  style = "fade",
})

hl.animation({
  leaf = "fadeLayersIn",
  enabled = true,
  speed = 1.8,
  bezier = "midnightEaseOut",
})

hl.animation({
  leaf = "fadeLayersOut",
  enabled = true,
  speed = 1.2,
  bezier = "midnightEaseIn",
})

-- Border transitions.

hl.animation({
  leaf = "border",
  enabled = true,
  speed = 1.5,
  bezier = "midnightEaseInOut",
})

hl.animation({
  leaf = "borderangle",
  enabled = false,
})

-- END MIDNIGHT MOTION
