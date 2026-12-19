# Alternator wiring

The VW alternator has a built-in regulator. It needs three connections: the main output, the warning-lamp wire and a ground. **Check each one on your alternator before connecting it.** VW used more than one plug type on these Valeo units.

## Connections

| Alternator terminal | Goes to | Notes |
|---|---|---|
| **B+** (threaded stud on the back, under the rubber boot) | Battery positive, via the car's existing heavy alternator cable | Cable sized for 90 A: at least 10 mm², or 16 mm² for a long run. Fit a fuse or fusible link near the battery, around 100–125 A |
| **D+ / L** (warning-lamp terminal, in the plug) | The car's existing D+ wire, which runs to the charge warning lamp | The lamp current excites the alternator. With no lamp, or with an LED that draws too little current, it may not start charging. Use a 2 W bulb, or a 2 W / ~100 Ω resistor across an LED |
| **DFM** (if the plug has a second pin) | Leave unconnected | This is a load-monitor signal for the VW engine computer. The 924 doesn't use it |
| **Ground** | Engine block | **Fit a dedicated ground strap.** See below |

## Ground: important with printed spacers

An alternator normally grounds through its mounting lugs into the engine. In this build the lugs sit on **PETG, and later PA6-CF, spacers**. Both are effectively insulators: the carbon fibre in PA6-CF won't give a reliable electrical path.

So:
- Run a ground strap, **at least 10 mm²** (the same size as the B+ cable), from an alternator case bolt or the ground tab to the engine block.
- Without it, charging current would find its own way back, through the long M8 bolt, the bearings or the belt-side metal. You'd get low charging voltage, a flickering lamp, or damaged bearings.

## Checks after fitting

1. **Ignition on, engine off:** the charge lamp lights.
2. **Engine running:** the lamp goes out.
3. **At the battery:** about 13.8–14.6 V at fast idle, with the headlights on and off.
4. **Voltage drop:**
   - between the alternator case and the battery negative, engine running with lights on: below 0.2 V;
   - between the B+ stud and the battery positive: below 0.5 V.

To confirm on the alternator itself: the plug type (one pin = D+ only; two pins = D+ and DFM), and the B+ stud size (M6 or M8) for the ring terminal.
