---
sidebar_position: 12
title: Lattice Energy Profile
description: LatticeEnergyProfile class for managing reference energy in simulations.
---
<small>
*Sergey Tomin (sergey.tomin@desy.de). June 2025.*
</small>

# [Lattice Energy Profile](https://github.com/ocelot-collab/ocelot/blob/dev/ocelot/cpbd/physics_proc.py)

`LatticeEnergyProfile(Eref)` expresses a [`ParticleArray`](../OCELOT%20fundamentals/particle-array.md) in the reference coordinates of a magnetic section. Use the **design total energy in GeV** at the entrance to that section. The process preserves every particle's total energy, physical momentum, position and arrival coordinate. An energy error introduced upstream is carried into the magnets.

## LatticeEnergyProfile class

`LatticeEnergyProfile(Eref).apply(p_array, dz=0)` updates the bunch in place. Both total reference energies must exceed the electron rest energy. Earlier versions of the process updated only the longitudinal coordinate. The transverse rescaling below applies to the corrected development version.

## Change of reference

Write $P_o=p_{0,\mathrm{old}}c$ and $P_d=p_{0,\mathrm{design}}c$, with $p_0c=\sqrt{E_0^2-(m_ec^2)^2}$. Ocelot stores $p_x=P_x/p_0$, $p_y=P_y/p_0$ and $p=(E_i-E_0)/(p_0c)$. At the boundary the coordinates become

$$
p_{x,d}=p_{x,o}\frac{P_o}{P_d},\qquad
p_{y,d}=p_{y,o}\frac{P_o}{P_d},\qquad
p_d=\frac{P_o p_o+E_o-E_d}{P_d}.
$$

The $P_o p_o$ term carries each particle's original energy deviation, including chirp, into the new coordinates. The change can be applied directly before tracking or scheduled once at a boundary marker with `navi.add_physics_proc(process, marker, marker)`. The path length `dz` has no effect on this coordinate change.

## Tracking shots through magnets set for 100 MeV

Keep one lattice with the nominal magnet settings and use 0.100 GeV as the tracking reference in this section. If the bunch already comes from tracking or measurement at 99 or 105 MeV, apply `LatticeEnergyProfile(0.100)` directly to that bunch. For RF jitter, track the actual RF phase and voltage first, then apply the design reference before the first magnet using that rigidity.

The example creates synthetic shots from one distribution. `rescale2energy(shot_energy)` adds the same energy shift to every particle and preserves the absolute energy spread and physical transverse momenta. This is a choice of jitter model. If the injector delivers fixed angles or a different chirp, use those measured or simulated correlations instead. `LatticeEnergyProfile` then expresses each shot at 100 MeV for tracking.

```python
import numpy as np
import ocelot as ocl

np.random.seed(42)
design_energy = 0.100  # GeV, total energy
template = ocl.generate_parray(energy=design_energy, sigma_p=0.001,
                               chirp=0, nparticles=1000)
for shot_energy in (0.099, 0.105):
    beam = template.copy()
    beam.rescale2energy(shot_energy)  # Create a coherent physical energy error.
    energy_before = beam.energies
    transverse_before = beam.p0c * beam.rparticles[[1, 3]]
    ocl.LatticeEnergyProfile(design_energy).apply(beam)

    np.testing.assert_allclose(beam.energies, energy_before)
    np.testing.assert_allclose(beam.p0c * beam.rparticles[[1, 3]], transverse_before)
    shift = np.mean(beam.p() - template.p())
    print(f"{shot_energy * 1000:.0f} MeV shot, mean shift in p = {shift:+.6f}")
```

```text
99 MeV shot, mean shift in p = -0.010000
105 MeV shot, mean shift in p = +0.050001
```

## Choosing the transport map

A first-order map includes linear dipole dispersion. The chromatic focusing of a centered quadrupole involves terms such as $x p$ and $p_x p$. Select `SecondTM` to include the leading terms. At the largest jitter, compare the observable of interest against field tracking with the same physical magnets. For example, an initially parallel ray in an ideal 0.5 m quadrupole with design $k_1=4$ m$^{-2}$ gives $x_\mathrm{out}/x_\mathrm{in}=0.56042$ at 105 MeV from the paraxial hard-edge solution. The 100 MeV first-order map gives 0.54030 and the design second-order map gives 0.56134. The error depends on the lattice and observable.

A per-shot map can also describe a fixed field. For a straight quadrupole of gradient $G$, $k_1=G/(B\rho)$. With the shot energy as reference, use $k_{1,\mathrm{shot}}=k_{1,\mathrm{design}}\,p_{0,\mathrm{design}}/p_{0,\mathrm{shot}}$ and express the beam in that shot's coordinates. This is an alternative to carrying the centroid offset in the design map. In a bending line, a new reference orbit also changes the origins and orientations of the local frames. To compare shots at a fixed monitor, express all trajectories in its surveyed frame. [CERN Accelerator School, *Transverse Linear Beam Dynamics*](https://cas.web.cern.ch/sites/default/files/lectures/constanta-2018/tlbd.pdf)

### Example with an upstream cavity

A cavity accelerates a 5 MeV reference to 125 MeV. The downstream quadrupoles have normalized strengths specified for 130 MeV. The dashed curves use the design reference at the cavity exit and thus represent fixed downstream settings. The solid curves keep the same numerical `k1` at 125 MeV, which corresponds to a different physical gradient. Both runs start from the same particles and use second-order maps.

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
        navi.add_physics_proc(ocl.LatticeEnergyProfile(design_energy), boundary, boundary)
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
