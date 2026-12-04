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

### See it in action

- Video: [Banana Pi BPI-R4 Pro Review: AI Set Up My Wi-Fi 7 OpenWrt Router](https://youtu.be/vZY7tbx_sME)
- Written review: [Banana Pi BPI-R4 Pro Review: Wi-Fi 7 OpenWrt Router](https://syncbricks.com/banana-pi-bpi-r4-pro-review/)
- Background: [What is OpenWrt?](https://syncbricks.com/what-is-openwrt/)
- Get the kit: [Banana Pi BPI-R4 Pro complete kit (official shop)](https://www.bpi-shop.com/products/bpi-r4-pro-complete-assembly-package.html)

Add a board: copy `boards/bananapi-bpi-r4-pro.md`, fill in your board's console, boot switches, flash layout and
traps, and open a pull request.

## Learn more: courses by Amjid Ali

Firewalls and network security:
- [pfSense: Network Security and Firewall Management](https://www.udemy.com/course/pfsense-network-security-and-firewall-management/?referralCode=866D4839516374C77ACE)
- [OPNsense Firewall: Complete Guide to Network Security](https://www.udemy.com/course/opnsense-firewall-complete-guide-to-network-security/?referralCode=A7E8C64A4115B555FE2E)
- [Network Security with Arista (Untangle) NG Firewall](https://www.udemy.com/course/untangle-firewall-network-security-ngfw/?referralCode=B91405ED2DAA074EC505)
- Book: [Mastering pfSense NGFW](https://www.amazon.com/dp/B0F2SGCX9T?tag=amjidali0d-20)

Home lab and AI agents:
- [Proxmox Virtualization Environment](https://www.udemy.com/course/proxmox-virtualization-environment-complete-training/?referralCode=8E7EAFD11C2389F89C11)
- [Proxmox VE: Build a High Availability Cluster with Ceph](https://www.udemy.com/course/proxmox-ha-cluster-with-ceph-build-resilient-platform/?referralCode=E83752B07479B382F8D8)
- [Claude Code Mastery: Agentic AI Automation and Workflows](https://www.udemy.com/course/claude-code-mastery-agentic-ai-automation-and-workflows/?referralCode=AD1A46C8762DC99B32DF)

Some links are affiliate or referral links: SyncBricks may earn a commission at no extra cost to you.

More tutorials: [youtube.com/@syncbricks](https://youtube.com/@syncbricks) · [syncbricks.com](https://syncbricks.com)

## Licence

MIT. Use at your own risk: flashing a router can brick it. Back up first.
