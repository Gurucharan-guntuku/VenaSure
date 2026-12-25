# Optical and electrical topology

![Conceptual hardware topology](topology.png)

This is a conceptual connection map, not an as-built wiring diagram. The final hardware wiring must be checked against the physical prototype. No GPIO numbering or measured circuit values were supplied.

The camera connects via the Pi CSI ribbon. IR LEDs are manually illuminated in the demonstrated build. Each parallel LED branch needs an appropriately sized series resistor. If switching with a MOSFET later, use an appropriate supply/current budget, a suitable driver or logic-level MOSFET and verify its on-state at the actual gate voltage. Do not assume a Pi GPIO can directly supply an LED bank. Verify polarity, rail continuity, current, thermal behavior and common ground before powering any switched assembly.

Pressure, warming and motor paths shown in the roadmap are not wired or controlled by the present software.
