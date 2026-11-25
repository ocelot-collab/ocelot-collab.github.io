---
sidebar_position: 7
title: Spontaneous Radiation Effect
description: Energy loss and quantum diffusion when tracking electrons through undulators and dipoles.
---

# Spontaneous radiation in undulators and dipoles

`SpontanRadEffects` models the mean energy lost to spontaneous radiation and the energy spread produced by fluctuations in photon emission. It applies a Gaussian energy kick to each electron macroparticle using the particle's energy at the start of each radiation step. The model assumes ultrarelativistic electrons and collinear recoil.

## Tracking example

Use a separate process for each magnet or region with uniform settings. The navigator applies a process from the entrance of its first element to the entrance of its last element. Here the dipole entrance marks the end of the undulator, and a marker marks the end of the dipole.

```python
import ocelot as ocl

und = ocl.Undulator(lperiod=0.04, nperiods=125, Kx=3.7)
bend = ocl.SBend(l=1.0, angle=0.02)
end = ocl.Marker()
lat = ocl.MagneticLattice((und, bend, end))
navi = ocl.Navigator(lat)
navi.unit_step = 0.1  # m

und_rad = ocl.SpontanRadEffects(type="planar", K=und.Kx, lperiod=und.lperiod)
bend_rad = ocl.SpontanRadEffects(type="dipole", radius=bend.l / bend.angle)
navi.add_physics_proc(und_rad, und, bend)
navi.add_physics_proc(bend_rad, bend, end)

beam = ocl.generate_parray(energy=17.22, nparticles=1000)
_, beam = ocl.track(lat, beam, navi)
```

| Parameter | Meaning |
| --- | --- |
| `type` | `"planar"` (default), `"helical"`, or `"dipole"`. |
| `K` | Peak undulator deflection parameter. For a planar sinusoidal field use the peak of the oscillating component. For a circular helix use the peak of either component. Both signs give the same radiation rates. |
| `lperiod` | Undulator magnetic period in metres. Supply a positive period for an active undulator. |
| `radius` | Dipole bending radius in metres at the reference momentum. Either bend sign gives the same radiation rates. Infinite radius represents a straight trajectory. |
| `energy_loss`, `quant_diff` | Enable the mean loss and stochastic excitation independently. Both default to `True`. |
| `filling_coeff` | Fraction of the tracked length occupied by the magnetic field, from 0 to 1. Use the default of 1 when the process covers only the magnetic length. |
| `step` | Radiation step in units of `Navigator.unit_step`. The default is 1. |

## Energy loss and diffusion per metre

Let $A=-d\langle\gamma\rangle/ds$ be the positive loss rate and $D$ the variance of the stochastic increment in $\gamma$ per metre of magnetic length. The local Lorentz factor is $\gamma=E/(m_ec^2)$, $r_e$ is the classical electron radius and $\bar\lambda_c=\hbar/(m_ec)$ is the reduced Compton wavelength.

### Undulators

Set $k_u=2\pi/\lambda_u$ and $K=|K_{\rm input}|$. For an ideal sinusoidal planar undulator,

$$
A_{\rm p}=\frac{1}{3}r_e\gamma^2 k_u^2 K^2,\qquad
D_{\rm p}=\frac{7}{15}r_e\bar\lambda_c\gamma^4 k_u^3 K^2
\left(1.20K+\frac{1}{1+1.33K+0.40K^2}\right).
$$

For an ideal circular helical undulator,

$$
A_{\rm h}=\frac{2}{3}r_e\gamma^2 k_u^2 K^2,\qquad
D_{\rm h}=\frac{14}{15}r_e\bar\lambda_c\gamma^4 k_u^3 K^2
\left(1.42K+\frac{1}{1+1.50K+0.95K^2}\right).
$$

At equal peak $K$ the rotating helical field has twice the period-averaged squared field of a planar device. The mean loss is therefore twice as large. With 17.22 GeV, a 40 mm period, $K=3.7$ and 175 m magnetic length, the planar formulas at fixed energy give 32.22 MeV mean loss and 2.68 MeV additional rms energy spread. [Saldin, Schneidmiller and Yurkov, undulator diffusion](https://doi.org/10.1016/S0168-9002(96)00708-5) · [Sheppard, helical energy loss, Eq. 1](https://www.slac.stanford.edu/pubs/slactns/tn03/slac-tn-03-039.pdf) · [Tomin, Schneidmiller and Decking, planar measurements](https://doi.org/10.1038/s41598-023-28813-8)

### Dipoles

For a uniform dipole, let $p_0$ be the `ParticleArray` reference momentum and $p_i$ the magnitude of a particle's mechanical momentum. A fixed transverse magnetic field gives the particle a local bending radius $\rho_i=|\mathtt{radius}|\,p_i/p_0$. The synchrotron-radiation spectrum gives the local rates

$$
A_{\rm b}=\frac{2}{3}r_e\frac{\gamma_i^4}{\rho_i^2},\qquad
D_{\rm b}=\frac{55}{24\sqrt{3}}r_e\bar\lambda_c
\frac{\gamma_i^7}{\rho_i^3}.
$$

The curvature enters the mean loss quadratically and the quantum excitation cubically. [Sands, *The Physics of Electron Storage Rings*, Chapters IV–V](https://www.slac.stanford.edu/pubs/slacreports/reports02/slac-r-121.pdf)

## Applying the kick

For a tracked step `dz`, the magnetic length is $L=\mathtt{filling\_coeff}\,\mathtt{dz}$. Each particle receives a physical energy change

$$
\Delta E_i=m_ec^2\left(-A_i L + \sqrt{D_i L}\,\xi_i\right),
\qquad \xi_i\sim\mathcal N(0,1).
$$

Thus halving the magnetic length halves the mean loss and the added variance. It reduces the rms spread by a factor of $\sqrt{2}$. For ideal undulators, `energy_loss_und(energy, dz)` returns the positive mean loss in GeV, and `sigma_gamma_quant(energy, dz, K, lperiod, type)` returns the added **relative rms** energy spread for the supplied magnetic length.

The process adds $\Delta E_i/(p_0c)$ to the sixth coordinate, `beam.p()`. It scales both transverse momentum components by the ratio of the new to the old total momentum magnitude, preserving each particle's direction during the recoil. Read the resulting physical energies in GeV from `beam.energies`. [ParticleArray coordinates](../OCELOT%20fundamentals/particle-array.md)
