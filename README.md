# SyncBricks Agents

Public Claude Code skills and agents from the [SyncBricks](https://youtube.com/@syncbricks) tutorials. Each agent is a
plugin in this marketplace.

## Install

In Claude Code:

```
/plugin marketplace add syncbricks/syncbricks-agents
/plugin install openwrt-router@syncbricks-agents
/plugin install design-skills-sample@syncbricks-agents
```

Or from your shell:

```
claude plugin marketplace add syncbricks/syncbricks-agents
claude plugin install design-skills-sample@syncbricks-agents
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

### design-skills-sample (free)

Three design skills for Claude, each with small scripts that check the result instead of just trusting it.

- [`brand-kit-builder`](plugins/design-skills-sample/skills/brand-kit-builder/SKILL.md): a business name and one to
  three colours become colour scales, a WCAG contrast report, a type scale, CSS and JSON design tokens, and a
  one-page brand guide (PDF and PNG) with logo do and don't rules.
- [`social-graphics-designer`](plugins/design-skills-sample/skills/social-graphics-designer/SKILL.md): exact-size
  posts, carousels, stories, pins, YouTube thumbnails and link images, built as HTML and rendered to PNG, with a
  safe-zone overlay and a phone-size readability preview.
- [`product-mockup-maker`](plugins/design-skills-sample/skills/product-mockup-maker/SKILL.md): honest listing
  images from your real files (hero, page on paper, stack, generic tablet, laptop and phone frames, what's-inside
  grid) at 2000x2000 or 1280x720.

Try it: "Make a brand kit for Harbour Coffee, navy #1F4E79 and orange #E07A2F", then "Make an Instagram portrait post
announcing our opening day", then "Turn the brand guide into a 1280x720 cover image".

Scripts need Python 3.9+; `social-graphics-designer` and `product-mockup-maker` use Pillow (`pip install pillow`).
Rendering uses Chrome, Edge or Chromium if installed (or Playwright, or WeasyPrint for PDF). No network calls.

These three come from the SyncBricks Agent Skills Pack. Full pack (12 design, business and IT skills): [Agent Skills Pack for Claude](https://syncbricks.gumroad.com/l/claude-skills-pack). New to Claude? Start with the [Claude Guide for Beginners](https://syncbricks.gumroad.com/l/claude-guide-for-beginners) ([free 5-page sample](https://syncbricks.gumroad.com/l/claude-guide-free-sample)).

## How to use Claude skills

A skill is a folder with a `SKILL.md` file: a name, a one-line description of when to use it, and instructions, plus
any scripts and reference files it needs. Claude reads only the short description until a request matches, then
loads the rest. You don't call a skill by name; you ask for the job ("make me a brand kit") and Claude picks it up.
In Claude Code you can also run a plugin skill directly, for example `/design-skills-sample:brand-kit-builder`.

- **Claude Code, as a plugin** (easiest): the two install commands above. Update later with `/plugin`.
- **Claude Code, by hand**: copy a skill folder into `~/.claude/skills/` (all your projects) or
  `.claude/skills/` inside one project.
- **Claude apps (claude.ai, desktop)**: zip one skill folder and upload it in the app's skills settings. Your plan
  needs skills and code execution turned on.

Skills, plugins, connectors and agents, in one line each:
- **Skill**: know-how. Instructions and scripts for one kind of job.
- **Plugin**: a package for Claude Code that can hold skills, agents, hooks and MCP servers, installed from a
  marketplace like this one.
- **Connector (MCP server)**: access. It lets Claude read or act in another app, such as Google Drive or GitHub.
- **Agent (subagent)**: a helper with its own instructions and tools that Claude hands a task to.

Good skills are narrow, say clearly when they apply, and check their own output. Read a skill before you install it:
scripts run on your machine.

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

MIT, including the free design skills. Use at your own risk: flashing a router can brick it. Back up first.

Claude is a trademark of Anthropic. These are independent tools, not made or endorsed by Anthropic.
