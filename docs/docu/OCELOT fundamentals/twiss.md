---
sidebar_position: 9
title: Twiss  
description: Twiss class
---

# [Twiss](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/beam/core.py#L18) Class

## Description:
The [`Twiss`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/beam/core.py#L18) class serves as a container for Twiss parameters, which are used to describe the phase space properties of a beam in a storage ring or accelerator. The class supports the calculation of the Twiss parameters, tracking them through a lattice, and updating them as the beam passes through various optical elements.

### Attributes:
- **emit_x** (`float`): Horizontal beam emittance.
- **emit_y** (`float`): Vertical beam emittance.
- **emit_xn** (`float`): Normalized horizontal beam emittance.
- **emit_yn** (`float`): Normalized vertical beam emittance.
- **eigemit_1** (`float`): First eigen-emittance value.
- **eigemit_2** (`float`): Second eigen-emittance value.
- **beta_x** (`float`): Horizontal beta function.
- **beta_y** (`float`): Vertical beta function.
- **alpha_x** (`float`): Horizontal alpha function.
- **alpha_y** (`float`): Vertical alpha function.
- **gamma_x** (`float`): Horizontal gamma function.
- **gamma_y** (`float`): Vertical gamma function.
- **Dx** (`float`): Horizontal dispersion function.
- **Dy** (`float`): Vertical dispersion function.
- **Dxp** (`float`): Horizontal dispersion derivative.
- **Dyp** (`float`): Vertical dispersion derivative.
- **mux** (`float`): Horizontal phase advance.
- **muy** (`float`): Vertical phase advance.
- **E** (`float`): Energy of the beam (in GeV).
- **s** (`float`): Longitudinal position along the reference trajectory.
- **q** (`float`): Charge of the whole beam (in C).
- **x** (`float`): Mean horizontal position of the beam.
- **y** (`float`): Mean vertical position of the beam.
- **p** (`float`): Longitudinal momentum of the beam.
- **tau** (`float`): Longitudinal position.
- **xp** (`float`): Horizontal momentum.
- **yp** (`float`): Vertical momentum.
- **xx** (`float`): Moment of horizontal position squared.
- **xpx** (`float`): Cross-term of horizontal position and momentum.
- **pxpx** (`float`): Moment of horizontal momentum squared.
- **yy** (`float`): Moment of vertical position squared.
- **ypy** (`float`): Cross-term of vertical position and momentum.
- **pypy** (`float`): Moment of vertical momentum squared.
- **tautau** (`float`): Longitudinal position squared.
- **xy** (`float`): Cross-term between horizontal and vertical positions.
- **pxpy** (`float`): Cross-term between horizontal and vertical momenta.
- **xpy** (`float`): Cross-term between horizontal position and vertical momentum.
- **ypx** (`float`): Cross-term between vertical position and horizontal momentum.
- **pp** (`float`): Longitudinal momentum squared.
- **id** (`str`): Identifier for the Twiss instance.

### Methods:

#### `__init__(self, beam=None, **kwargs)`
- Initializes the Twiss parameters, either from a given `beam` (either a `Twiss` or `Beam` object) or through the keyword arguments provided.

#### `multiply_with_tm(self, tm: 'TransferMap', length)`
- Multiplies the current Twiss parameters with the transfer map (`tm`) and the length of the segment. Returns the updated Twiss parameters.

#### `track(R, tws0)`
- Tracks the Twiss parameters through a transfer matrix `R` using the initial Twiss parameters `tws0`. Returns the updated Twiss parameters.

#### `map_x_twiss(self, tm)`
- Maps the Twiss parameters using the transfer map `tm` and updates them based on the beam's energy.

#### `__str__(self)`
- Returns a string representation of the Twiss parameters.

#### `to_series(self) -> pd.Series`
- Converts the `Twiss` instance into a `pandas.Series` object for easy manipulation and analysis.

#### `from_series(cls, series: pd.Series)`
- Class method to create a `Twiss` instance from a `pandas.Series`.

---

# `twiss` and `periodic_twiss` functions

The two optics modes are explicit:

- [`twiss`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/optics.py#L270)
  propagates known initial Twiss parameters through a magnetic lattice.
- [`periodic_twiss`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/optics.py#L343)
  calculates a periodic initial solution and propagates it through the lattice.

Both return one `Twiss` object per requested longitudinal position, or a pandas
DataFrame when `return_df=True`.

## Parameters

- **lattice** ([`MagneticLattice`](magnet-lattice.md)): The lattice through
  which the optics are propagated.
- **tws0** ([`Twiss`](twiss.md)): Required by `twiss`. For
  `periodic_twiss`, it is optional and supplies values such as beam energy and
  emittance; its transverse Twiss parameters are replaced by the periodic
  solution.
- `nPoints` sets the number of longitudinal samples. By default the trace
  includes the entrance and each map boundary.
- `observations` selects one element face or a list of faces. Use this
  option on its own, without `nPoints` or `attach2elem`.
- **return_df** (`bool`, optional): Return a pandas DataFrame instead of a list.
- **attach2elem** (`bool` or iterable, optional): With `nPoints=None`, attach
  exit optics as `element.tws`. Every selected element instance must occur
  exactly once in the lattice. Reused instances are rejected because one
  attribute cannot describe several positions.

## Sampling element faces

```python
import ocelot as ocl

d = ocl.Drift(l=1.0)
q = ocl.Quadrupole(l=0.4, k1=1.2)
lat = ocl.MagneticLattice([d, q, d])
seed = ocl.Twiss(E=1.0, beta_x=2.0, beta_y=4.0)
where = [q.exit, q.entrance, d.centre(occurrence=1), q.exit]
points = ocl.twiss(lat, seed, observations=where)
assert points[0] is not points[3]
```

Both optics functions return independent samples in the requested order.
A plain element selects its exit. [Explicit faces](magnet-lattice.md#element-faces-and-repeated-placements)
distinguish thin maps at the same longitudinal position. `periodic_twiss`
still finds the periodic solution for the entire lattice. To sample a steered
trajectory use `reference_orbit=ocl.Particle()`. In coupled optics the
reported phase is a projection and can be undefined at a zero projection.

## Examples

```python
from ocelot.cpbd.beam import Twiss
from ocelot.cpbd.optics import periodic_twiss, twiss

lattice = MagneticLattice(sequence)

# Calculate and propagate periodic optics.
periodic = periodic_twiss(lattice)

# Supply the energy needed by a lattice containing cavities.
periodic_at_energy = periodic_twiss(lattice, Twiss(E=0.5), nPoints=100)

# Propagate known initial optics without solving a periodic problem.
tws0 = Twiss(beta_x=10.0, beta_y=7.0, alpha_x=-1.0, alpha_y=0.5)
propagated = twiss(lattice, tws0)
```

`twiss` requires positive `beta_x` and `beta_y`; a blank `Twiss()` is not an
implicit request for periodic optics.

## Unstable lattices

If either transverse plane has no strictly stable periodic solution,
`periodic_twiss` raises `UnstableLatticeError`. It does not print or log a
warning and does not return `None`.

```python
from ocelot.cpbd.optics import UnstableLatticeError, periodic_twiss

try:
    periodic = periodic_twiss(lattice)
except UnstableLatticeError as exc:
    print(f"Periodic optics are unavailable: {exc}")
```

Optimization code that deliberately explores unstable candidates can catch the
exception and convert it to a penalty. Use
`lattice.periodic_twiss(tws=seed)` when only the periodic initial `Twiss`
object, rather than its propagation through the lattice, is required.

### Optics about a tracked orbit

Use `twiss(..., reference_orbit=particle)` to transport a reference particle
through the active tracking maps and calculate optics for small deviations
about that trajectory. A zero launch still responds to upstream steering. A
sextupole then contributes focusing according to the separation between the
orbit and the magnet axis. Choose `SecondTM`, `KickTM`, or another nonlinear
model for elements whose feed-down you want to include. An active
`TransferMap` has a constant Jacobian.

```python
import ocelot as ocl

qf = ocl.Quadrupole(l=0.25, k1=1.8, dx=3e-4)
qd = ocl.Quadrupole(l=0.25, k1=-1.7)
sext = ocl.Sextupole(l=0.15, k2=40.0)
drift = ocl.Drift(l=0.7)
ring = ocl.MagneticLattice([qf, drift, sext, qd, drift],
                           method={ocl.Sextupole: ocl.KickTM})

seed = ocl.Twiss(E=1.0, beta_x=3.0, beta_y=2.0)
line_optics = ocl.twiss(ring, seed, reference_orbit=ocl.Particle(x=1e-3))
ring_optics = ocl.periodic_twiss(ring, seed, reference_orbit="closed")
entrance, exit = ring_optics[0], ring_optics[-1]
print(entrance.x, exit.x, entrance.beta_x, exit.beta_x)
```

Each Twiss sample carries the reference coordinates in `x, xp, y, yp, tau, p`
and the design reference energy in `E`. The particle's `px` and `py` map to
`xp` and `yp`. Specify the reference energy on the particle or the Twiss seed.
If both specify a nonzero energy, the values must agree. Beamline dispersion
is the transverse derivative along an entrance momentum perturbation,
normalized to the resulting local relative momentum deviation.

In a fixed-momentum ring, the solver finds a transverse orbit that repeats
after one turn at the chosen entrance `tau` and `p`. Use a `Particle` in
place of `"closed"` to supply these values and a transverse starting guess.
Longitudinal path length may accumulate over a turn. Rings requiring synchronous
six-dimensional RF closure lie outside this calculation.

The one-turn Jacobian determines the two transverse normal modes. For coupled
motion, `beta_x, alpha_x, beta_y, alpha_y` describe the projected ellipses,
and `mux, muy` follow the horizontal-like and vertical-like modes. Supply
`emit_x, emit_y` as the entrance mode emittances, or omit both to use equal
weights for optics alone. The solver raises `UnstableLatticeError` if the
map lacks two stable oscillatory modes. A truncated quadratic map linearized
off axis can have a small area error. The returned emittances follow that map.

`nPoints`, `return_df`, and `attach2elem` work as in the design workflow.
For the periodic entrance optics alone use
`ring.periodic_twiss(seed, reference_orbit="closed")`.
