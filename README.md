# VenaSure

**Near-infrared vein visualization and phantom-based depth calibration prototype**

Guntuku Gurucharan | 2nd-year MBBS | AIIMS Raipur

## Problem statement

Smart systems for blood collection in paediatric patients where veins are difficult to find.

VenaSure explores affordable, non-contact near-infrared imaging with Raspberry Pi and a NoIR camera. It displays an enhanced view and highlights candidate dark linear structures for operator review. A separate experimental interface tests whether measured contrast can distinguish known depths in a six-tube phantom.

**Research / hackathon demonstration only. Not a medical device cleared for clinical use. Do not use for needle guidance or patient care.**

## What is in this repository

| Path | Purpose |
|---|---|
| `src/__main__.py` | Exact Python server from the latest depth build |
| `src/index.html` | Original, decompressed browser application, with inline CSS, JavaScript, assets and bundled OpenCV |
| `src/depth.html` | Phantom calibration and reference-matching interface |
| `legacy/precision_server.py` | Previous precision-viewer Python server; shares the same imaging HTML |
| `release/` | Original runnable Python ZIP applications |
| `build.py` | Rebuild either executable from readable sources |
| `requirements.txt` | Python dependency names |
| `hardware/` | Component inventory and conceptual electrical topology |
| `docs/` | Architecture, processing flow, phantom protocol and roadmap |
| `tests/` | Source/package integrity checks (no hardware required) |

## Run the latest build

On Raspberry Pi OS with the IMX219 NoIR camera attached, install the distribution-provided camera and OpenCV packages if necessary:

```bash
sudo apt update
sudo apt install python3-picamera2 python3-opencv
rpicam-hello -n -t 5000
```

Copy `release/VenaSure-Depth.pyz` to the Pi home directory. Example from a laptop (adjust username/hostname to match your Pi):

```bash
scp release/VenaSure-Depth.pyz guru@venasure.local:~/
ssh -t -L 8765:127.0.0.1:8765 guru@venasure.local "python3 ~/VenaSure-Depth.pyz"
```

On the laptop open <http://127.0.0.1:8765> for the phantom depth interface, or <http://127.0.0.1:8765/viewer> for the imaging console. The server binds to loopback, not a public network interface. Keep the SSH session open. Stop with Ctrl+C. Close any existing camera application/server before launch. The optional `--take-over` flag attempts to terminate a specific older desktop viewer owned by the same user; it does not stop an existing HTTP server.

For the older precision-only build, launch `VenaSure-Precision(1).pyz` in the same way; its imaging page is at `/`.

### Build from source

From the repository directory:

```bash
python3 build.py
python3 -m unittest discover -s tests -v
```

Generated archives go in `dist/`. Do not run the extracted Python server directly: it reads its HTML assets from the runnable ZIP application. Raspberry Pi OS's system Python is recommended for Picamera2 integration.

## Current status

| Feature | State |
|---|---|
| Live camera acquisition and browser viewer | Implemented in supplied code |
| Original and enhanced image display, capture and analysis | Implemented in supplied code |
| Candidate detection / ranking | Implemented computer vision heuristics, not a trained clinical AI model |
| Contrast-based phantom depth matching | Experimental implementation; needs measured calibration and independent testing |
| Independent LED sequencing / differential illumination | Planned; no GPIO path in current server; LEDs are manually powered together |
| Pressure sensing / controlled tourniquet | Planned, not connected to this software |
| Coin vibration motor | Planned, not implemented |
| Micro-warming pad and temperature monitoring | Planned, not implemented |
| Clinical vein depth or successful cannulation prediction | Not established |

## Software architecture

```mermaid
flowchart LR
  LED[IR LED banks] --> PH[Phantom]
  PH --> CAM[IMX219 NoIR]
  CAM --> PI[Pi 4B · Picamera2]
  PI --> HTTP[Python HTTP · JPEG encoding]
  HTTP -->|SSH tunnel| WEB[Laptop browser]
  WEB --> CV[OpenCV.js candidate analysis]
  WEB --> DEP[Phantom contrast matching]
```

See [architecture and workflow](docs/architecture.md), [depth experiment](docs/phantom-depth.md), [component inventory](hardware/components.md), and [future roadmap](docs/roadmap.md). The supplied engineering diagrams are also included as editable PowerPoint slides.

## Safety, data and attribution

Use the prototype on a non-biological phantom. Near-infrared light can be invisible; avoid direct eye exposure, manage heat and current, and do not treat a diffuser as an optical safety certification. Never connect a pressure or heating actuator to a person using this prototype. No patient records or new patient photos are included; the original viewer contains bundled demonstration images. Review the provenance of embedded demo assets and third-party redistribution terms before making the repository public.

Third-party notices extracted from the supplied viewer are in `THIRD_PARTY_NOTICES.txt`; the original notices also remain embedded in its HTML. No project-wide open-source license is assigned without the author's approval.
