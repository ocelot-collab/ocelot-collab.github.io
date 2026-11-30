---
sidebar_position: 4
title: CSR 
description: CSR class
---


# [CSR](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/csr.py) Class

The [`CSR`](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/csr.py) class simulates the Coherent
Synchrotron Radiation (CSR) effects in particle beams. It calculates the CSR wakefield and applies the CSR kick to the 
particle array based on the beam's trajectory and energy.

### Simplest Example Usage
```python
import ocelot as ocl

# initialize CSR effect
csr = ocl.CSR(step=1, n_bin=300, m_bin=5, sigma_min=.2e-6)
# create Navigator class with unit_step 0.05 m
navi = ocl.Navigator(lat, unit_step=0.05)
# add csr process to navigator with start and stop elements (belongs to lat object)
navi.add_physics_proc(csr, start_csr, stop_csr)
# tracking particles (p_array - ParticleArray) with CSR effect 
tws_csr, p_array = ocl.track(lat, p_array, navi)
```
For more details, see the [Coherent Synchrotron Radiation](../../tutorial/tutorial-beam-dynamics/5_CSR.md) tutorial.

### Parameters:
- **step** (`int`): Step size used for applying the CSR kick to the beam. Default is `1` [in Navigator.unit_step].
- **sigma_min** (`float`): Minimal sigma used in Gaussian filtering. Default is `1.e-4`.
- **traj_step** (`float`): Trajectory step, or integration step, for CSR wake calculation. Default is `0.0002` [m].
- **apply_step** (`float`): Approximate spacing between kernel evaluations within a CSR kick, in metres. Default is `0.0005`. Zero evaluates every selected trajectory point; it does not disable CSR. The kick interval is controlled separately by `step` and `Navigator.unit_step`.

- **charge_binning_fraction** (`float`): Blend between length and charge binning, from `0` to `1`. Zero uses equal longitudinal widths; one adapts widths to the charge distribution, placing narrower bins in denser regions. Intermediate values blend normalized length and cumulative-charge coordinates. Default is `0`.
- **n_bin** (`int`): Number of bins used for binning. Default is `100`.
- **m_bin** (`int`): Multiple binning factor with shifted bins. Default is `5`.

- **ip_method** (`int`): Method for smoothing (0: rectangular, 1: triangular, 2: Gaussian). Default is `2` (Gaussian).
- **sp** (`float`): Gaussian RMS width divided by the full bin width. The actual width is `max(sp * bin_width, sigma_min)`. Nonpositive values use `0.5`. Default is `0.5`.
- **mesh_step_quantum** (`float`): Spacing increment for the longitudinal density and wake mesh, in metres. A positive value rounds the automatically estimated mesh spacing to its nearest positive integer multiple and aligns the mesh bounds to the resulting spacing. Nonpositive values keep automatic spacing. Default is `0`. See the examples below.

- **energy** (`float` or `None`): Reference energy in GeV, required when calculating the reference trajectory with Runge–Kutta. The CSR kick always uses the finite beam energy `p_array.E`, including when `csr.energy` is `None`.

- **z_csr_start** (`float`): Position of the start element in the trajectory in [m]. Default is `0`.
- **z0** (`float`): Position in the navigator for the starting point in the track. Default is `0`.

- **end_poles** (`bool`): If `True`, magnetic field configuration will be applied (1/4, -3/4, 1, ...). Default is `False`.
- **rk_traj** (`bool`): If `True`, the trajectory of the reference particle is calculated using the Runge-Kutta method. Default is `False`.


- **pict_debug** (`bool`): If `True`, the trajectory of the reference particle and CSR wakes will be saved for each step in the working folder. Default is `False`.

- **sub_bin** (`SubBinning`): An instance of the SubBinning class for particle binning.
- **bin_smoth** (`Smoothing`): An instance of the Smoothing class for applying smoothing to the CSR wakefield.
- **k0_fin_anf** (`K0_fin_anf`): An instance of the K0_fin_anf class for further CSR-related calculations.

### Binning and longitudinal mesh spacing

`charge_binning_fraction` controls where the charge-bin boundaries are placed. The code forms a coordinate by blending normalized longitudinal position and normalized cumulative charge, using the supplied fraction for the charge contribution. It places boundaries uniformly in that blended coordinate. A fraction of `0.5` gives the two normalized coordinates equal weight.

`mesh_step_quantum` controls a separate, uniformly spaced mesh on which the reconstructed density and CSR wake are evaluated. It is independent of the reference-trajectory spacing (`traj_step`) and of the distance between kicks (`step * Navigator.unit_step`).

The smoothing method first estimates a mesh spacing `h_auto`. For Gaussian smoothing this initial estimate is one quarter of the smallest Gaussian RMS width, including the `sigma_min` floor. With a positive quantum `u = mesh_step_quantum`, the code chooses

```python
h = u * max(1, np.round(h_auto / u))
```

and rounds the lower and upper mesh bounds outward to multiples of `h`. Thus `u` is both the spacing increment and the minimum allowed mesh spacing; it does not set a fixed spacing or a fixed number of mesh points.

| Automatically estimated spacing | Quantum | Chosen spacing |
| --- | --- | --- |
| 5.3 µm | 2 µm | 6 µm |
| 4.7 µm | 2 µm | 4 µm |
| 0.7 µm | 2 µm | 2 µm |

All API values are in metres: a 2 µm quantum is `mesh_step_quantum=2e-6`. With `mesh_step_quantum=0`, the mesh spacing is chosen automatically and adjusted to fit an integer number of mesh intervals across the reconstructed density. Increasing the quantum can coarsen the mesh, so it needs the same resolution-convergence check as other mesh settings.

The old names `x_qbin` and `step_unit` have been removed. Use `charge_binning_fraction` and `mesh_step_quantum`, respectively. Old constructor arguments raise `TypeError`; assigning an old attribute raises `AttributeError`, with the replacement named in the message. This also applies to `SaferCSR`.

### Preparation and per-kick calculation

`Navigator.add_physics_proc()` calls `prepare(lat)` when the process is registered. CSR prepares the reference trajectory at that point; it has no `ParticleArray` argument and does not calculate the bunch wake or cache the normal tracking kernels.

At each `apply(p_array, delta_s)`, CSR maps the navigator interval onto the physical reference orbit, reconstructs the current longitudinal density, calculates the kernels for the current mesh and beam energy, convolves them with the density, and integrates the energy kick over the physical path length. A check of particle charges therefore belongs in a beam-aware part of this lifecycle, rather than in the existing lattice-only `prepare()` method.

### Trajectory coordinates and three-dimensional fields

`prepare()` stores `csr_traj` as seven rows:

| Rows | Meaning | Units |
| --- | --- | --- |
| `0` | Physical arc length along the reference orbit, measured from the CSR entrance | m |
| `1:4` | Cartesian `X, Y, Z` positions in one fixed frame | m |
| `4:7` | Unit tangent `d(X,Y,Z)/ds` | dimensionless |

The CSR entrance is the origin, with tangent along `+Z`, horizontal axis `+X` and vertical axis `+Y`. A positive untilted bend turns towards `-X`. This is the position/arc-length/tangent representation used by the original MATLAB kernel. Cartesian `Z` and arc length `s` are distinct coordinates.

Each subsequent element's field and tilt are interpreted in its entrance frame. CSR transports that frame with the reference orbit and transforms the sampled segment into the common Cartesian frame. Analytical arcs therefore support sequences of horizontal, vertical and tilted bends. RK integrates magnet references with physical arc length as its independent variable; it reaches the specified bend length even after preceding deflections. The analytical arc method remains available when `rk_traj=False`.

Undulators automatically enable RK and require `csr.energy`. Their fields are integrated to the local Cartesian exit plane `Z=elem.l`, using the actual field-map length when supplied. The travelled path is longer than this axial length. CSR keeps both coordinates, maps navigator positions to the correct orbit samples, and uses the physical path length for the kick. `SaferCSR` uses the same mapping. An undulator's local field orbit must advance in local `Z`; the complete beamline may turn in any plane and need not advance in the initial global `Z` direction.

For an arbitrary wiggler or helical trajectory, supply `Undulator(..., mag_field=field)`, where `field(x, y, z)` returns `(Bx, By, Bz)` in tesla and receives element-local Cartesian coordinates in metres. All three components are retained for custom callbacks and field maps. Two-column maps contain `(z, By)`, three-column maps contain `(z, Bx, By)`, and six-column maps contain `(x, y, z, Bx, By, Bz)` on a rectangular grid. File coordinates default to millimetres; the field callback uses metres and local `Z=0` at the map entrance.

The analytical undulator fields honor both `Kx` (vertical field) and `Ky` (horizontal field), with `phase` applied to both components. A relative phase between components requires a custom field callback or map. The existing CSR cosine-field polarity for `end_poles=False` is retained; `end_poles=True` uses the existing end-pole model.

With `Navigator.add_physics_proc(csr, start, stop)`, preparation includes the start element and ends at the **entrance** of the stop element. Use a marker after the last active element to include that element. Legacy direct `prepare()` calls that set only `indx0`/`indx1` retain their inclusive index range.

### Density reconstruction and validation

The density coordinate is distance along the bunch in metres, positive towards its head. Ocelot stores an arrival-time offset $\tau=c\,\Delta t$ at the tracking plane. CSR uses $z=-\beta_0\tau$, with $\beta_0$ from the bunch reference energy. The finite-energy kernel uses the same spatial convention. It evaluates the wake on the charge-deposition mesh and interpolates the energy change back to the particle positions.

All three `ip_method` values reconstruct a longitudinal charge density; none disables filtering. Setting `sigma_min=0` removes only the Gaussian width floor. The automatically chosen Gaussian mesh spacing is approximately one quarter of the smallest Gaussian RMS width.

Overlapping windows share each sub-bin's charge according to the number of windows containing it, including at the bunch boundaries. Gaussian contributions are truncated at approximately five RMS widths and normalized on the mesh to preserve their charge. Rectangular and triangular supports are fully covered by the mesh. A coarse mesh still requires a resolution-convergence check even though its total charge is conserved.

CSR supports unequal particle charges. It requires at least two particles with finite, nonzero longitudinal extent; a degenerate bunch raises `CSRConfigurationError`. Empty arrays and zero-length kicks are no-ops. Positive kick lengths shorter than `traj_step` are applied using the nearest trajectory sample.

The previously unused constructor options `filter_order`, `n_mesh`, and `debug` have been removed. Passing them raises `TypeError`. Use `pict_debug` for wake plots and Python logging for diagnostic messages. `SaferCSR` accepts the same CSR keyword arguments, in addition to its validity-check settings.

### Transverse-size validity check

The one-dimensional CSR model represents the bunch by its longitudinal charge density on a reference trajectory. In a bend with local radius $R$, its line-charge approximation assumes a small Derbenev coefficient

$$
\kappa = \frac{\sigma_\perp}{(R\sigma_z^2)^{1/3}} \ll 1 .
$$

`SaferCSR` (from `ocelot.cpbd.csr`) estimates $\sigma_z=\beta_0\,\mathrm{std}(\tau)$ and uses the horizontal or vertical rms size according to which transverse tangent component changes most between the neighboring trajectory points. At points of zero bending angle it skips the curvature check. By default it logs a warning for $\kappa>0.5$ or when $\sigma_z<9.9\,\sigma_{\min}$, where $\sigma_{\min}$ is the `sigma_min` setting. The limits are adjustable through `derbenev_criterion` and `sigma_min_factor`. Set `apply_kick=False` to run these checks during tracking with the CSR kick disabled. The warnings identify cases for closer study. Accuracy at a particular operating point requires comparison with a suitable reference and numerical convergence tests.

### Methods:

#### `__init__(self, **kw)`
Constructor to initialize the `CSR` class with the specified parameters, including binning, smoothing method, energy, and trajectory options.

#### `K0_inf_anf(self, i, traj, wmin)`
Integrates the radiative kernel along the sampled reference trajectory in the ultrarelativistic limit. Returns the retarded coordinates and integrated kernel values.

#### `K0_fin_inf(self, i, traj, w_range, gamma)`
Calculates the radiative interaction from the infinite straight line before the CSR region and computes the interaction using an analytical formula.

#### `K0_inf_inf(self, i, traj, w_range)`
Calculates the analytic contribution from the upstream infinite straight line in the ultrarelativistic limit.

#### `CSR_K1(self, i, traj, NdW, gamma=None)`
Calculates the CSR kernel for the given trajectory and mesh points. This method uses a combination of kernels to model the interaction.

#### `prepare(self, lat)`
Prepares the CSR calculations by calculating the trajectory in rectangular coordinates and determining the starting point for CSR calculations. The method handles the trajectory of the reference particle and sets up the necessary magnetic field configuration.

#### `apply(self, p_array, delta_s)`
Applies the CSR wake to the particle array (`p_array`) over a given path length (`delta_s`). The method computes the CSR kick and updates the particle momenta accordingly.

#### `finalize(self, *args, **kwargs)`
Finalizes the CSR calculations at the end of the tracking process.

#### `calcualte_csr_wakes(self)`
Legacy experimental helper that calculates kernels on a hard-coded mesh at a hard-coded energy. It is not called by `prepare()`, and normal `apply()` calculations do not use its stored kernels.

#### `plot_wake(self, p_array, lam_K1, itr_ra, s1, st)`
Plots the CSR wakes at each step and saves the resulting plots in the working folder. This method generates visualizations of the CSR effects on the particle beam.

#### `__repr__(self) -> str`
Returns a string representation of the `CSR` class, including key parameters such as the smoothing method, trajectory step, and number of bins used in the calculations.

---

## Summary

The `CSR` class simulates the Coherent Synchrotron Radiation (CSR) effects on a particle beam. It calculates the CSR wakefield, models the radiative interactions, and applies the CSR kick to the particle array. This class is useful for simulating beam dynamics in accelerators where CSR effects are significant.

---

## Example Usage

```python
import ocelot as ocl

# Create a CSR instance with specified parameters
csr = ocl.CSR(step=1, sigma_min=1e-4, traj_step=0.0002, apply_step=0.0005)

# Attach CSR to a region and track the beam
navi = ocl.Navigator(lat)
navi.add_physics_proc(csr, start_csr, stop_csr)
tws_csr, p_array = ocl.track(lat, p_array, navi)
```