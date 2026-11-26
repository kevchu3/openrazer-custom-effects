#!/usr/bin/python3
import sys
import openrazer.client

def apply_effect(fx, prefix, primary, secondary=None):
    """Apply a breath effect if the zone supports it, else fall back to static.

    fx is device.fx (prefix '') or a zone such as device.fx.misc.logo (prefix 'logo_').
    Zones a device doesn't have are None and are skipped. Devices without breath
    support (e.g. Cobra HyperSpeed) get a static primary colour instead.
    """
    if fx is None:
        return
    if secondary and fx.has(prefix + 'breath_dual'):
        fx.breath_dual(*primary, *secondary)
    elif fx.has(prefix + 'breath_single'):
        fx.breath_single(*primary)
    elif fx.has(prefix + 'static'):
        fx.static(*primary)

def set_zone_brightness(zone, value):
    if zone is not None:
        zone.brightness = value

def configure_mouse(device, main, zones):
    """main and each zone value are (primary, secondary) colour pairs; secondary may be None."""
    # DPI stages: 800, 1600, 3200, 6400, 10000 (active stage is 1-based)
    dpi_stages = [(800,800), (1600,1600), (3200,3200), (6400,6400), (10000,10000)]
    active_stage = 4
    if device.has('dpi_stages'):
        device.dpi_stages = (active_stage, dpi_stages)
    # Also set current DPI explicitly; not all devices apply the active stage immediately
    if device.has('dpi'):
        device.dpi = dpi_stages[active_stage - 1]
    if device.has('poll_rate'):
        device.poll_rate = 1000
    apply_effect(device.fx, '', *main)
    misc = device.fx.misc
    for name in ('backlight', 'scroll_wheel', 'logo'):
        apply_effect(getattr(misc, name), name + '_', *zones)
    set_zone_brightness(misc.scroll_wheel, 75)
    set_zone_brightness(misc.logo, 75)

a = openrazer.client.DeviceManager()
a.turn_off_on_screensaver = False

# Disable daemon effect syncing.
# Without this, the daemon will try to set the lighting effect to every device.
a.sync_effects = False

for device in a.devices:
    # Naga Chroma (1532:0053), Cobra HyperSpeed (1532:00DA wired / 00DB wireless)
    if device.type == "mouse":
        try:
            configure_mouse(device, main=((238, 0, 0), (143, 0, 0)), zones=((238, 0, 0), (143, 0, 0)))
        except Exception as e:
            # e.g. wireless mouse asleep (DBusException) or DPI above the mouse's max
            # (ValueError); report it and carry on so the remaining devices still get set
            print(f"Failed to configure {device.name}: {e}", file=sys.stderr)

    # Kraken Ultimate (1532:0527)
    if device.type == "headset":
        device.fx.breath_dual(238, 0, 0, 143, 0, 0)

    # Ornata Chroma V2 (1532:025D)
    if device.type == "keyboard":
        device.brightness = 75
        device.fx.starlight_dual(238, 0, 0, 143, 0, 0, 2) # starlight speed = normal

    # Goliathus Extended (1532:0C02)
    if device.type == "mousemat":
        device.brightness = 75
        device.fx.breath_dual(238, 0, 0, 143, 0, 0)

    # Mouse Dock Pro (1532:00A4) - always red on screensaver
    if 'Mouse Dock Pro' in device.name:
        device.brightness = 75
        device.fx.static(238, 0, 0)

    # Base Station V2 Chroma (1532:0F20)
    if 'Base Station V2' in device.name:
        device.brightness = 75
        device.fx.breath_dual(238, 0, 0, 143, 0, 0)
