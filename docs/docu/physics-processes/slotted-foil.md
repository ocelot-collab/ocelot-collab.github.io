---
sidebar_position: 5
title: Slotted Foil 
description: Slotted Foil class 
---

# [Slotted Foil](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L426) Class

This section provides documentation for the [`SlottedFoil`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L426) class, which simulates the scattering of particles by a slotted foil. The class calculates the scattering angle and applies the effect to the particle array.

---

## SlottedFoil Class

The `SlottedFoil` class models a slotted foil that scatters particles. It calculates the scattering angle of particles passing through the foil and applies the effect to the particle array. The foil is defined by its thickness and material properties, as well as its slot positions in the horizontal and vertical planes.

### Parameters:
- **dx** (`float`): The thickness of the foil in micrometers (µm).
- **X0** (`float`): The radiation length of the foil material in centimeters (cm).
- **xmin** (`float`): The left position of the foil slot in meters (m). Default is `-np.inf`.
- **xmax** (`float`): The right position of the foil slot in meters (m). Default is `np.inf`.
- **ymin** (`float`): The lower position of the foil slot in meters (m). Default is `-np.inf`.
- **ymax** (`float`): The upper position of the foil slot in meters (m). Default is `np.inf`.
- **step** (`int`): The step size used in the `PhysProc` base class (default is `1`).

### Methods:

#### `__init__(self, dx, X0, xmin=-np.inf, xmax=np.inf, ymin=-np.inf, ymax=np.inf, step=1)`
Constructor to initialize the `SlottedFoil` class with default or user-specified values for the foil thickness, radiation length, slot positions, and step size.

#### `scattered_particles(self, p_array)`
Selects particles that cross foil material. A particle scatters when its horizontal or vertical coordinate lies strictly outside the corresponding slot bounds. A particle on a boundary clears that edge.

#### `get_scattering_angle(self, p_array)`
Calculates the root mean square (rms) scattering angle for the particles based on their energy. The formula used for the scattering angle comes from the Review of Particle Physics (https://pdg.lbl.gov).

#### `apply(self, p_array, dz)`
Applies the scattering effect to the particle array (`p_array`). It calculates the scattering angle using a normally distributed angle and a uniformly distributed azimuth for particles that hit material. The kick changes their horizontal and vertical momentum coordinates.

---

## Check which particles hit the foil

```python
import numpy as np
from ocelot.cpbd.beam import ParticleArray
from ocelot.cpbd.physics_proc import SlottedFoil

beam = ParticleArray(n=3)
beam.E = 0.13  # GeV
beam.x()[:] = [0, 1e-3, 1.1e-3]
foil = SlottedFoil(dx=10, X0=20, xmin=-1e-3, xmax=1e-3)
np.testing.assert_array_equal(foil.scattered_particles(beam), [2])
```

In a tracking lattice, register the foil once at its longitudinal position, using a unique marker as both ends of the process.
