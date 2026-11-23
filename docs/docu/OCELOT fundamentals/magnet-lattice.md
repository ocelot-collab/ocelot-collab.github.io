---
sidebar_position: 5
title: MagneticLattice
description: MagneticLattice class
---

# [MagneticLattice](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/magnetic_lattice.py#L163) Class 

## Description

The [`MagneticLattice`](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/magnetic_lattice.py#L163) class 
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
- **method** (`dict`, optional): A dictionary specifying requested tracking methods for the lattice. If no method is provided, each element keeps its own family default transformation. A `"global"` entry applies a broad request to all element families, while specific class entries can be used for explicit per-family selection.
            
    Example:
                ```python
                method = {"global": TransferMap} # default first order transfer map
                lat = MagneticLattice(cell, method=method)
                # or
                method = {"global": SecondTM, Octupole: KickTM, Undulator: RungeKuttaTM}
                lat = MagneticLattice(cell, method=method)
                ```

    In this example:
            - Requests [`SecondTM`](../trasfer-maps/second-order.md) as the global tracking method.
            - Assigns `KickTM` explicitly for `Octupole` elements.
            - Assigns `RungeKuttaTM` explicitly for `Undulator` elements.

:::note
The `"global"` entry is permissive. If a family does not support the requested transformation, it may warn and keep its own family default transformation instead. Explicit family-specific requests are stricter and must be supported by that element wrapper.
:::

:::info
In order to avoid mistakes, the **start** and **stop** element must be different objects. 
It is also recommended to use the Marker element as both the **start** and **stop** element.

Example:
```python
m1 = Marker()
m2 = Marker()
cell = [m1, d, q, ... , m2, d10, qf10, ...]
lat = MagneticLattice(cell, start=m1, stop=m2, method={"global": SecondTM})
```
:::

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

The name of the method does not accurately reflect its functionality but is retained for legacy purposes. 
This method assigns specific transfer maps to each element in the sequence based on a `method` dictionary. 
Additionally, it calculates the total length `self.totalLen` of the lattice by summing the lengths of its elements.

```python
for i, element in enumerate(self.sequence):
    self.totalLen += element.l  # Accumulate the total length of the lattice
    tm_class_type = self.method.get(element.__class__)  # Get specific transfer map for element class
    if tm_class_type:
        element.set_tm(tm_class_type)  # Set the class-specific transfer map
    else:
        tm_class_type = self.method.get('global')  # Fallback to the global transfer map
        if tm_class_type:
            element.set_tm(tm_class_type)  # Set the global transfer map
```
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

Finds the drift elements in the sequence and returns them.

#### Returns:
- A list of drift elements.

---

### `rem_drifts(self)`

Removes repeated drift elements from the lattice.

---

### `save_as_py_file(self, file_name: str, tws0=None, remove_rep_drifts=True, power_supply=False)`

Saves the lattice to a Python file.

#### Arguments:
- **file_name** (`str`): The path and name of the Python file where the lattice will be stored.
- **tws0** ([`Twiss`](twiss.md), optional): A `Twiss` object. If provided, the Twiss parameters will be printed at the beginning of the lattice file.
- **remove_rep_drifts** (`bool`, optional): If `True`, removes repeated drift elements from the lattice.
- **power_supply** (`bool`, optional): If `True`, writes the power supply IDs into the file.

---

### `transfer_maps(self, energy, output_at_each_step: bool = False, start: E = None, stop: E = None)`

Calculates the transfer maps (first and second orders) for the entire lattice.

#### Arguments:
- **energy** (`float`): The initial electron beam energy in GeV.
- **output_at_each_step** (`bool`, optional): If `True`, returns the transfer maps at each step in the lattice.
- **start** ([`Element`](../elements/element.md), optional): The element to start from in the sequence.
- **stop** ([`Element`](../elements/element.md), optional): The element to stop at in the sequence.

#### Returns:
- The transfer maps (`B`, `R`, `T`) for the entire lattice or at each step if `output_at_each_step` is `True`.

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

### `periodic_twiss(self, tws=None)`

Calculates the periodic Twiss parameters for the lattice using transfer maps.

#### Arguments:
- **tws** ([`Twiss`](twiss.md), optional): A [`Twiss`](twiss.md) object. If provided, the initial Twiss parameters will be used.

#### Returns:
- The periodic Twiss parameters.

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
