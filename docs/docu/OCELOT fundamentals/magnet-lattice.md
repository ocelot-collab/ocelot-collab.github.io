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
class MagneticLattice:
    def __init__(self, sequence, start: E = None, stop: E = None, method=None):
        ...
```
#### Arguments:
- **sequence** (`list`): A list of elements that form the lattice.
- **start** ([`Element`](../elements/element.md), optional): The first element of the lattice. If `None`, the lattice starts with the first element of the sequence.
- **stop** ([`Element`](../elements/element.md), optional): The last element of the lattice (included). If `None`, the lattice stops with the last element of the sequence.
- **method** (`dict`, optional). Omitting it requests `{"global": TransferMap}`. A family that cannot use the global method falls back to its declared default. An entry keyed by an element class takes precedence and must be supported by that class. Use `method={}` to keep the maps already selected on individual elements.

```python
import ocelot as ocl

q = ocl.Quadrupole(l=0.2, k1=1.0, tm=ocl.SecondTM)
lat = ocl.MagneticLattice([q], method={})
assert isinstance(lat.sequence[0].tms[0], ocl.SecondTM)
```

The sequence may reuse an element object. Each explicit `start` or `stop` must identify a unique occurrence by object identity. The range includes both endpoints. Passing the same unique element as both boundaries selects that element alone. To inspect repeated occurrences, use `lat.find_element_indices(element)` for all sequence indices or `lat.resolve_element_index(element, occurrence=n)` for the zero-based occurrence number `n`.

---

## Methods

### `get_sequence_part(self, start: E, stop: E)`

This method gets a part of the lattice sequence starting from `start` to `stop`.

#### Arguments:
- **start** ([`Element`](../elements/element.md)): The element where the sequence starts.
- **stop** ([`Element`](../elements/element.md)): The element where the sequence ends (included **stop** element).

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

### `transfer_maps(self, energy, output_at_each_step: bool = False, start: E = None, stop: E = None)`

Composes the element maps over the selected range. For zero input orbit, `B` is the exit orbit and `R` and `T` are the linear and quadratic coefficients for perturbations at the range entrance.

#### Arguments:
- **energy** (`float`): The initial electron beam energy in GeV.
- **output_at_each_step** (`bool`, optional): If `True`, returns the transfer maps at each step in the lattice.
- **start** ([`Element`](../elements/element.md), optional): The element to start from in the sequence.
- **stop** ([`Element`](../elements/element.md), optional): The element to stop at in the sequence.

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

### `print_sequence(self, start: E = None, stop: E = None)`

Prints the sequence of elements in the lattice, including their lengths and start/end positions.

#### Arguments:
- **start** ([`Element`](../elements/element.md), optional): The element to start from in the sequence.
- **stop** ([`Element`](../elements/element.md), optional): The element to stop at in the sequence.

#### Returns:
- A list of strings representing the sequence of elements.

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
