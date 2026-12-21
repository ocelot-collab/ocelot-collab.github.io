---
sidebar_position: 5
title: MagneticLattice
description: MagneticLattice class
---

# [MagneticLattice](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/magnetic_lattice.py#L169) Class

## Description

The [`MagneticLattice`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/magnetic_lattice.py#L169) class
represents a magnetic lattice, which is a sequence of elements forming a beamline. The lattice elements can include magnets, 
quadrupoles, undulators, and drifts, and they are used to model the trajectory and dynamics of a particle beam. 
This class allows for various operations like updating transfer maps, calculating lattice length, and finding specific 
elements within the lattice. It also provides functionality for calculating transfer maps and periodic Twiss parameters.

### Simplest Example of Use

```python
from ocelot import *
# Create elements of beamline
d = Drift(l=1)
q = Quadrupole(l=1, k1=1)

# Create your beamline - sequence of elements
cell = (d, q)

lat = MagneticLattice(cell)
```

---

## Constructor
```python
MagneticLattice(sequence, start=None, stop=None, method=None)
```
#### Arguments:
- `sequence` is an iterable of elements. Ocelot flattens nested sequences before resolving positions.
- `start` accepts an element or an `Observation`. A plain element selects its entrance. Omit `start` to begin at the lattice entrance.
- `stop` accepts an element or an `Observation`. A plain element selects its exit. Omit `stop` to continue to the lattice end.
- **method** (`dict`, optional). Omitting it requests `{"global": TransferMap}`. A family that cannot use the global method falls back to its declared default. An entry keyed by an element class takes precedence and must be supported by that class. Use `method={}` to keep the maps already selected on individual elements.

```python
import ocelot as ocl

q = ocl.Quadrupole(l=0.2, k1=1.0, tm=ocl.SecondTM)
lat = ocl.MagneticLattice([q], method={})
assert isinstance(lat.sequence[0].tms[0], ocl.SecondTM)
```

The sequence can reuse an element object. Plain `start` and `stop` elements
must each identify one placement. The range includes both elements in full.
Passing the same unique element twice selects that one element.

## Element faces and repeated placements

The properties `q.entrance`, `q.centre` and `q.exit` return immutable
`Observation` objects. The entrance precedes the first map, including any
entrance edge. The centre follows the entrance edge and half of the body.
The exit follows the final map, including any exit edge. A thin element's
centre is its exit. A thick `Matrix` has no defined centre map.

```python
import ocelot as ocl

d = ocl.Drift(l=1.0, eid="D")
q = ocl.Quadrupole(l=0.4, k1=1.2, eid="Q")
lat = ocl.MagneticLattice([d, q, d])
second = d.centre(occurrence=1)

assert lat.find_element_indices(d) == [0, 2]
assert lat.resolve_element_index(d, occurrence=1) == 2
assert lat.resolve_observation(second) == (2, "centre")
assert lat.resolve_observation(ocl.Observation(2, "centre")) == (2, "centre")
assert lat.resolve_observation(ocl.Observation("D", "centre", occurrence=1)) == (2, "centre")

R = lat.first_order_transfer_matrix(energy=1.0, start=q.exit, stop=second)
B, R_map, T = lat.transfer_maps(energy=1.0, start=q.exit, stop=second)
assert R[0, 1] == R_map[0, 1] == 0.5
```

An occurrence counts from zero among matches of the same Python object or
the supplied ID. An integer selector is an absolute sequence index. Distinct
objects can have the same ID. A missing or ambiguous selector raises
`ValueError`. Co-located thin elements retain their sequence order. Reversing
the order of the endpoints raises `ValueError`, even at the same distance.

Using the same plain element for both boundaries includes the whole element.
Two boundaries that resolve to the same face give the identity matrix and
zero transport distance. Both cases are shown here for the quadrupole above.

```python
import numpy as np

full = lat.first_order_transfer_matrix(1.0, start=q, stop=q)
np.testing.assert_allclose(full, lat.first_order_transfer_matrix(1.0, start=q.entrance, stop=q.exit))

same_face = lat.first_order_transfer_matrix(1.0, start=q.exit, stop=q.exit)
np.testing.assert_array_equal(same_face, np.eye(6))
```

| Call | Default for plain elements |
| --- | --- |
| `transfer_maps`, `first_order_transfer_matrix`, `target_phase_advance` | Entrance of the start to exit of the stop |
| `twiss(..., observations=...)`, `state.twiss_at` | Element exit |
| `Navigator.add_physics_proc` | Entrance of each boundary |
| `Navigator.activate_apertures` | Include the start and exclude the stop |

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
- **remove_rep_drifts** (`bool`, optional): If `True`, reuses equivalent drift definitions when exporting the sequence.
- **power_supply** (`bool`, optional): If `True`, writes the power supply IDs into the file.

---

### `first_order_transfer_matrix(energy, start=None, stop=None)`

Returns a 6 × 6 matrix in Ocelot coordinates `(x, px, y, py, tau, p)`.
This is the first-order transport used by ordinary [Twiss propagation](twiss.md).
It excludes sextupole feed-down from a steered orbit, even with `SecondTM` tracking.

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
`lat.transfer_maps(energy=1.0, start=q.exit, stop=second)` in the line above.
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
