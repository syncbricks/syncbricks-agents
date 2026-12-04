---
name: openwrt-console
description: Manage an OpenWrt router over its serial (UART / USB-C debug) console - find the port, identify the board and boot device, back up factory and calibration data, install official OpenWrt to eMMC from a running system, recover a bricked board over UART, set U-Boot overlays, upgrade with sysupgrade, bring up WAN/LAN/DHCP and Wi-Fi, and run a health check. Use when the user has an OpenWrt or U-Boot board on a serial cable, or asks to flash, recover, upgrade or check an OpenWrt router. First board file - Banana Pi BPI-R4 Pro.
---

# OpenWrt over the serial console

You drive the board through `owrt-console` (in this plugin's `tools/`). The console is the one connection that keeps
working when the network, the firmware or the bootloader does not, so everything here works without SSH.

```
TOOLS=<plugin dir>/tools
$TOOLS/owrt-console ports                                  # find the port
export OWRT_PORT=/dev/cu.usbmodemXXXX OWRT_LOG=./console.log
$TOOLS/owrt-console read --secs 3 --send '\r'              # what is on screen: U-Boot prompt, login, or a boot loop
$TOOLS/owrt-console run 'cat /etc/openwrt_release'         # one command, output only
$TOOLS/owrt-console pull /dev/mtd1 ./backups/factory.bin   # copy off the board, md5-checked
```

Settings: 115200 8N1, no flow control. A charge-only USB-C cable shows no port; garbled text means the wrong speed.

## Safety rules (each one comes from a real mistake)

1. **Ask before every write** to flash, eMMC, NAND, the bootloader or its environment, and say what it changes and how to undo it.
2. **Back up first**: factory / calibration (Wi-Fi), bootloader, U-Boot env and the partition table, md5-checked, kept
   off the board and never committed to git. Losing the factory partition loses the Wi-Fi calibration for good.
3. **Never let a RAM-loaded U-Boot autoboot** during UART recovery, and never `saveenv` unless the user asked: a RAM
   U-Boot can write its default environment over the real one.
4. **Passwords are the owner's**: never type, set or store a root, Wi-Fi or LuCI password; ask the owner to set it.
5. **Never open SSH or LuCI on WAN.** Manage from LAN or the console only.
6. **Check for another DHCP server** on the segment before enabling DHCP on LAN.
7. **Set the clock (NTP) before downloads**: a wrong date breaks TLS and signature checks.
8. **A snapshot build is never the house's only router.** It is fine for a bench, an access point or a lab.
9. **Long commands go in small chunks** and wait for the end marker (`owrt-console run` does this); a truncated line
   on a console can run half a command.
10. **Verify every write by reading it back** and comparing md5/sha256 before rebooting into it.

## Playbooks

Work through `references/playbooks.md` in this order for a new board, or jump to the one asked for:
connect → identify → back up → install / upgrade → network → Wi-Fi → health check. Recovery is there for when a boot fails.

Before the first write on a board, read its file in `boards/` (boot switches, partition offsets, known traps). For a
board without a file, read its OpenWrt wiki / Table of Hardware page and the vendor docs first, write down the layout
you find, and confirm it with the user before writing anything.

## Reporting

After each step say what you saw (versions, partitions, link states), what you changed, and what is next. Keep
backups and logs in a local folder the user chooses; never paste MAC addresses, serial numbers, public IPs, Wi-Fi
names or passwords into anything shared.
