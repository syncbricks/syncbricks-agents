# Banana Pi BPI-R4 Pro (4E / 8X), MediaTek MT7988A

Tested on a BPI-R4 Pro 4E with the BE14 Wi-Fi 7 card, December 2026. Official OpenWrt profile names:
`bananapi_bpi-r4-pro-4e` and `bananapi_bpi-r4-pro-8x` (target mediatek/filogic).

## Console
USB-C debug port (built-in USB-UART), 115200 8N1. On macOS it shows as `/dev/cu.usbmodem*`.

## Boot switch SW3 (power off before changing)
| SW3-A | SW3-B | Boots from |
|---|---|---|
| 0 | 0 | nothing on the 4E (prints `System halt!`) |
| 0 | 1 | SPI NAND |
| 1 | 0 | eMMC |
| 1 | 1 | microSD |

Keep NAND as the fallback system and run production from eMMC.

## Wi-Fi card power: SW4
SW4, the **miniPCIe Slot 12V** switch, sits under the BE14 card's heatsink and can ship **OFF**. With it off the card
still lights its LEDs from 3.3 V but never trains a PCIe link (`PCIe link down, LTSSM detect.quiet` on every controller,
any firmware). Power off, lift the card, set SW4 ON. After that the BE14 shows on two PCIe links and gives 2.4/5/6 GHz.

## eMMC layout (official OpenWrt, 512-byte sectors)
| Piece | Where |
|---|---|
| GPT | sector 0 (34 sectors) |
| preloader (bl2) | `/dev/mmcblk0boot0` (unlock with `echo 0 > /sys/block/mmcblk0boot0/force_ro`) |
| U-Boot env | sector 8192 |
| fip (bl31 + U-Boot) | sector 13312 |
| recovery (initramfs .itb) | sector 24576 |
| production (sysupgrade .itb) | sector 131072 |

Check these against the current OpenWrt image and the board's wiki page before writing; layouts can change.

## Known traps
- **Official OpenWrt for the Pro is snapshot-only** (no stable release yet when tested): no LuCI preinstalled
  (`apk add luci`), and the build moves daily. Fine for an access point or a lab, not as the only home router.
- **WAN port**: the official default overlay puts WAN on the SFP cage. For the RJ45 WAN set
  `bootconf_extra` to include `4e-wan-phy` (list names with `fdt-dump` on the sysupgrade image).
- The NAND bl2 is read-only from Linux, and the official NAND fip can be larger than the factory fip volume: install the
  official build to eMMC (playbook 4) rather than over the factory NAND.
- Official builds have no `base64`: `owrt-console pull` uses hexdump automatically.
- `sysupgrade` updates the system but not the bootloader on eMMC; that is expected.
- Power: 12 V / 5 A barrel, or USB-C PD at 20 V. Some kits ship an EU/US adapter only.

## Links
- Banana Pi docs: https://docs.banana-pi.org/en/BPI-R4_Pro/BananaPi_BPI-R4_Pro
- Official firmware: https://firmware-selector.openwrt.org/ (search "BPi-R4 Pro")
