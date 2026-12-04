# Playbooks

`oc` below means `owrt-console` with `--port` / `OWRT_PORT` set. Each playbook lists the commands and the check that
tells you it worked. Writes are marked **WRITE**: ask first (SKILL.md rule 1).

## 1. Connect
1. `oc ports`, then `oc read --secs 3 --send '\r'`.
2. What you see tells you the state:
   - `root@OpenWrt:~#` or `Please press Enter` → Linux is up.
   - `=>` or `MT7988>` style prompt → U-Boot. `boot` continues.
   - `System halt!` / nothing after the bootloader banner → nothing bootable on the selected storage (check the boot switch).
   - The same banner repeating → boot loop; capture 30 s with `oc read --secs 30` and read the last error.
3. Nothing at all: data cable, other USB port, power on *after* the cable is in, try 115200 again.

## 2. Identify
```
oc run 'cat /etc/openwrt_release; uname -a; cat /tmp/sysinfo/model /tmp/sysinfo/board_name'
oc run 'cat /proc/mtd; ls /dev/mmcblk* /dev/ubi* 2>/dev/null; cat /proc/cmdline'
oc run 'lspci 2>/dev/null || ls /sys/bus/pci/devices; iw dev; dmesg | grep -i -E "pcie|link (up|down)" | tail -20'
fw_printenv 2>/dev/null | head -40          # U-Boot env, if the tool is installed
```
Record: board name, firmware version and date, kernel, boot device (from the cmdline and the boot switch), partition
names and sizes, whether the Wi-Fi card shows on PCIe.

## 3. Back up first
Pull each of these with `oc pull <device> ./backups/<name>.bin` and keep the md5 line it prints:
- factory / calibration (`/dev/mtdN` named Factory, or the eMMC `factory` partition),
- bootloader (`bl2`/preloader: `/dev/mtd0` or `/dev/mmcblk0boot0`), fip,
- U-Boot environment (`ubootenv` volumes or the eMMC env partition),
- the first 34 sectors of eMMC (GPT): `dd if=/dev/mmcblk0 of=/tmp/gpt.bin bs=512 count=34` then pull `/tmp/gpt.bin`,
- the running config: `sysupgrade -b /tmp/config.tar.gz` then pull it.

Large system images (hundreds of MB) are too slow over 115200 baud; the vendor publishes them, so skip those.
Builds without `base64` are fine: `pull` falls back to hexdump.

## 4. Install official OpenWrt to eMMC from a running system (no SD card)
Use when the board boots Linux from NAND/SD and you want official OpenWrt on eMMC.
1. On the computer: download the board's official files from downloads.openwrt.org (emmc gpt, emmc preloader,
   emmc bl31-uboot.fip, initramfs-recovery.itb, squashfs-sysupgrade.itb) and check `sha256sums`.
2. Get them onto the board: over LAN with `scp -O` or `wget` from a local web server (fast), or `oc` push for small files.
3. Check every file's sha256 on the board against `sha256sums`.
4. **WRITE**, at the offsets in the board file (512-byte sectors), each followed by a read-back md5:
   ```
   dd if=gpt.bin  of=/dev/mmcblk0 bs=512 conv=fsync                       # partition table
   echo 0 > /sys/block/mmcblk0boot0/force_ro
   dd if=preloader.bin of=/dev/mmcblk0boot0 bs=512 conv=fsync              # bl2 into the boot partition
   dd if=fip.bin  of=/dev/mmcblk0 bs=512 seek=<fip>        conv=fsync
   dd if=recovery.itb of=/dev/mmcblk0 bs=512 seek=<recovery> conv=fsync
   dd if=sysupgrade.itb of=/dev/mmcblk0 bs=512 seek=<production> conv=fsync
   ```
   Read back with `dd if=/dev/mmcblk0 bs=512 skip=<offset> count=<sectors> | md5sum` and compare with the file.
5. Power off, set the boot switch to eMMC, power on, watch the console.

## 5. UART recovery (board will not boot from any storage)
1. Get `mtk_uartboot` (MediaTek boards) from its GitHub releases and the RAM BL2 from OpenWrt's downloads or the
   vendor (this repo does not redistribute binaries).
2. Power off; start `mtk_uartboot -s <port> -p <ram-bl2.bin> -a -f <fip>` (check its `--help` for your version); power on.
3. **Stop autoboot** as soon as the U-Boot prompt counts down (send a key with `oc read --send ' '`). Do not let it boot,
   do not `saveenv`.
4. From that U-Boot, boot the initramfs recovery image over TFTP or from storage, then use playbook 4 or the vendor's
   install menu.

## 6. U-Boot environment and overlays
OpenWrt's MediaTek U-Boot picks device-tree overlays from `bootconf` / `bootconf_extra`. List what the image offers
with `tools/fdt-dump image.itb`, then from Linux:
```
fw_printenv bootconf_extra
fw_setenv bootconf_extra '<overlay>#<overlay>'      # WRITE
```
Reboot and confirm with `cat /proc/device-tree/model` and the port that should now work.

## 7. Upgrade
1. Check the newest official build for the board (stable first, snapshot if no stable exists) and its `version.buildinfo`.
2. `sysupgrade -b /tmp/config.tar.gz` and pull it (backup).
3. Download the sysupgrade image to `/tmp`, check sha256 (and the signature with `usign` where provided).
4. `sysupgrade -T /tmp/image.itb` (test only), then **WRITE** `sysupgrade /tmp/image.itb` (keeps config).
5. After reboot: version, WAN, DHCP, Wi-Fi, overlays. Snapshot builds ship without LuCI: `apk add luci` (or `opkg`).
   sysupgrade does not update the bootloader; that is normal.

## 8. WAN, LAN and DHCP
```
oc run 'ifstatus wan | grep -E "\"up\"|address"; ping -c3 -W2 1.1.1.1; nslookup openwrt.org'
oc run 'ntpd -q -p pool.ntp.org; date'
```
Before turning on LAN DHCP: plug LAN into the target network with DHCP off and run
`udhcpc -n -q -i br-lan -s /bin/true` (an answer means another DHCP server exists). Change LAN with `uci` and
`uci commit`, then `service network reload`; keep the console open so a mistake can be undone.

## 9. Wi-Fi bring-up
1. `lspci` / `dmesg | grep -i pcie`: the card must show a PCIe link. `link down` on every controller with the card's
   LEDs on usually means missing slot power: check the board file for a power switch or jumper.
2. `iw phy`, `wifi status`. Set the country before the radios: `uci set wireless.radioN.country='XX'`.
3. Enable one radio, one test SSID with WPA2/WPA3 (the owner types the passphrase), `wifi reload`, check with a phone.
4. 6 GHz needs WPA3 (SAE) only. Keep MLO off until every client joins reliably.

## 10. Health check
```
oc run 'cat /etc/openwrt_release | grep DESCRIPTION; uptime; free -m; df -h /overlay'
oc run 'for p in /sys/class/net/*/speed; do echo "$p $(cat $p 2>/dev/null)"; done'
oc run 'cat /sys/class/thermal/thermal_zone*/temp; wifi status | grep -E "up|channel"; ubus call system board'
oc run 'logread | tail -50'
```
Report: version, uptime, memory, storage, link speeds, temperatures, Wi-Fi radios and clients, recent errors.
