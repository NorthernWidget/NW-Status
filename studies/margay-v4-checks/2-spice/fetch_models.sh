#!/bin/sh
# Fetch TI's unencrypted PSpice transient models (not redistributed here).
#   LM66100: SLVMD40, "LM66100 Unencrypted PSpice Transient Model Package (Rev. B)", model Final 1.10, 23FEB2021
#   TPS7A0533P: SBVM783, "TPS7A0533P Unencrypted PSpice Transient Model", Final 1.00, 15DEC2017
# Both linked from https://www.ti.com/product/LM66100 and https://www.ti.com/product/TPS7A05 (2026-12-10).
set -e
D=${MODELDIR:-/tmp/claude-1000/-home-awickert-Dropbox-NorthernWidget-github/cf0342fa-36e3-4818-be1e-2b4b31cc1756/scratchpad/v4-checks/models}
mkdir -p "$D"
cd "$D"
for z in SLVMD40 SBVM783; do
  [ -f $z.zip ] || curl -sSL -A "Mozilla/5.0" -o $z.zip "https://www.ti.com/lit/zip/$z"
done
unzip -o -q SLVMD40.zip -d lm66100
unzip -o -q SBVM783.zip -d tps7a0533
sha256sum SLVMD40.zip SBVM783.zip lm66100/LM66100_PSPICE_TRANS/LM66100_TRANS.lib tps7a0533/TPS7A0533P_TRANS.lib
