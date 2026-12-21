---
sidebar_position: 5
title: MagneticLattice
description: Build a beamline, inspect its geometry and calculate optics and transfer maps at specific element positions.
---

# MagneticLattice

## Why do we need a MagneticLattice?

Suppose we want to know how the focusing strength of a quadrupole affects
the beam at a screen. We can start by writing down the elements in the
order the beam encounters them.

```python
import ocelot as ocl

d = ocl.Drift(l=1.0, eid="D")
q = ocl.Quadrupole(l=0.2, k1=1.0, eid="Q1")
screen = ocl.Marker(eid="SCREEN")

cell = (d, q, d, screen)
```

Here `cell` is an ordinary Python tuple. It describes a quadrupole with
one metre of free space on either side. The marker records the location
of the screen. We have yet to specify anything about the beam.

To use this beamline in a calculation, we build a lattice.

```python
lat = ocl.MagneticLattice(cell)
```

**`MagneticLattice` connects the sequence of elements to the physics
calculations.** It puts the elements in beam order, flattens any nested
sections and applies the tracking methods selected for each element.
Most beam dynamics functions in Ocelot take this lattice as their input.

![A drift, quadrupole, drift and screen form a lattice shared by Twiss, tracking and matching.](/img/magnetic-lattice-workflow.svg)

We can use the same `lat` to [calculate the optics](twiss.md),
[track a bunch](tracking.md) or [match the quadrupole strength](matcher.md).
During tracking, the [Navigator](navigator.md) uses the lattice to decide
where to take each step and where to apply physics processes.

## What does the lattice know about itself?

We can already inspect the beamline, even before we have a beam.

```python
print(lat.totalLen)                      # 2.2 metres
print(lat.find_indices(ocl.Quadrupole))  # [1]
print(lat.find_element_indices(d))       # [0, 2]
print(*lat.print_sequence(), sep="\n")
```

```text
id                length          start      end
D                 1.0             0.0        1.0
Q1                0.2             1.0        1.2
D                 1.0             1.2        2.2
SCREEN            0.0             2.2        2.2
```

The table gives distances along the reference trajectory in metres.
For the position and orientation of the elements in the laboratory,
use a [survey](survey.md). This distinction matters as soon as the
beamline bends.

```python
centres, exits = lat.survey()
print(exits[-1]["r_end"])  # [0.  0.  2.2] in metres
```

## Working with the lattice

Let us calculate the horizontal beta function at the screen for a 1 GeV
beam. We start with a waist in both planes and beta functions of 5 m.

```python
tws0 = ocl.Twiss(E=1.0, beta_x=5.0, beta_y=5.0)
tws = ocl.twiss(lat, tws0)
print(round(tws[-1].beta_x, 3))  # 3.821 m
```

What happens if we double the quadrupole strength?

```python
q.k1 = 2.0
tws = ocl.twiss(lat, tws0)
print(round(tws[-1].beta_x, 3))  # 2.193 m
```

The horizontal beta function at the screen has decreased. We could
change `q.k1` directly because `lat.sequence[1]` and `q` refer to the
same Python object. Ocelot rebuilds the affected maps when needed.
We only had to repeat the optics calculation.

To keep this setting for another session, save the elements and entrance
Twiss parameters to a Python file. The file defines `cell` and `twiss0`.

```python
lat.save_as_py_file("beamline.py", twiss0=tws0, remove_rep_drifts=False)
```

## Element faces and repeated placements

### One element, multiple positions

Ocelot has long allowed the same element object to appear several times
in a lattice. In fact, we have already used this feature.

```python
print(lat.sequence[0] is lat.sequence[2])  # True
```

Changing `d.l` would change **both** drifts. In a periodic structure we
can reuse a quadrupole in the same way, so that one strength setting
controls several magnets. Use separate objects if you want to adjust
them independently.

Now suppose we want to calculate the transport up to the **second**
drift. What would `lat.transfer_maps(energy=1.0, stop=d)` do?

In older code a lookup could silently select the first drift, 1 m into
the line. We wanted to reach 2.2 m. Today this call raises `ValueError`
and reports the two possible indices, `[0, 2]`. The beam passes through
both drifts in order, but a single endpoint needs a unique position.

### Observations

An `Observation` identifies where to evaluate a quantity or start or stop a
calculation. Every beamline element provides three properties that return immutable observations.

| Property | Position |
| --- | --- |
| `q.entrance` | Before the first map, even if it is an entrance edge |
| `q.centre` | Halfway through the body, after any entrance edge |
| `q.exit` | After the last map, including any exit edge |

For a shared element, count its occurrences from zero. The first drift
ends at 1 m, the quadrupole centre is at 1.1 m and the second drift ends
at 2.2 m.

```python
first = d.exit(occurrence=0)
second = d.exit(occurrence=1)

samples = ocl.twiss(lat, tws0, observations=[first, q.centre, second])
print([t.s for t in samples])  # [1.0, 1.1, 2.2]
```

If you know the element ID or the sequence index, you can also construct
an observation directly. All four expressions select the same position here.

```python
second = d.exit(occurrence=1)
assert second == ocl.Observation(d, "exit", occurrence=1)
by_id = ocl.Observation("D", "exit", occurrence=1)
by_index = ocl.Observation(2, "exit")
for point in (second, by_id, by_index):
    assert lat.resolve_observation(point) == (2, "exit")
```

The occurrence counts matches of the same object or of the specified ID.
Different objects can share an ID. An integer selector is an absolute
index in the flattened sequence. To inspect the possible indices, use
`lat.find_element_indices(d)`. To obtain the index of the second placement,
use `lat.resolve_element_index(d, occurrence=1)`.

A thin element's centre is its exit. Two consecutive thin elements can
have different optics at the same longitudinal coordinate, so their
order in the lattice matters. A thick `Matrix` supplies only the complete
map. Asking for its centre raises `ValueError` because its internal
transport is unknown.

### When do I need separate objects?

An observation lets us read the optics at a particular placement. Changing
the strength of a shared magnet still changes every placement. This matters
when a routine sets a device position or adjusts a magnet.

- Use a separate object for each selected BPM and corrector in `Orbit` and
  each corrector passed to `convert_cors2dipoles`. Give the devices unique
  IDs if you address response matrix rows or columns by name.
- `BunchCompressorUpdate` and `SectionTrack.bc_analysis()` need four distinct
  dipoles, each appearing once in the lattice. The drifts can still be shared.

A [survey branch](survey.md#machinelayout-class) or a
[matching reference](matching.md#parameters) only needs a position.
Use an observation to choose it.

## First-order transport and transfer maps

How does a small change in angle at the quadrupole exit affect the
horizontal position at the screen? The remaining section is a 1 m drift,
so a 1 mrad change in angle gives a 1 mm change in position.

```python
R = lat.first_order_transfer_matrix(energy=1.0, start=q.exit, stop=second)
print(R[0, 1])  # R12 = 1.0 m

B, R_map, T = lat.transfer_maps(energy=1.0, start=q.exit, stop=second)
print(R_map[0, 1])  # R12 = 1.0 m
```

The first call returns the 6 × 6 matrix used to propagate Twiss
parameters. The second returns the offset `B`, the linear coefficient
`R_map` and the quadratic coefficient `T` of the composed map.

### Why can the two matrices differ?

In a drift both matrices give the same answer. Now consider a horizontal
corrector followed by a drift and a sextupole. We use `SecondTM` to
include second-order effects.

```python
cor = ocl.Hcor(angle=0.001)
sex = ocl.Sextupole(l=0.2, k2=10.0)
line = ocl.MagneticLattice(
    [cor, ocl.Drift(l=1.0), sex],
    method={"global": ocl.SecondTM},
)

R = line.first_order_transfer_matrix(energy=1.0)
B, R_map, T = line.transfer_maps(energy=1.0)
print(R[1, 0])      # R21 = 0.0
print(R_map[1, 0])  # R21 = -0.0022 per metre
```

The corrector gives a particle a 1 mrad kick. It reaches the sextupole
about 1 mm off axis. At this offset the sextupole acts partly like a
quadrupole. This extra focusing is called **feed-down**.

`first_order_transfer_matrix()` multiplies the first-order element matrices
used in ordinary Twiss propagation. A centred sextupole has no linear
focusing in this calculation. `transfer_maps()` composes the polynomial
maps. The steering offset generated inside the section enters the
quadratic sextupole map and changes its linear response.

Try setting `cor.angle = 0.0` and repeating the two calculations. Both
values of R21 become zero.

| What do you need? | Call | Where to specify `energy` in GeV |
| --- | --- | --- |
| The 6 × 6 matrix for first-order optics | `lat.first_order_transfer_matrix()` | Lattice entrance |
| The offset, linear and quadratic coefficients | `lat.transfer_maps()` | Selected start |
| Only the linear coefficient of the polynomial map | `ocl.lattice_transfer_map(lat, energy=1.0)` | Selected start |

For an accelerating beamline, see the [RF example below](#energy-after-an-rf-cavity).

### Which boundaries are included?

Passing the same plain element for both boundaries includes the whole
element. Passing the same face twice gives the identity matrix and zero
transport distance. Reversing the order of the endpoints raises `ValueError`,
even if the longitudinal coordinates coincide.

```python
import numpy as np

full = lat.first_order_transfer_matrix(energy=1.0, start=q, stop=q)
faces = lat.first_order_transfer_matrix(energy=1.0, start=q.entrance, stop=q.exit)
np.testing.assert_allclose(full, faces)

same_face = lat.first_order_transfer_matrix(energy=1.0, start=q.exit, stop=q.exit)
np.testing.assert_array_equal(same_face, np.eye(6))
```

| Call | Default for plain elements |
| --- | --- |
| `transfer_maps`, `first_order_transfer_matrix`, `target_phase_advance` | Entrance of the start to exit of the stop |
| `twiss(..., observations=...)`, `state.twiss_at` | Element exit |
| `Navigator.add_physics_proc` | Entrance of each boundary |
| `Navigator.activate_apertures` | Include the start and exclude the stop |

---

## Constructor
[`ocl.MagneticLattice(sequence, start=None, stop=None, method=None)`](https://github.com/ocelot-collab/ocelot/blob/dev/ocelot/cpbd/magnetic_lattice.py)
#### Arguments:
- `sequence` is an iterable of elements. Ocelot flattens nested sequences before resolving positions.
- `start` accepts an element or an `Observation`. A plain element selects its entrance. Omit `start` to begin at the lattice entrance.
- `stop` accepts an element or an `Observation`. A plain element selects its exit. Omit `stop` to continue to the lattice end.
- **method** (`dict`, optional). Omitting it requests `{"global": TransferMap}`. A family that cannot use the global method falls back to its declared default. An entry keyed by an element class takes precedence and must be supported by that class. Use `method={}` to keep the maps already selected on individual elements.

```python
import ocelot as ocl

q2 = ocl.Quadrupole(l=0.2, k1=1.0, tm=ocl.SecondTM)
custom_lat = ocl.MagneticLattice([q2], method={})
assert isinstance(custom_lat.sequence[0].tms[0], ocl.SecondTM)
```

The sequence can reuse an element object. Plain `start` and `stop` elements
must each identify one placement. The range includes both elements in full.
Passing the same unique element twice selects that one element.

---

## Methods

### `get_sequence_part(self, start, stop)`

This method returns the elements traversed from `start` to `stop`. The
constructor uses the same range rules. A centre cut on a uniform drift,
quadrupole, sextupole, octupole, solenoid or corrector returns an independent
half-length copy. If the cut needs a map that a standalone element cannot
represent, use `transfer_maps` or `first_order_transfer_matrix` directly.

#### Arguments:
- `start` accepts an element, observation or `None` for the lattice entrance. An exit skips the start element.
- `stop` accepts an element, observation or `None` for the lattice end. An entrance excludes the stop element.

#### Returns:
- A sublist of elements from the sequence.

---

### `update_transfer_maps(self)`

Applies the method selections in `lat.method` to the elements in the sequence. The `lat.totalLen` property sums the current element lengths whenever it is read.

#### Returns:
- The updated `MagneticLattice` object.

---

### `__str__(self)`

Returns a string representation of the lattice, showing the total length and details of each element.

#### Returns:
- A string containing the total length and details of each element in the sequence.

---

### `find_indices(self, element)`

Finds the indices of elements in the sequence by their class type.

#### Arguments:
- **element** ([`Element`](../elements/element.md)): The class type of the element to search for.

#### Returns:
- A list of indices where the specified element type is found in the sequence.

---

### `find_drifts(self)`

Returns the first `Drift` of each length, comparing lengths in metres rounded to six decimal places.

#### Returns:
- A list of drift elements.

---

### `rem_drifts(self)`

Reuses the first `Drift` object of each exactly equal length at subsequent positions. The sequence retains every drift occurrence and its length.

---

### `save_as_py_file(self, file_name: str, twiss0=None, remove_rep_drifts=True, power_supply=False)`

Saves the lattice to a Python file.

#### Arguments:
- **file_name** (`str`): The path and name of the Python file where the lattice will be stored.
- **twiss0** ([`Twiss`](twiss.md), optional): A `Twiss` object. If provided, the Twiss parameters will be written at the beginning of the lattice file. The older keyword `tws0` is accepted as an alias.
- **remove_rep_drifts** (`bool`, optional): The default reuses the first drift of each exactly equal length, including in the live lattice. Use `False` to preserve separate drift objects.
- **power_supply** (`bool`, optional): If `True`, writes the power supply IDs into the file.

---

### `first_order_transfer_matrix(energy, start=None, stop=None)`

Returns a 6 × 6 matrix in Ocelot coordinates `(x, px, y, py, tau, p)`.
This is the first-order transport used by ordinary [Twiss propagation](twiss.md).
It excludes sextupole feed-down from a steered orbit, even with `SecondTM` tracking.

#### Energy after an RF cavity

Both methods take `energy` in GeV. Which value should you pass if the
section starts after an accelerating cavity?

- `first_order_transfer_matrix` takes the energy **at the lattice entrance**.
  Ocelot calculates the energy gain up to `start`.
- `transfer_maps` takes the energy **at the selected start**.
  Include the upstream energy gain yourself.

For example, a 100 MeV beam gains 50 MeV in an on-crest cavity. The drift
that follows sees a 150 MeV beam. Both calls below give the same drift matrix.

```python
import numpy as np
import ocelot as ocl

cavity = ocl.Cavity(l=0.4, v=0.05, phi=0.0, freq=1.3e9)
drift = ocl.Drift(l=2.0)
line = ocl.MagneticLattice([cavity, drift])

R = line.first_order_transfer_matrix(energy=0.10, start=drift.entrance)
B, R_map, T = line.transfer_maps(energy=0.15, start=drift.entrance)
np.testing.assert_allclose(R, R_map)
```

### `transfer_maps(self, energy, output_at_each_step=False, start=None, stop=None)`

Composes the element maps over the selected range. For zero input orbit, `B` is the exit orbit and `R` and `T` are the linear and quadratic coefficients for perturbations at the range entrance.

Both endpoints accept observations. For example, use
`lat.transfer_maps(energy=1.0, start=q.exit, stop=second)` in the [screen example](#first-order-transport-and-transfer-maps).
With `SecondTM`, a steering offset can change the downstream linear
coefficient through feed-down. Each partial quadratic map describes the
selected slice. Splitting a nonlinear element and composing truncated maps
can change the result relative to a single full-element map.

#### Arguments:
- `energy` is the reference energy in GeV **at the selected start**. At a cavity centre, include the energy gain from the first half.
- `output_at_each_step=True` returns the cumulative maps after every body and edge.
- `start` accepts an observation or a plain element for its entrance. The default is the lattice entrance.
- `stop` accepts an observation or a plain element for its exit. The default is the lattice end.

#### Returns:
The default result is `B, R, T` at the end of the selected range. For the cumulative maps after every sub-map, including entrance and exit maps, request the four lists below. The fourth list gives the distance in metres from the start of the selected range. Thin maps can share an `s` value.

```python
Bs, Rs, Ts, s = lat.transfer_maps(energy=1.0, output_at_each_step=True)
```

---

### `survey(self, X0=0, Y0=0, Z0=0, theta0=0, phi0=0, psi0=0)`

Performs a **3D geometric survey** of the reference trajectory using a recursive
vector/matrix formalism consistent with **MAD-8 survey conventions**.

The survey computes the global **positions and orientations** of the beamline
along the reference trajectory, taking into account element length, bending,
and tilt.

See also [`MachineLayout`](./survey.md) class


#### Arguments

- **X0** (`float`, optional)  
  Initial global X coordinate [m].

- **Y0** (`float`, optional)  
  Initial global Y coordinate [m].

- **Z0** (`float`, optional)  
  Initial global Z coordinate [m].

- **theta0** (`float`, optional)  
  Initial azimuth angle [rad].

- **phi0** (`float`, optional)  
  Initial elevation angle [rad].

- **psi0** (`float`, optional)  
  Initial roll angle around the local s-axis [rad].



#### Returns

The function returns **two lists of dictionaries**:

- **`mid_survey_data`**  
  Survey data evaluated at the geometric center of each element.  
  Intended mainly for inspection, tables, and diagnostics.

- **`end_survey_data`**  
  Survey data evaluated at the exit of each element.  
  Intended for plotting, connectivity, and layout construction.

Each dictionary contains, among others, the following fields:

- **`r_start`** — global position at the element entrance
- **`r_end`** — global position at the element exit
- **`W_start`** — rotation matrix at the element entrance
- **`W`** — rotation matrix at the survey record location
- **`X, Y, Z`** — scalar global coordinates (convenience)
- **`XPD, YPD, ZPD`** — direction cosines of the local s-axis
- **`element`** — reference to the corresponding lattice element


#### Notes

- The rotation matrix `W` maps vectors from the local element frame `(x, y, s)`
  to the global laboratory frame `(X, Y, Z)`: $\mathbf{v}_{\mathrm{global}} = W \, \mathbf{v}_{\mathrm{local}}$
  The columns of `W` have a direct geometric meaning:

    - `W[:, 0]` — local **x-axis** in global coordinates  
    - `W[:, 1]` — local **y-axis** in global coordinates  
    - `W[:, 2]` — local **s-axis**, i.e. the beam direction
- Element `tilt` represents a rotation around the local s-axis (MAD-8 convention).
- The survey is purely geometric and does not affect beam dynamics or tracking.

### `print_sequence(self, start=None, stop=None)`

Lists traversed lengths and positions in metres from the selected start. A centre boundary includes only the selected half of that element.

#### Arguments:
- `start` accepts an observation or a plain element for its entrance. The default is the lattice entrance.
- `stop` accepts an observation or a plain element for its exit. The default is the lattice end.

#### Returns:
- A list of strings with a header followed by one row per traversed element.

---

### `periodic_twiss(self, tws=None, *, reference_orbit=None)`

Calculates the periodic Twiss parameters for the lattice using transfer maps.

#### Arguments:
- **tws** ([`Twiss`](twiss.md), optional): Optional seed supplying the reference energy and emittances.
- **reference_orbit** (optional). Pass `"closed"` or a particle starting guess to match about a fixed-momentum transverse closed orbit. See [periodic optics](twiss.md).

#### Returns:
- One matched `Twiss` object at the lattice entrance. Use the module-level `periodic_twiss(lat)` when you need the propagated optics.

## Random magnet alignment errors

`errors_seed` updates the lattice in place and returns one record per sequence
position. Supply the exact element classes to seed. The `offset` value is the
Gaussian sigma in metres for each of two independent draws, `dx` and `dy`.
The `dtilt` value is the sigma in radians for mechanical roll. Draws are
truncated at two sigma. A zero sigma sets that component to zero. Other
families retain their alignment.

```python
import ocelot as ocl
from ocelot.cpbd.errors import errors_seed

q1 = ocl.Quadrupole(l=0.2, k1=1.0, eid="Q")
q2 = ocl.Quadrupole(l=0.2, k1=1.0, eid="Q")
lat = ocl.MagneticLattice([q1, ocl.Marker(), q2])
rms = {ocl.Quadrupole: {"offset": 100e-6, "dtilt": 0.0}}
lat, records = errors_seed(lat, rms, shared_groups=[(0, 2)])
assert records[0] == records[2]
assert records[1] is None
```

Here the two quadrupoles represent slices of one magnet. Omit `shared_groups`
to draw independently for each occurrence. Each record contains the absolute
`dx`, `dy`, and `dtilt` for that position. Look it up by zero-based sequence
index, including when several elements have the same ID. If a reused element
object needs different alignments, Ocelot copies it for those occurrences.
Subsequent strength changes on one copy affect only positions using that copy.

Use `apply_alignment_errors(other_lattice, records)` from `ocelot.cpbd.errors`
to replay the realization on a lattice with the same sequence order. A
`None` entry preserves the receiving element's alignment.

For MPI tracking, pass either the family configuration or the realized records
as `errors` to `track_nturns_mpi` on rank zero. Workers may leave `errors=None`.
When using `nsuperperiods`, supply one record per position in the expanded
lattice. Slice-group indices also refer to that expanded sequence.
