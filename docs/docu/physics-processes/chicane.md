---
sidebar_position: 11
title: Chicane
description: Chicane class
---

# Thin chicane

`Chicane(r56, t566=0.0)` applies a lumped longitudinal transport map. At each invocation the arrival-time coordinate changes by

$$
\tau_{\rm out}-\tau_{\rm in}=R_{56}p+T_{566}p^2,
\qquad p=\frac{E-E_0}{p_0 c}.
$$

Both coefficients are in metres, and positive $\tau$ denotes later arrival. The map preserves each particle's energy. An incoming correlation between $p$ and $\tau$ can therefore shorten or lengthen the bunch. For a linear chirp $p=h\tau$ and $T_{566}=0$, the correlated part of the outgoing bunch length scales with $|1+R_{56}h|$.

The coefficients describe the full chicane. Each call to `apply` applies the full map regardless of `dz`. For a lumped map in a lattice, register the process with the same unique marker as its start and end. Use a lattice of bending magnets for transverse optics or for a CSR trajectory.

```python
import numpy as np
import ocelot as ocl
from ocelot.cpbd.physics_proc import Chicane

beam = ocl.ParticleArray(n=2)
beam.E = 0.13  # GeV
beam.p()[:] = [-0.01, 0.01]
chicane = Chicane(r56=0.10)
chicane.apply(beam, dz=0.0)
np.testing.assert_allclose(beam.tau(), [-1e-3, 1e-3])  # metres
np.testing.assert_allclose(beam.p(), [-0.01, 0.01])

marker = ocl.Marker(eid="compressor")
lat = ocl.MagneticLattice([ocl.Drift(l=0.5), marker, ocl.Drift(l=0.5)])
nav = ocl.Navigator(lat)
nav.add_physics_proc(Chicane(r56=0.10), marker, marker)
```
