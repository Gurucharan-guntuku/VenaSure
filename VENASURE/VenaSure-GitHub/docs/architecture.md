# System architecture and workflow

## Implemented data path

- Optical assembly: manually powered IR LED banks illuminate a phantom; the NoIR camera receives reflected light.
- Raspberry Pi 4B: Picamera2 captures 1280 × 960 RGB888 frames. OpenCV resizes and JPEG-encodes them at three streaming profiles. Python's ThreadingHTTPServer serves the browser and frames on loopback port 8765.
- Laptop: SSH local forwarding transports HTTP to the browser. The imaging console processes decoded pixels using canvas and embedded OpenCV.js. Images can be filtered and candidates displayed.
- Depth branch: browser retrieves balanced JPEG frames and measures local contrast; server can lock camera exposure, gain and white balance for a session.

## Technical flow

```mermaid
flowchart TD
    A[Acquire IR image] --> B[Resize and encode JPEG on Pi]
    B --> C[Decode in browser canvas]
    C --> D[Select region and analyse]
    D --> E{Quality acceptable?}
    E -->|No| F[Retake or adjust lighting]
    E -->|Yes| G[Grayscale and local background subtraction]
    G --> H[Multiscale Hessian dark-line response]
    H --> I[Check brighter neighbouring pixels]
    I --> J[Group and filter candidates]
    J --> K{Usable candidate?}
    K -->|No| L[Report no reliable candidate]
    K -->|Yes| M[Rank by response and shape]
    M --> N[Overlay candidate and contrast]
```

## Operator flow (phantom demonstration)

```mermaid
flowchart TD
   A[Position phantom under optical assembly] --> B[Turn on illumination manually]
   B --> C[Connect camera and open browser]
   C --> D[Adjust light and inspect feed]
   D --> E[Select imaging or depth test]
   E -->|Imaging| F[Enhance image and review candidate overlay]
   E -->|Depth| G[Lock camera and record measured reference depths]
   G --> H[Test a fresh phantom placement]
   H --> I[Report unique reference match or uncertainty]
   F --> J[Record observations]
   I --> J
```

## Interfaces

| Endpoint | Function (depth build) |
|---|---|
| GET / or /depth | Phantom depth test |
| GET /viewer | Imaging console |
| GET /detail.jpg | 1280 × 960 JPEG |
| GET /balanced.jpg | 960 × 720 JPEG |
| GET /fast.jpg | 640 × 480 JPEG |
| POST /lock | Lock camera settings and return a session token |

The previous precision build serves the imaging console at / and does not include the depth endpoint or camera-session lock. The supplied engineering slide deck describes the shared imaging path. There is no GPIO driver, pressure ADC reading, heater or motor actuation in these builds.
