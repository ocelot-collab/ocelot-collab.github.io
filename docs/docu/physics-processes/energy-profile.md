---
sidebar_position: 12
title: Lattice Energy Profile
description: LatticeEnergyProfile class for managing reference energy in simulations.
---
<small>
*Sergey Tomin (sergey.tomin@desy.de). June 2025.*
</small>

# [Lattice Energy Profile](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/physics_proc.py)

The `LatticeEnergyProfile` class is a physics process used in Ocelot simulations to adjust the reference energy (`Eref`) of a [`ParticleArray`](../OCELOT%20fundamentals/particle-array.md). It then recalculates the relative energy deviation `p = (E_particle - Eref) / p0c` for all particles relative to this new reference energy.

At a boundary between sections, this process expresses particle energies relative to the chosen design energy. It preserves each particle’s total energy. It only rescales the sixth coordinate. The stored transverse momenta are normalized to the reference momentum, so a change of reference with fixed stored `px` and `py` changes the physical transverse momenta they imply. Account for this when interpreting a fixed-magnet comparison or when importing a distribution.

---

## LatticeEnergyProfile Class

Modifies a `ParticleArray`'s reference energy (`Eref`) and updates the relative energy deviation of particles accordingly.

### How it Works
The relative energy deviation `p` for a particle is defined as:
`p = (E_particle - Eref) / p0c`
where:
- `E_particle` is the actual energy of the particle.
- `Eref` is the reference energy of the `ParticleArray`.
- `p0c = sqrt(Eref^2 - m_e_GeV^2)` is the reference momentum times the speed of light, expressed in GeV.

When `LatticeEnergyProfile` is applied with a new `Eref_new`:
1. The old particle energy `E_particle` is preserved:
   `E_particle = p_old * p0c_old + Eref_old`
2. The new relative energy deviation `p_new` is calculated using `Eref_new`:
   `p_new = (E_particle - Eref_new) / p0c_new`
   Substituting `E_particle`:
   `p_new = ( (p_old * p0c_old + Eref_old) - Eref_new ) / p0c_new`
3. The `ParticleArray`'s reference energy is updated: `p_array.E = Eref_new`.
4. The sixth coordinate is updated: `p_array.p()[:] = p_new`.


### Parameters:
-   **Eref** (`float`): The new reference energy in GeV to which the `ParticleArray`'s reference will be set.

### Methods:

#### `__init__(self, Eref)`
Constructor for the `LatticeEnergyProfile` class.
-   `Eref` (`float`): The target reference energy in GeV.
Initializes the process and stores `Eref`. It also calls the parent class (`PhysProc`) initializer.

#### `apply(self, p_array, dz=0)`
Applies the reference energy shift to the given particle array (`p_array`).
-   `p_array` (`ParticleArray`): The particle array to be modified.
-   `dz` (`float`, optional): Path length in metres. The integrated change of reference is independent of this argument.

This method performs the recalculation of relative energy deviations as described in "How it Works".

---

## Example Usage

### Basic Application
This example shows how to change the reference energy of a `ParticleArray` and demonstrates that the actual mean energy of the particles is conserved.

```python
import numpy as np
import ocelot as ocl
from ocelot.cpbd.physics_proc import LatticeEnergyProfile

np.random.seed(42)
beam = ocl.generate_parray(energy=0.5, sigma_p=0.001, chirp=0, nparticles=1000)
energy_before = beam.E + beam.p0c * beam.p()
LatticeEnergyProfile(Eref=0.505).apply(beam)
energy_after = beam.E + beam.p0c * beam.p()

np.testing.assert_allclose(energy_after, energy_before)
print(f"New reference energy: {beam.E:.4f} GeV")
print(f"Particle mean energy: {energy_after.mean():.4f} GeV")
```

```text
New reference energy: 0.5050 GeV
Particle mean energy: 0.5000 GeV
```

### Simulating fixed magnet settings with beam energy jitter

A cavity accelerates an electron bunch from 5 MeV to a reference energy of 125 MeV. The downstream quadrupoles were specified for 130 MeV. The first calculation retains the reference energy at the cavity exit. The second resets it to the quadrupoles’ design energy at a marker immediately after the cavity. Both calculations track copies of the same incident bunch.

We choose second-order maps so that energy-dependent transverse terms contribute in the FODO cell. The example compares two choices of reference for this truncated map. The process preserves particle energies and leaves the stored transverse momenta fixed at the boundary. For a quantitative prediction, check the transverse re-normalization required by the application and the accuracy of the map over the range of energy offsets.

```python
import matplotlib.pyplot as plt

gun_energy, exit_energy, design_energy = 0.005, 0.125, 0.130  # GeV
initial_optics = ocl.Twiss(beta_x=7, beta_y=5, emit_xn=0.5e-6, emit_yn=0.5e-6,
                           E=gun_energy)
initial_beam = ocl.generate_parray(tws=initial_optics, charge=100e-12,
                                   sigma_tau=1e-3, sigma_p=1e-4, chirp=0,
                                   nparticles=30_000)

cavity = ocl.Cavity(l=1.0, v=exit_energy-gun_energy, freq=1.3e9, phi=0)
boundary = ocl.Marker(eid="CAV_EXIT")
qf = ocl.Quadrupole(l=0.1, k1=2.0)
qd = ocl.Quadrupole(l=0.1, k1=-2.0)
drift = ocl.Drift(l=0.5)
lat = ocl.MagneticLattice((cavity, boundary, qf, drift, qd, drift),
                           method={"global": ocl.SecondTM})

fig, ax = plt.subplots(figsize=(7, 4))
for reset, label, style in [(False, "125 MeV", "-"), (True, "130 MeV", "--")]:
    navi = ocl.Navigator(lat)
    if reset:
        navi.add_physics_proc(LatticeEnergyProfile(design_energy), boundary, boundary)
    optics, particles = ocl.track(lat, initial_beam.copy(), navi, print_progress=False)
    positions = [tw.s for tw in optics]
    ax.plot(positions, [tw.beta_x for tw in optics], style, color="tab:blue",
            label=rf"$\beta_x$, {label}")
    ax.plot(positions, [tw.beta_y for tw in optics], style, color="tab:orange",
            label=rf"$\beta_y$, {label}")
    mean_energy = (particles.E + particles.p0c * particles.p()).mean()
    print(f"Exit reference {particles.E:.3f} GeV, particle mean {mean_energy:.5f} GeV")
ax.set(xlabel="Distance along the lattice [m]", ylabel="Projected beta function [m]")
ax.legend()
fig.tight_layout()
plt.show()
```

```text
Exit reference 0.125 GeV, particle mean 0.12496 GeV
Exit reference 0.130 GeV, particle mean 0.12496 GeV
```

![Projected beta functions using the cavity-exit and quadrupole design reference energies.](/img/phys_proc/lattice_energy_profile_files/lattice_energy_profile_3_2.png)

The two calculations return different reference energies after the FODO cell. The mean particle energies include the RF curvature sampled across the finite-length bunch. The plotted beta functions are projected quantities measured from the tracked particles.

For an RF-jitter workflow, see the [energy jitter tutorial](../../tutorial/tutorial-beam-dynamics/small_useful_features.md).
