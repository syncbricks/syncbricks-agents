# SyncBricks Agents

Public Claude Code skills and agents from the [SyncBricks](https://youtube.com/@syncbricks) tutorials. Each agent is a
plugin in this marketplace.

## Install

In Claude Code:

```
/plugin marketplace add syncbricks/syncbricks-agents
/plugin install openwrt-router@syncbricks-agents
```

## Plugins

### openwrt-router

Manage an OpenWrt router over its serial console with Claude Code: find the port, identify the board, back up the
factory and calibration data, install official OpenWrt to eMMC, recover over UART, set U-Boot overlays, upgrade,
bring up WAN, LAN and Wi-Fi, and run health checks. Safety rules built in: it asks before every flash write, backs up
first, and never types your passwords.

- Skill: [`openwrt-console`](plugins/openwrt-router/skills/openwrt-console/SKILL.md) with
  [playbooks](plugins/openwrt-router/skills/openwrt-console/references/playbooks.md)
- Board files: [Banana Pi BPI-R4 Pro](plugins/openwrt-router/skills/openwrt-console/boards/bananapi-bpi-r4-pro.md)
- Tools: `owrt-console` (serial console CLI, standard library Python, macOS and Linux) and `fdt-dump`
  (list the overlays in an OpenWrt FIT image)

```
owrt-console ports
owrt-console --port /dev/cu.usbmodemXXXX run 'cat /etc/openwrt_release'
owrt-console --port /dev/cu.usbmodemXXXX pull /dev/mtd1 ./backups/factory.bin
```

Video: Banana Pi BPI-R4 Pro review and full OpenWrt tutorial on [YouTube @syncbricks](https://youtube.com/@syncbricks).

Add a board: copy `boards/bananapi-bpi-r4-pro.md`, fill in your board's console, boot switches, flash layout and
traps, and open a pull request.

## Licence

MIT. Use at your own risk: flashing a router can brick it. Back up first.
