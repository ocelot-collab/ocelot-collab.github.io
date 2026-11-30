---
sidebar_position: 10
title: Beam Analysis
description: Beam Analysis
---

# Beam modulation diagnostics

`BeamAnalysis(filename)` measures a modulated bunch at each sampling position. The analysis window extends `nlambdas * lambda_mod` on either side of the mean arrival-time coordinate $\tau$. The defaults are four wavelengths on each side and a modulation wavelength of 1 µm. Choose a wavelength and a particle count that resolve the modulation in this window.

The fit models the dimensionless relative energy deviation as
$p(\tau)=A\sin(2\pi\tau/\lambda_{\rm mod}+\phi)+d+g\tau$.
A separate Fourier calculation uses the longitudinal density in the same window, smoothed with an rms width of $\lambda_{\rm mod}/5$, to obtain the bunching factor.

`finalize()` writes seven rows of whitespace-separated numbers. Each column corresponds to one call to `apply()`.

| Row | Attribute | Observable | Unit |
| --- | --- | --- | --- |
| 1 | `s` | Lattice position | m |
| 2 | `p` | Fitted energy-modulation amplitude $A$ | dimensionless |
| 3 | `phi` | Fitted phase $\phi$ | rad |
| 4 | `energy` | Reference energy of the particle array | GeV |
| 5 | `bunching` | Bunching factor at the modulation wavelength | dimensionless |
| 6 | `sigma_x` | Horizontal rms beam size in the analysis window | m |
| 7 | `sigma_y` | Vertical rms beam size in the analysis window | m |

This example recovers an imposed energy modulation from particles distributed over eight wavelengths.

```python
import numpy as np
from ocelot.cpbd.beam import ParticleArray
from ocelot.cpbd.physics_proc import BeamAnalysis

analysis = BeamAnalysis("beam_analysis_results.txt")
beam = ParticleArray(n=8192)
beam.E = 0.13
beam.q_array[:] = 250e-12 / beam.n
beam.tau()[:] = np.linspace(-4e-6, 4e-6, beam.n, endpoint=False)
rng = np.random.default_rng(42)
beam.p()[:] = (1e-3 * np.sin(2 * np.pi * beam.tau() / analysis.lambda_mod + 0.2)
               + 2e-4 + 50 * beam.tau() + rng.normal(0, 1e-6, beam.n))
analysis.apply(beam, dz=0)
analysis.finalize()
np.testing.assert_allclose(analysis.p, [1e-3], rtol=1e-3)
```
