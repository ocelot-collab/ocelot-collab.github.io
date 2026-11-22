---
sidebar_position: 4
title: IBS
description: Longitudinal intrabeam-scattering heating in a linac
---

# Intra Beam Scattering

`ocelot.cpbd.physics_proc.IBS` adds the energy spread produced by intrabeam
scattering to an electron bunch. It models longitudinal heating of an
approximately Gaussian, transversely round beam in a linac. It does not
implement the full three-plane IBS evolution of a storage ring.

## Methods and normalization

- **`method="Huang"`** (default): the longitudinally cold limit described by
  [Z. Huang, *Intrabeam Scattering in an X-ray FEL Driver*, LCLS-TN-02-8
  (2002), Eqs. (5)-(9)](https://www-ssrl.slac.stanford.edu/lcls/technotes/LCLS-TN-02-8.pdf).
- **`method="Nagaitsev"`**: the round-beam rate from
  [S. Nagaitsev, PRSTAB 8, 064403 (2005), Eqs. (45)-(49)](https://doi.org/10.1103/PhysRevSTAB.8.064403),
  using the approximate function $G$ in Eq. (49). Its stated accuracy is
  approximately 20%; this is not the general elliptic-integral calculation.

Let $\epsilon_n$ be the normalized transverse emittance, $\sigma_\perp$ the
transverse rms size, $\sigma_s$ the physical rms bunch length, and $N_b$ the
number of electrons. The longitudinal/transverse temperature ratio in the beam
rest frame is

$$
\xi = \left(\frac{\sigma_{\Delta\gamma}\sigma_\perp}
{\beta\gamma\epsilon_n}\right)^2,
$$

where $\sigma_{\Delta\gamma}$ is the energy spread in electron rest-energy
units after subtracting a fitted linear chirp within the analysis window.
The code uses

$$
G(\xi)=(1-\xi^{1/4})\frac{\ln(1+\xi)}{\xi},\qquad G(0)=1,
$$

and adds independent Gaussian kicks with variance

$$
\Delta\sigma_{\Delta\gamma}^2 =
\frac{\beta r_e^2 N_b\ln\Lambda}
{4\sigma_\perp\epsilon_n\sigma_s}\,G(\xi)\,\Delta s.
$$

For Huang, $G$ is replaced by its cold-limit value 1. This agrees with
Huang's formula for $\beta\simeq1$; the finite-$\beta$ normalization follows
from converting Nagaitsev's relative-momentum rate to Ocelot's energy
coordinate. Specifically, $\Delta\gamma=\beta^2\gamma\,\Delta P/P_0$ and
$\epsilon_n=\beta\gamma\sigma_\perp\theta$, with $\theta$ the transverse
angular temperature. Since Ocelot uses $\tau=c\Delta t$, the physical
bunch length is $\sigma_s=\beta\,\mathrm{std}(\tau)$, while the diagnostic
attribute `sigma_z` retains $\mathrm{std}(\tau)$. Ocelot stores $p=\Delta E/(P_0c)$, so the rms kick in
`p_array.p()` is $\sqrt{\Delta\sigma_{\Delta\gamma}^2}\,m_ec^2/(P_0c)$.
Retaining these factors does not validate the high-energy Coulomb-log
estimate for nonrelativistic beams.

### Why the linac rate has a factor of two

Nagaitsev's bunched-beam rate includes synchrotron motion. In a linac there
are no synchrotron oscillations to share a longitudinal kick between
momentum and longitudinal position. The longitudinal variance-growth rate
is therefore twice the circulating-bunch rate; see
[A. Xiao and M. Borland, PAC09, TH5PFP038, Eq. (4)](https://accelconf.web.cern.ch/pac2009/papers/th5pfp038.pdf).
That factor is already included in the formula above. It multiplies the
**variance**, giving a factor of $\sqrt{2}$ in the random-kick amplitude.
Users should not apply another factor of two.

### Longitudinal cooling

For $\xi<1$, the longitudinal degree of freedom is colder and gains energy
spread. At $\xi=1$, the net rate is zero. For $\xi>1$, Nagaitsev predicts
longitudinal cooling accompanied by transverse heating. This requires a
coupled model; a positive random longitudinal kick cannot describe it.

With `method="Nagaitsev"`, a positive-length step with nonzero charge and
Coulomb logarithm raises `ValueError` for $\xi>1$ **before modifying the
particle coordinates**. The negative rate is not clamped or converted to
its absolute value. Using Huang instead is not a physical workaround:
Huang assumes $\xi\ll1$.

## Beam analysis and limits

By default, transverse moments and the energy spread are measured in a
window extending $\pm0.5\,\mathrm{std}(\tau)$ around the current maximum. The
longitudinal spread is the standard deviation of residuals after fitting
and subtracting a linear energy-versus-longitudinal-position trend in
that window. This subtraction is diagnostic only: the actual bunch chirp
is preserved. Curvature requires a narrower window and a convergence
check of the extracted spread.

The transverse size and normalized emittance are arithmetic means of the
horizontal and vertical values. The model assumes approximately equal
transverse sizes and temperatures, equal macro-particle weights, and
negligible dispersion. Averaging does not make the approximation valid
for an arbitrary flat or coupled beam.

The total bunch charge and whole-bunch rms length determine the density
factor, and the resulting kick strength is applied to every particle.
This is a representative-beam approximation; changing `bounds` does not
restrict the kick to those particles or implement a slice-dependent
current profile. Transverse IBS is omitted, as appropriate only when its
effect is negligible over the simulated distance.

## Coulomb logarithm

The default `update_Clog=True` recomputes the uncut high-energy estimate

$$
\ln\Lambda=\ln\left(\frac{\epsilon_n^2}{r_e\sigma_\perp}\right).
$$

It **does not use the `Clog` argument**. Set `update_Clog=False` to use a
fixed value. Huang's value near 8 describes a cutoff intended to exclude
large-transfer tails when estimating the Gaussian core. The uncut
estimate can be substantially larger. Neither choice is universal; choose
it according to the distribution and observable being modelled.

`ibs.Clog_used` exposes the effective logarithm from the most recent
positive-length, nonzero-charge calculation. The configured `ibs.Clog`
is preserved. Invalid negative or nonfinite logarithms raise `ValueError`.

## Parameters and diagnostics

| Name | Default | Meaning |
| --- | --- | --- |
| `step` | `1` | Number of Navigator unit steps between applications. |
| `method` | `"Huang"` | `"Huang"` or `"Nagaitsev"`. |
| `Clog` | `8` | Fixed logarithm, used only if `update_Clog=False`. |
| `update_Clog` | `True` | Recalculate the uncut logarithm. |
| `bounds` | `[-0.5, 0.5]` | Analysis-window limits in whole-bunch rms-length units; `None` uses the whole bunch. |
| `slice` | `"Imax"` | Center on maximum current; other values, including `None`, use the mean position. |

`get_beam_params(p_array)` updates `sigma_xy`, `emit_n`, `sigma_z`, and
`sigma_dgamma0`. `estimate_Clog()` returns the uncut estimate from these
parameters. `apply(p_array, dz)` recomputes them and adds the kick.
A zero-length step or zero bunch charge leaves the particles and random
number stream unchanged. Invalid beam parameters or path lengths raise
`ValueError` before a kick.

## Example

```python
import ocelot as ocl

# Fixed Coulomb logarithm for an approximately Gaussian core.
ibs = ocl.IBS(method="Nagaitsev", Clog=8, update_Clog=False)
ibs.apply(p_array, dz=0.01)

# Alternatively, explicitly choose the uncut estimate.
ibs_uncut = ocl.IBS(method="Huang", update_Clog=True)
```
