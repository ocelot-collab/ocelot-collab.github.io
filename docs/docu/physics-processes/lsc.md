---
sidebar_position: 3
title: Longitudinal Space Charge
description: Longitudinal Space Charge class
---

<small>
*Sergey Tomin (sergey.tomin@desy.de). July 2025.*
</small>

# [Longitudinal Space Charge (LSC)](https://github.com/ocelot-collab/ocelot/blob/dev/ocelot/cpbd/sc.py)

The LSC class in Ocelot models the **Longitudinal Space Charge (LSC)** effect using an impedance-based approach. 
This effect arises from the self-induced electric field of a relativistic electron bunch and is especially relevant in high-brightness, high-current beams. 
LSC leads to energy modulations along the bunch, which can degrade bunch compression and seed microbunching instabilities — ultimately affecting Free-Electron Laser (FEL) performance. 
The implementation supports both Gaussian and uniform transverse beam profiles. 

> Historical note: The impedance LSC model was originally implemented in Matlab by I. Zagorodnov. It was later (2018) ported to Python and integrated into Ocelot.

Jupyter notebook version of this note can be found [here](https://github.com/ocelot-collab/ocelot/blob/dev/demos/docs/longitudinal_space_charge.ipynb).

---

# Physical Background

Two primary models for the LSC impedance are implemented, based on different assumptions for the beam's transverse profile.

## Round Gaussian transverse density

Let $k=\omega/c>0$ in inverse metres and $Z_0$ be the free-space impedance. For a relativistic beam in a drift, the Gaussian kernel averages the longitudinal field over source and witness particles with the same round Gaussian transverse density. With rms size $\sigma_\perp$ in each plane and reference Lorentz factor $\gamma$, the impedance per metre is

$$
Z'(k)=\frac{i Z_0 k}{4\pi\gamma^2}\,e^X E_1(X),
\qquad X=\left(\frac{k\sigma_\perp}{\gamma}\right)^2 .
$$

Here $E_1(X)=\int_X^\infty e^{-t}\,dt/t=-\operatorname{Ei}(-X)$ for $X>0$. Both kernels return zero at DC. For $X>40$ the Gaussian implementation evaluates the scaled exponential integral using its large-argument expansion. In `imp_lsc(gamma, sigma, w, dz)`, `w` is angular frequency in rad/s and `dz` is step length in metres. Its return value includes the factor `dz` and has units of ohms. [NIST DLMF, exponential integrals](https://dlmf.nist.gov/6.2#E6)

<details>
<summary><b>Deriving the Gaussian kernel and comparing it with the on-axis field</b></summary>

The original impedance model came from Geloni et al. [1] and was implemented in MATLAB by I. Zagorodnov. The derivation below follows the transverse average in Eq. (67) of [2] and Eq. (2) of [3]. Write the normalized density as $\rho(r)=e^{-r^2/(2\sigma_\perp^2)}/(2\pi\sigma_\perp^2)$. For two independent particles drawn from this density, their transverse separation has density $C(r)=e^{-r^2/(4\sigma_\perp^2)}/(4\pi\sigma_\perp^2)$. The radial integral for the impedance becomes

$$
\frac{4\pi Z'(k)}{Z_0}=\frac{2ik}{\gamma^2}
\int_0^\infty 2\pi r\, C(r)\,K_0(kr/\gamma)\,dr .
$$

For $a,b>0$, set $q=b^2/(4a)$. Insert the integral representation
$K_0(br)=\tfrac12\int_0^\infty e^{-t-b^2r^2/(4t)}\,dt/t$.
Integrating the Gaussian over $r$ first gives

$$
\int_0^\infty r e^{-a r^2}K_0(br)\,dr
=\frac{1}{4a}\int_0^\infty \frac{e^{-t}}{t+q}\,dt
=\frac{e^q E_1(q)}{4a}.
$$

Taking $a=1/(4\sigma_\perp^2)$ and $b=k/\gamma$ gives $q=X$. For a witness fixed on axis, use the source density $\rho(r)$ in place of $C(r)$. Its variance per plane is $\sigma_\perp^2$ and the resulting argument is $X/2$, as in Venturini's on-axis calculation. [NIST DLMF, integral representation of the modified Bessel function](https://dlmf.nist.gov/10.32#E10) · [Venturini, LBNL-63111, Eq. 15](https://www.osti.gov/servlets/purl/927331)

</details>

## Uniform transverse density

With `step_profile=True`, Ocelot uses the on-axis longitudinal field of a uniform circular beam in free space. For a disk of physical radius $r_b$, the impedance per metre in a drift is

$$
Z'(k)=\frac{i Z_0}{\pi k r_b^2}\left[1-xK_1(x)\right],
\qquad x=\frac{k r_b}{\gamma}.
$$

Here $K_1$ is the modified Bessel function of the second kind. For a uniform disk, $r_b=2\sigma_x=2\sigma_y$, so the same denominator written in terms of the one-plane rms size is $4\pi k\sigma_x^2$. Tracking applies the on-axis kick to every particle at the same arrival coordinate. [Venturini, Eq. (4)](https://doi.org/10.1103/PhysRevSTAB.11.034401)

For example, at $\gamma=100$, $r_b=1$ mm and $k=10^5$ m$^{-1}$, the imaginary part of the impedance is 477.38 Ω/m. Earlier implementations with $4 k r_b^2$ in the denominator give a smaller result. For identical beam parameters and current profile, the corrected uniform-beam impedance and single-step kick are larger by $4/\pi$ (about 27.3%).

Tracking estimates the transverse dimensions within the slice selected by `bounds`. For the Gaussian kernel it averages the horizontal and vertical rms sizes. For the uniform kernel it takes half the smaller of the two full transverse spans. A few outliers in that slice can change the inferred disk radius.

## Planar undulators

Reference [2] derives the undulator impedance for modulation wavelengths well above resonance, sufficiently far downstream of the undulator entrance and with a chamber wide compared with the field. The longitudinal Lorentz factor in its planar-undulator theory is $\gamma_z\simeq\gamma/\sqrt{1+K^2/2}$. Ocelot evaluates both drift kernels with the beam Lorentz factor $\gamma$ and scales the resulting impedance over a kick by $1+K_{\max}^2 f/2$. Here $f$ is the sampled fraction of the kick interval occupied by a nonzero planar-undulator field and $K_{\max}$ is the maximum sampled strength over that interval. The arguments $X$ and $x$ retain the drift value. Elements with both `Kx` and `Ky` nonzero do not contribute to this multiplier.

## From impedance to energy kick

Ocelot smooths the bunch current on a grid in arrival coordinate $\tau=c\,\Delta t$ [m], zero-pads the profile, and forms its spectrum using sample spacing $\Delta t=\Delta\tau/c$. It multiplies that spectrum by the impedance accumulated over the kick and transforms it back. The kick scales with the bunch charge. Ocelot interpolates the energy change $\Delta E$ at each particle's $\tau$ and increments its sixth coordinate by $\Delta E/(p_0 c)$. The code models a longitudinal kick. The transverse beam dimensions enter the impedance calculation.

## References
1. [G. Geloni et al, Longitudinal wake field for an electron beam accelerated through an ultrahigh field gradient. NIM A 578 (2007) 34-46.](https://arxiv.org/abs/physics/0612077)
2. [G. Geloni, E. Saldin, E. Schneidmiller, M. Yurkov, *Longitudinal impedance and wake from XFEL undulators. Impact on current-enhanced SASE schemes*, NIM A 583 (2007) 228–247.](https://www.sciencedirect.com/science/article/pii/S0168900207020001)
3. [E. Schneidmiller & M. Yurkov, *Using the longitudinal space charge instability for generation of vacuum ultraviolet and x-ray radiation*, PRAB 13, 110701 (2010).](https://journals.aps.org/prab/abstract/10.1103/PhysRevSTAB.13.110701)
4. M. Venturini, *Models of longitudinal space-charge impedance for microbunching instability*, Phys. Rev. ST Accel. Beams 11, 034401 (2008). [DOI: 10.1103/PhysRevSTAB.11.034401](https://doi.org/10.1103/PhysRevSTAB.11.034401).
5. [Z. Huang et al, Suppression of microbunching instability in the linac coherent light source, PRAB 7, 074401 (2004)](https://journals.aps.org/prab/pdf/10.1103/PhysRevSTAB.7.074401)

---

# LSC Class: API & Usage Reference

The `LSC` class simulates the **Longitudinal Space Charge (LSC)** effect on a particle bunch. As a [`PhysProc`](https://www.ocelot-collab.com/docs/docu/physics-processes/phys-proc) (Physical Process), it integrates into the Ocelot tracking framework to apply LSC-induced energy kicks at specified intervals along the beamline.


### Key Features

*   **Two Physical Models**: Supports both a round Gaussian beam and a uniform (step-profile) beam model.
*   **Undulator Support**: Scales the drift impedance with the sampled planar-undulator strength and filling fraction.

---

## API Reference

### Constructor: 

```python
class LSC(PhysProc):
    def __init__(self, step=1, **kwargs):
        PhysProc.__init__(self, step)
        self.step_profile = kwargs.get("step_profile", False)
        self.smooth_param = kwargs.get("smooth_param", 0.1)
        self.bounds = kwargs.get("bounds", [-0.4, 0.4])
```

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `step` | `int` | `1` | Number of Navigator unit steps per nominal LSC kick interval. |
| `step_profile`| `bool` | `False` | Select the on-axis field of a uniform disk (`True`) or the transverse average for a round Gaussian beam (`False`). |
| `smooth_param`| `float` | `0.1` | Gaussian smoothing factor for the gridded current profile. The effective standard deviation is `std_kernel = smooth_param * std_bunch`. |
| `bounds` | `list` | `[-0.4, 0.4]`| A `[min, max]` list defining the bunch slice (in units of `sigma_tau` - bunch length) used for calculating the transverse beam size. |

---

## Method Reference

The following sections detail the core methods of the `LSC` class.

### Core Simulation Methods

These are the primary methods used by the tracking engine to integrate the LSC effect into a simulation.

---

#### `apply(self, p_array, dz)`
Applies the LSC kick to a particle array for a given integration step. This is the main method called during tracking. It orchestrates the entire calculation, modifying the particle array's momentum (`p_array.rparticles[5]`) in-place.

**Parameters:**
- `p_array` ([`ParticleArray`](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/particle-array)): The particle bunch object to be modified.
- `dz` (`float`): The length of the integration step in meters.

**Returns:**
- `None`

---

#### `prepare(self, lat)`
Scans the accelerator lattice to create an undulator strength K(s) profile. This setup method must be called once before tracking begins. It builds an interpolation function for the undulator K-value vs. position, which is essential for correctly modeling LSC in undulator sections.

**Parameters:**
- `lat` ([`MagneticLattice`](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/magnet-lattice)): The accelerator lattice object containing the sequence of beamline elements.

**Returns:**
- `None`

> ⚠️ **Note**: The `prepare()` method must be called before tracking if your lattice contains undulators. It builds the $K(s)$ profile used to scale the drift impedance. It is done automatically when you add physics process to [Navigator](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/navigator/) `Navigator.add_physics_proc(...)` or `navi.reset_position()`

---
### Physics Calculation Methods

These methods implement the mathematical formulas.

<details>
<summary><code>imp_lsc(gamma, sigma, w, dz)</code></summary>
<div>
Calculates the LSC impedance for a beam with a **round Gaussian** transverse profile.

**Parameters:**
- `gamma` (`float`): Relativistic Lorentz factor.
- `sigma` (`float`): Transverse RMS beam size [m].
- `w` (`ndarray`): Array of angular frequencies (ω) [rad/s].
- `dz` (`float`): Length of the integration step [m].

**Returns:**
- `ndarray`: Complex longitudinal impedance `Z(ω)` in Ohms.
</div>
</details>

<details>
<summary><code>imp_step_lsc(gamma, rb, w, dz)</code></summary>
<div>
Returns the on-axis impedance of a **uniform circular beam** over the integration step.

**Parameters:**
- `gamma` (`float`): Relativistic Lorentz factor.
- `rb` (`float`): Physical disk radius [m].
- `w` (`ndarray`): Array of angular frequencies (ω) [rad/s].
- `dz` (`float`): Length of the integration step [m].

**Returns:**
- `ndarray`: Complex longitudinal impedance `Z(ω)` in Ohms.
</div>
</details>

<details>
<summary><code>wake_lsc(s, bunch, ...)</code></summary>
<div>
Computes the LSC wakefield for a given bunch profile. This function performs the frequency-domain convolution of the impedance and the bunch spectrum to calculate the final wake potential.

**Parameters:**
- `s` (`ndarray`): Longitudinal coordinates [m].
- `bunch` (`ndarray`): Longitudinal current divided by bunch charge and the speed of light, $I/(Qc)$ [m$^{-1}$].
- ...and other beam/lattice parameters (`gamma`, `sigma`, `K_max`, etc.).

**Returns:**
- `ndarray`: Wake potential per unit bunch charge [V/C] for the normalized input profile.
</div>
</details>

---

### Utility Methods

Helper functions for calculations.


<summary>Utility Methods (`compute_filling_factor`, etc.)</summary>


*   **`compute_filling_factor(x0, x1)`**: Calculates the fraction of an interval [`x0`, `x1`] that is occupied by an undulator field. Essential for correct LSC calculations in undulators.
*   **`impedance2wake(f, y)`**: A utility for performing an inverse Fast Fourier Transform (FFT) from frequency to the time/space domain.
*   **`wake2impedance(s, w)`**: A utility for performing a forward FFT from the time/space domain to the frequency domain.


# Example: Simulating LSC with an Open and Closed Undulator

This example demonstrates how to set up and simulate the effect of longitudinal space charge (LSC) in a simple beamline containing drifts, quadrupoles, and undulators using Ocelot

## 1. Define Beamline and Twiss Parameters

Uses:
* [MagneticLattice](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/magnet-lattice/)
* [Twiss](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/twiss/)


```python
import matplotlib.pyplot as plt
from ocelot.cpbd.beam.core import Twiss
from ocelot.cpbd.elements.drift import Drift
from ocelot.cpbd.elements.marker import Marker
from ocelot.cpbd.elements.quadrupole import Quadrupole
from ocelot.cpbd.elements.undulator import Undulator
from ocelot.cpbd.magnetic_lattice import MagneticLattice
from ocelot.cpbd.optics import twiss
from ocelot.gui.accelerator import plot_opt_func


# Define initial Twiss parameters
tws0 = Twiss(
    beta_x=6.6,
    beta_y=16.4,
    emit_xn=0.5e-6,
    emit_yn=0.5e-6,
    E=1  # GeV
)

# Define elements
d = Drift(l=1.0)
qf = Quadrupole(l=0.5, k1=0.6)
qd = Quadrupole(l=0.25, k1=-0.6)
u = Undulator(lperiod=0.04, nperiods=50, Kx=0.0)  # open undulator
m1, m2 = Marker(), Marker()

# Build lattice
lat = MagneticLattice((m1, qd, d, u, d, qf, d, u, d, qd, m2))

# Calculate optics
tws = twiss(lat, tws0=tws0)

# Plot beta-functions
plot_opt_func(lat, tws)
plt.show()
```

    initializing ocelot...



    
![png](/img/phys_proc/longitudinal_space_charge_files/longitudinal_space_charge_3_1.png)
    


## 2. Initialize LSC and [Navigator](https://www.ocelot-collab.com/docs/docu/OCELOT%20fundamentals/navigator/)


```python
from ocelot.cpbd.navi import Navigator
from ocelot.cpbd.sc import LSC

# Instantiate the LSC physics process with step = 1 in [Navigator.unit_step]
lsc = LSC(step=1)

# Set up the navigator for tracking with a step size of 0.1 m
navi = Navigator(lat, unit_step=0.1)
navi.add_physics_proc(lsc, m1, m2)  # Apply LSC between m1 and m2
```

## 3. Generate and Visualize the Initial Particle Bunch
Uses:
* [`generate_parray()`](https://www.ocelot-collab.com/docs/docu/functions/generate_parray/)


```python
from ocelot.cpbd.beam.generator import generate_parray
from ocelot.gui.accelerator import show_e_beam

# Generate a Gaussian bunch based on the defined Twiss parameters
parray_init = generate_parray(
    sigma_tau=3e-6,     # rms arrival coordinate c Δt [m]
    sigma_p=1e-4,       # rms uncorrelated ΔE/(p₀c)
    chirp=0.01,         # Linear energy chirp (unitless). Applies a correlation: p_i_final = p_i_initial + chirp * tau_i / sigma_tau. Applied only if sigma_tau is not zero.
    charge=250e-12,     # 250 pC
    nparticles=200000,  # number of particles
    tws=tws0,           # beam will be matched to tws0 and emittances and beam energy will be taken from tws0
    shape="gauss"       # gauss longitudinal shape
)

# Visualize the initial bunch
show_e_beam(p_array=parray_init, nfig="start")
```
```python
    [INFO    ] Twiss parameters have priority. sigma_{x, px, y, py} will be redefined
```


    
![png](/img/phys_proc/longitudinal_space_charge_files/longitudinal_space_charge_7_1.png)
    


## 4. Track with LSC in the Open Undulator (K = 0)


```python
import matplotlib.pyplot as plt
from ocelot.cpbd.track import track
from ocelot.gui.accelerator import show_e_beam

parray = parray_init.copy()
track(lat, p_array=parray, navi=navi)

# Visualize the final bunch
show_e_beam(p_array=parray, nfig="end (K=0)")
plt.show()
```

    z = 8.999999999999984 / 9.0. Applied: LSC


    
![png](/img/phys_proc/longitudinal_space_charge_files/longitudinal_space_charge_9_1.png)
    


## 5. Track with LSC in a Closed Undulator (K = 4)



```python
import matplotlib.pyplot as plt
from ocelot.cpbd.track import track
from ocelot.gui.accelerator import show_e_beam

# Modify the undulator K value
u.Kx = 4.0  # closed undulator

# Reset navigator to initial position.
navi.reset_position()

# Copy the initial bunch and track again
parray = parray_init.copy()
track(lat, p_array=parray, navi=navi)

# Visualize the final bunch with K=4
show_e_beam(p_array=parray, nfig="end (K=4)")
plt.show()
```

    z = 8.999999999999984 / 9.0. Applied: LSC


    
![png](/img/phys_proc/longitudinal_space_charge_files/longitudinal_space_charge_11_1.png)
    

## 6. Track with 3D [Space Charge](https://www.ocelot-collab.com/docs/tutorial/tutorial-beam-dynamics/space_charge/) in a Closed Undulator (K = 4)

> Note: In the current implementation, the [3D Space Charge](https://www.ocelot-collab.com/docs/tutorial/tutorial-beam-dynamics/space_charge/)  model treats undulators as free space, meaning the undulator parameter K has no effect on the space charge calculation.
> Therefore, even if the undulator is closed (K ≠ 0), it will be treated the same as a drift section by the 3D solver.

You can still track the bunch through a lattice with K ≠ 0, but space charge fields are computed as if the undulator were not present.


```python
import matplotlib.pyplot as plt
from ocelot.cpbd.navi import Navigator
from ocelot.cpbd.sc import SpaceCharge
from ocelot.cpbd.track import track
from ocelot.gui.accelerator import show_e_beam

u.Kx = 4
# Instantiate the Space Charge physics process with step = 1 in [Navigator.unit_step]
sc = SpaceCharge(step=1)

# Set up the navigator for tracking with a step size of 0.1 m
navi = Navigator(lat, unit_step=0.1)
navi.add_physics_proc(sc, m1, m2)  # Apply 3D space charge between m1 and m2
parray = parray_init.copy()
track(lat, p_array=parray, navi=navi)

# Visualize the final bunch
show_e_beam(p_array=parray, nfig="3D space charge (K=4)")
plt.show()
```

    z = 8.999999999999984 / 9.0. Applied: SpaceCharge


    
![png](/img/phys_proc/longitudinal_space_charge_files/longitudinal_space_charge_13_1.png)
