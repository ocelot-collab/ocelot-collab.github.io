---
sidebar_position: 8
title: Aperture Classes 
description: Documentation about apertures 
---

# Aperture Classes 

## Activating lattice apertures

An `Aperture` element describes the opening at one position. Before tracking,
call [`Navigator.activate_apertures()`](../OCELOT%20fundamentals/navigator.md#activate_aperturesself-startnone-stopnone)
to register the cuts. A rectangular opening uses `RectAperture` and an
elliptical opening uses `EllipticalAperture`. The half-widths `xmax` and
`ymax` and the centre offsets `dx` and `dy` are in metres.

```python
import ocelot as ocl

d = ocl.Drift(l=1.0, eid="D")
ap1 = ocl.Aperture(xmax=0.005, ymax=0.003, eid="A1")
ap2 = ocl.Aperture(xmax=0.004, ymax=0.002, type="ellipt", eid="A2")
end = ocl.Marker(eid="END")
lat = ocl.MagneticLattice((d, ap1, end, d, ap2))

navi = ocl.Navigator(lat)
navi.activate_apertures(start=ap1, stop=end)
assert [proc.start_elem for proc in navi.get_phys_procs()] == [ap1]
```

The range includes `start` and excludes `stop`. Here the marker selects the
end of the range just before the second drift. To activate both apertures,
use `navi.activate_apertures()` instead on a fresh navigator.

Reusing `d` is valid. Passing it as a plain boundary raises `ValueError`
because it identifies two positions. Use the marker `end` or specify
`stop=d.entrance(occurrence=1)` for the entrance of the second drift.

The same aperture object can also occur more than once. To activate just
its second placement, pass `start=ap.entrance(occurrence=1)` and
`stop=ap.exit(occurrence=1)`. Without an explicit selection a repeated
aperture raises `ValueError`, even when only one occurrence lies in the
range. Distinct objects can share an ID. If a location is missing or
ambiguous, the navigator leaves existing processes unchanged.

---

## [PhaseSpaceAperture](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L265) Class

The `PhaseSpaceAperture` class cuts the beam in the longitudinal, horizontal, and vertical directions based on specified parameters.

### Parameters:
- **longitudinal** (`bool`): If `True`, cuts the beam in the longitudinal direction (default is `True`).
- **vertical** (`bool`): If `True`, cuts the beam in the vertical direction (default is `False`).
- **horizontal** (`bool`): If `True`, cuts the beam in the horizontal direction (default is `False`).
- **taumin** (`float`): Minimum longitudinal value in [rms] from the center of mass (default is -5).
- **taumax** (`float`): Maximum longitudinal value in [rms] from the center of mass (default is 5).
- **xmin** (`float`): Minimum horizontal value in [rms] from the center of mass (default is -5).
- **xmax** (`float`): Maximum horizontal value in [rms] from the center of mass (default is 5).
- **ymin** (`float`): Minimum vertical value in [rms] from the center of mass (default is -5).
- **ymax** (`float`): Maximum vertical value in [rms] from the center of mass (default is 5).

### Methods:

#### `__init__(self, step=1)`
Constructor to initialize the `PhaseSpaceAperture` class with default or user-specified values.

#### `apply(self, p_array, dz)`
Applies the aperture cut to the particles in the phase space. It deletes particles that fall outside the specified longitudinal, horizontal, and vertical apertures.

---

## [RectAperture](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L327) Class

The `RectAperture` class cuts the beam in the horizontal and/or vertical direction based on rectangular apertures.

### Parameters:
- **xmin** (`float`): Minimum horizontal plane in [m] (default is `-np.inf`).
- **xmax** (`float`): Maximum horizontal plane in [m] (default is `np.inf`).
- **ymin** (`float`): Minimum vertical plane in [m] (default is `-np.inf`).
- **ymax** (`float`): Maximum vertical plane in [m] (default is `np.inf`).

### Methods:

#### `__init__(self, xmin=-np.inf, xmax=np.inf, ymin=-np.inf, ymax=np.inf, step=1)`
Constructor to initialize the `RectAperture` class with default or user-specified values.

#### `apply(self, p_array, dz)`
Applies the rectangular aperture cut to the particles. It deletes particles that are outside the specified horizontal and vertical ranges.

---

## [EllipticalAperture](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L360) Class

The `EllipticalAperture` class cuts the beam based on an elliptical aperture with semi-axes `xmax` and `ymax`.

### Parameters:
- **xmax** (`float`): Horizontal semi-axis in [m] (default is `np.inf`).
- **ymax** (`float`): Vertical semi-axis in [m] (default is `None`, in which case `ymax` equals `xmax`, creating a circular aperture).
- **dx** (`float`): Offset in the horizontal direction in [m] (default is 0.0).
- **dy** (`float`): Offset in the vertical direction in [m] (default is 0.0).

### Methods:

#### `__init__(self, xmax=np.inf, ymax=None, dx=0.0, dy=0.0, step=1)`
Constructor to initialize the `EllipticalAperture` class with default or user-specified values.

#### `apply(self, p_array, dz)`
Applies the elliptical aperture cut to the particles. It deletes particles that are outside the specified elliptical region.

---

## Summary

- The `PhaseSpaceAperture` class is used for cutting the beam in the longitudinal, horizontal, or vertical directions based on the specified RMS values.
- The `RectAperture` class cuts the beam in horizontal and vertical directions using rectangular boundaries.
- The `EllipticalAperture` class cuts the beam based on an elliptical aperture, with optional offset in the horizontal and vertical directions.