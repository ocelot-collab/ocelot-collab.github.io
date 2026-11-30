---
sidebar_position: 2
title: Space Charge 3D
description: Space Charge class
---


# [SpaceCharge](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/sc.py#L78) Class

The [`SpaceCharge`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/sc.py#L78)  class models the space charge forces in a particle beam by solving the Poisson equation in the bunch frame.
Then the Lorentz transformed electromagnetic field is applied as a kick in the laboratory frame.
For the solution of the Poisson equation we use an integral representation of the electrostatic potential
by convolution of the free-space Green's function with the charge distribution.
The convolution equation is solved with the help of the Fast Fourier Transform (FFT). The same algorithm for
solution of the 3D Poisson equation is used, for example, in ASTRA.

### Parameters:
- **step** (`int`): Step size used in unit steps. Default is `1`.
- **nmesh_xyz** (`list`): Defines the number of mesh points in each dimension for the 3D mesh. Default is `[63, 63, 63]`.
- **low_order_kick** (`bool`): Stored for compatibility (default `True`). The current solver uses the same kick for either value.
- **random_mesh** (`bool`): If `True`, the solver randomizes the mesh extent and offset on each field evaluation. Default is `False`.
- **random_seed** (instance attribute): Preparation seeds NumPy’s global random-number generator with `10` by default, including when `random_mesh=False`. Set `sc.random_seed` on the instance before registering it with the navigator. Use an integer for a chosen seed or `None` to preserve the current generator state. The constructor ignores a `random_seed` keyword.

### Methods:

#### `__init__(self, step=1, **kwargs)`
Constructor to initialize the `SpaceCharge` class with the specified parameters. It accepts the mesh dimensions and randomization flag as keywords.

#### `prepare(self, lat)`
Prepares the simulation by checking the step size and applying the instance’s random seed.

#### `sym_kernel(self, ijk2, hxyz)`
Computes the symmetric kernel for the 3D Poisson equation solution using the convolution method. The kernel is used to calculate the electrostatic potential in the beam.

#### `potential(self, q, steps)`
Solves the Poisson equation for the electrostatic potential in the beam, given the charge distribution (`q`) and step sizes (`steps`). This method uses the Fast Fourier Transform (FFT) for efficient computation.

#### `el_field(self, X, Q, gamma, nxyz)`
Calculates the electric field in the rest frame of the bunch by using a 3D interpolation method. The result is Lorentz transformed to the laboratory frame.

#### `apply(self, p_array, zstep)`
Applies the space charge kick to the particle array (`p_array`) over a given path length (`zstep`). The method computes the electric field and updates the particle momenta according to the space charge forces.

#### `__repr__(self) -> str`
Returns a string representation of the `SpaceCharge` class, including key parameters like step size, mesh resolution, and randomization settings.

---

## Comparing the projected beta functions

Track two copies of a 130 MeV electron bunch through the same quadrupoles. Both runs sample the bunch at the same longitudinal positions. The plotted beta functions come from the tracked particle moments.

```python
import matplotlib.pyplot as plt
import numpy as np
import ocelot as ocl
from ocelot.gui.accelerator import plot_API

np.random.seed(42)
beam = ocl.generate_parray(
    tws=ocl.Twiss(E=0.13, beta_x=5, beta_y=5, emit_x=2e-9, emit_y=2e-9),
    charge=250e-12, sigma_tau=1e-4, sigma_p=1e-4, chirp=0,
    nparticles=30_000,
)
assert beam.E == 0.13

start, end = ocl.Marker(), ocl.Marker()
d = ocl.Drift(l=1.0)
qf = ocl.Quadrupole(l=0.2, k1=2.0)
qd = ocl.Quadrupole(l=0.2, k1=-2.0)
lat = ocl.MagneticLattice([start, d, qf, d, qd, d, end])

fig, (ax_x, ax_y) = plot_API(lat, add_extra_subplot=True, figsize=(8, 6))
for label, process in [
    ("Without space charge", ocl.EmptyProc()),
    ("With space charge", ocl.SpaceCharge(nmesh_xyz=[31, 31, 31])),
]:
    navi = ocl.Navigator(lat, unit_step=0.1)
    navi.add_physics_proc(process, start, end)
    optics, _ = ocl.track(lat, beam.copy(), navi, print_progress=False)
    positions = [tw.s for tw in optics]
    ax_x.plot(positions, [tw.beta_x for tw in optics], label=label)
    ax_y.plot(positions, [tw.beta_y for tw in optics], label=label)

ax_x.set_ylabel(r"$\beta_x$ [m]")
ax_y.set_ylabel(r"$\beta_y$ [m]")
ax_x.legend()
plt.show()
```

![Horizontal and vertical projected beta functions through a quadrupole pair, with and without space charge.](/img/space_charge/sc_exmp.png)

The input geometric emittances are 2 nm·rad per plane, the rms bunch length in arrival-time coordinates is 100 µm, and the total charge is 250 pC. With the settings shown, switching on space charge changes the exit values of $\beta_x$ from about 2.58 m to 3.74 m and $\beta_y$ from 10.32 m to 12.08 m. For a quantitative comparison, keep these physical parameters fixed and vary the macroparticle count, mesh dimensions and kick spacing until the observable of interest converges.
