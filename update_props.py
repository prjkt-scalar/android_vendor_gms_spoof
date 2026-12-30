#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Project 404
# SPDX-FileCopyrightText: 2026 The Scalar Project
# SPDX-License-Identifier: Apache-2.0

import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

CONFIG = Path(__file__).parent / "CertifiedPropsOverlay/res/values/config.xml"
FLASH_URL = "https://flash.android.com/"
BUILDS_URL = "https://content-flashstation-pa.googleapis.com/v1/builds"


def fetch(url):
    with urlopen(Request(url, headers={"Referer": FLASH_URL}), timeout=30) as r:
        return r.read().decode()


xml = CONFIG.read_text()
device = re.search(r'"cert_device".*>(.*)<', xml).group(1)
key = re.search(r"AIza[\w-]{35}", fetch(FLASH_URL)).group()
builds = json.loads(fetch(f"{BUILDS_URL}?product={device}_beta&key={key}"))["flashstationBuild"]

# Canary ids carry the patch level: canary-202612 is 2026-12-05
canary, build = max((b["previewMetadata"]["id"], b) for b in builds
                    if b.get("previewMetadata", {}).get("canary"))
year, month = re.fullmatch(r"canary-(\d{4})(\d{2})", canary).groups()

props = {
    "cert_fp": f"google/{device}_beta/{device}:CANARY/{build['releaseCandidateName']}/"
               f"{build['buildId']}:user/release-keys",
    "cert_spl": f"{year}-{month}-05",
}
for name, value in props.items():
    xml = re.sub(rf'("{name}".*>).*(<)', rf"\g<1>{value}\g<2>", xml)
CONFIG.write_text(xml)
