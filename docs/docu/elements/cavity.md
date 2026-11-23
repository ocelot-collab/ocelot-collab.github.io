---
sidebar_position: 9
title: Cavity
description: Standing-wave accelerating cavity
---

# [`Cavity`](https://github.com/ocelot-collab/ocelot/blob/master/ocelot/cpbd/elements/cavity.py) Class

The public `Cavity` class is an [`OpticElement`](./optical-element.md) wrapper around `CavityAtom`, which inherits from [`Element`](./element.md). It represents a standing-wave RF cavity with accelerating voltage, RF phase, and optional upstream and downstream coupler kicks.

In this page we focus on the first-order matrix and on how the cavity-specific tracking path is implemented in OCELOT.

## `Cavity` in the Element Architecture

`Cavity` is an edge-aware RF family:

- public wrapper: `Cavity`
- atom: `CavityAtom`
- always-available optics path: first-order `TransferMap`
- default active tracking transformation: `CavityTM`
- `supported_tms = {CavityTM}`
- `has_edge = True`, so the element is represented by
  `ENTRANCE -> MAIN -> EXIT`

For `Cavity`, the entrance and exit maps are not geometric pole-face edges as in a bend. They are used for optional coupler-kick matrices and offsets. If coupler coefficients are zero, these edge maps reduce to identity maps.

## Class Definition Snippet

```python
from ocelot.cpbd.elements import Cavity

cav = Cavity(l=1.0, v=0.02, phi=0.0, freq=1.3e9)

# full parameter list:
# Cavity(l=0.0, v=0.0, phi=0.0, freq=0.0,
#        vx_up=0, vy_up=0, vxx_up=0, vxy_up=0,
#        vx_down=0, vy_down=0, vxx_down=0, vxy_down=0,
#        eid=None, tm=None)
```

The wrapper also provides:

```python
cav.remove_coupler_kick()
```

which resets all upstream and downstream coupler coefficients to zero.

## Parameters

- **`l`** (`float`): cavity length [m]
- **`v`** (`float`): total RF voltage [GV]
- **`phi`** (`float`): RF phase [deg]
- **`freq`** (`float`): RF frequency [Hz]
- **`vx_up`**, **`vy_up`** (`complex` or `float`): zero-order upstream coupler-kick coefficients
- **`vxx_up`**, **`vxy_up`** (`complex` or `float`): first-order upstream coupler coefficients
- **`vx_down`**, **`vy_down`** (`complex` or `float`): zero-order downstream coupler-kick coefficients
- **`vxx_down`**, **`vxy_down`** (`complex` or `float`): first-order downstream coupler coefficients
- **`eid`** (`str`, optional): element identifier

With the current OCELOT convention,

- `phi = 0` gives maximum accelerating voltage
- `phi = 90^\circ` is the zero-crossing case

because the reference energy gain is computed as

$$
\Delta E = V \cos \phi
$$

## First-Order Main Matrix

The cavity body matrix is computed in `CavityAtom._R_main_matrix(...)`. For a slice of length `z`, OCELOT uses the slice voltage

$$
V_{\mathrm{seg}} = v \frac{z}{l}
$$

and then builds a first-order matrix of the form

$$
R_{\mathrm{main}}(z)=
\begin{bmatrix}
    r_{11} & r_{12} & 0 & 0 & 0 & 0 \\
    r_{21} & r_{22} & 0 & 0 & 0 & 0 \\
    0 & 0 & r_{11} & r_{12} & 0 & 0 \\
    0 & 0 & r_{21} & r_{22} & 0 & 0 \\
    0 & 0 & 0 & 0 & r_{55} & r_{56} \\
    0 & 0 & 0 & 0 & r_{65} & r_{66}
\end{bmatrix}
$$

The transverse blocks are identical in `x` and `y`, which reflects the symmetric RF focusing model used here.

### Transverse focusing at the RF zero crossing

Let $G=v/l$ be the peak gradient and $E_i$ the entrance total energy. Use GV and GeV for an electron, so a slice has peak energy gain $V_{\rm seg}=Gz$. The reference exits with $E_f=E_i+V_{\rm seg}\cos\phi$. In the relativistic, spatially averaged standing-wave model the alternating transverse force gives a focusing strength $[G/(\sqrt{8}E)]^2$. Define

$$
q=\frac{V_{\rm seg}\cos\phi}{E_i}, \qquad
H(q)=\frac{\ln(1+q)}{q}, \quad H(0)=1, \qquad
\alpha=\frac{V_{\rm seg}}{\sqrt{8}E_i}H(q).
$$

In either transverse plane the block is

$$
\begin{aligned}
r_{11} &= \cos\alpha-\sqrt{2}\cos\phi\sin\alpha, \qquad
r_{12} = zH(q)\frac{\sin\alpha}{\alpha},\\
r_{21} &= -\frac{G}{\sqrt{8}E_f}(1+2\cos^2\phi)\sin\alpha, \qquad
r_{22} = \frac{E_i}{E_f}(\cos\alpha+\sqrt{2}\cos\phi\sin\alpha).
\end{aligned}
$$

At $\phi=\pm90^\circ$ the energy stays constant. The resulting matrix solves $x''+\kappa^2 x=0$ with $\kappa=G/(\sqrt{8}E_i)$. For a particle entering parallel to the axis, the exit angle is $-\kappa\sin(\kappa z)x_i$. The unpowered limit gives an ordinary drift. The transverse model assumes relativistic motion. [Rosenzweig and Serafini, Phys. Rev. E 49, 1599 (1994)](https://doi.org/10.1103/PhysRevE.49.1599).

### Longitudinal transport and time of flight

Both cavity types use $\tau=c(t-t_{\rm ref})$ in metres and $\delta=(E_{\rm particle}-E_i)/(p_{i,\rm ref}c)$. Positive $\tau$ means later arrival. For $k=2\pi f/c$ the particle gains $V_{\rm seg}\cos(\phi-k\tau)$ in a slice. The particle energy ramps linearly through the slice at this entrance phase. A slower electron takes longer to traverse it.

Write $\gamma_i=E_i/(m_ec^2)$, $\gamma_f=E_f/(m_ec^2)$ and $P(u)=\sqrt{[\gamma_i+u(\gamma_f-\gamma_i)]^2-1}$ for $0\le u\le1$. Here $P$ is the reference momentum in units of $m_ec$, with $P_i=P(0)$ and $P_f=P(1)$. Set $a=kV_{\rm seg}\sin\phi/(m_ec^2)$. Differentiating the flight time $c\,\Delta t=z\int_0^1du/\beta(u)$ and the RF energy gain gives

$$
\begin{aligned}
r_{55}&=1-za\int_0^1\frac{u}{P(u)^3}\,du, &
r_{56}&=-zP_i\int_0^1\frac{1}{P(u)^3}\,du,\\
r_{65}&=a/P_f, & r_{66}&=P_i/P_f .
\end{aligned}
$$

At zero crossing, $r_{55}=1-za/(2P_i^3)$ and $r_{56}=-z/P_i^2$. Reversing the RF slope reverses $r_{65}$ and the correction to $r_{55}$. OCELOT evaluates these expressions using endpoint momenta. Active tracking applies the full sinusoidal energy gain and carries the arrival-time expansion through quadratic order in entrance $\tau$ and $\delta$.

## Coupler Entrance and Exit Maps

If coupler coefficients are present, `CavityAtom` builds additional entrance and exit maps. The first-order coupler matrix is

$$
R_{\mathrm{edge}} =
\begin{bmatrix}
1 & 0 & 0 & 0 & 0 & 0 \\
m_{21} & 1 & m_{23} & 0 & 0 & 0 \\
0 & 0 & 1 & 0 & 0 & 0 \\
m_{23} & 0 & -m_{21} & 1 & 0 & 0 \\
0 & 0 & 0 & 0 & 1 & 0 \\
0 & 0 & 0 & 0 & 0 & 1
\end{bmatrix}
$$

with

$$
m_{21} = \Re\!\left(\frac{vxx \, v \, e^{i\phi}}{E}\right), \qquad
m_{23} = \Re\!\left(\frac{vxy \, v \, e^{i\phi}}{E}\right)
$$

and the corresponding additive kick vector is

$$
B_{\mathrm{edge}} =
\begin{bmatrix}
0 \\
\Re\!\left(\dfrac{vx \, v \, e^{i\phi}}{E}\right) \\
0 \\
\Re\!\left(\dfrac{vy \, v \, e^{i\phi}}{E}\right) \\
0 \\
0
\end{bmatrix}
$$

The entrance map uses the upstream coefficients and the exit map uses the downstream coefficients.

## How OCELOT Implements It

The cavity has two related paths:

```text
Cavity
    -> CavityAtom
    -> create_first_order_*_params(...)
    -> FirstOrderParams
    -> TransferMap             # first_order_tms, R(), Twiss

Cavity
    -> CavityAtom
    -> create_cavity_tm_*_params(...)
    -> CavityParams
    -> CavityTM                # active tracking path
```

### First-order optics path

For `R()` and linear optics, `CavityAtom` provides:

- `create_first_order_main_params(...)`
- `create_first_order_entrance_params(...)`
- `create_first_order_exit_params(...)`

These return [`FirstOrderParams`](../trasfer-maps/tm-params.md), so the wrapper can keep the usual `TransferMap`-based optics path.

### Active cavity tracking path

For actual tracking, the wrapper uses `CavityTM`. The atom therefore also implements:

- `create_cavity_tm_main_params(...)`
- `create_cavity_tm_entrance_params(...)`
- `create_cavity_tm_exit_params(...)`

These methods package the same linear `R`, `B`, and `tilt` data together with `v`, `freq`, and `phi` into [`CavityParams`](../trasfer-maps/tm-params.md).

`CavityTM` then:

- uses the linear `R/B` map from `CavityParams`
- applies reference-energy change through `create_delta_e(...)`
- adds the cavity-specific longitudinal RF update in `map4cav(...)` for the `MAIN` map

For `ENTRANCE` and `EXIT`, `CavityTM` behaves like a linear first-order map, which is exactly what is needed for the coupler-kick pieces.

## Travelling-wave structures

Use `TWCavity` for a uniform travelling-wave accelerating structure:

```python
import ocelot as ocl

cavity = ocl.TWCavity(l=1.0, v=0.02, phi=25.0, freq=1.3e9)
lattice = ocl.MagneticLattice([cavity])
seed = ocl.Twiss(E=0.15, beta_x=1.2, beta_y=2.1)
optics = ocl.twiss(lattice, seed)
```

The voltage is the total structure voltage in GV; the example uses 20 MV.
Energy is total electron energy in GeV. The reference energy gain is
`v*cos(phi)`, with `phi` in degrees.

`TWCavity` uses entrance and exit focusing lenses and a body with adiabatic
momentum damping, without standing-wave body focusing or coupler kicks.
Its active tracking method is `TWCavityTM`; first-order maps remain available
for Twiss propagation. The transverse damping is the entrance-to-exit momentum
ratio. Twiss propagation removes the damping measured from the transverse map,
so its beta and alpha functions remain consistent with particle tracking even
when momentum and energy ratios differ appreciably.

The body calculation conserves transverse momentum along a uniform energy ramp.
The entrance and exit lenses use the relativistic thin-edge approximation.
Both RF families evaluate the particle phase at each slice entrance. Slicing
can therefore affect longitudinal tracking when the velocity varies appreciably
inside the structure. Low-energy injector applications that require continuous
RF phase slip need a longitudinal field model. A physics process spanning the
cavity can request intermediate steps during `track`.

## Example of Use

For an element with `has_edge=True`, `R()` returns the full sequence `[entrance, main, exit]`:

```python
import numpy as np
from ocelot.cpbd.elements import Cavity

cav = Cavity(l=1.0, v=0.02, phi=0.0, freq=1.3e9)

np.set_printoptions(precision=4, suppress=True)
print(cav.R(energy=0.15))  # [GeV]
```

```python
[array([[1., 0., 0., 0., 0., 0.],
       [0., 1., 0., 0., 0., 0.],
       [0., 0., 1., 0., 0., 0.],
       [0., 0., 0., 1., 0., 0.],
       [0., 0., 0., 0., 1., 0.],
       [0., 0., 0., 0., 0., 1.]]),
 array([[ 0.9365,  0.9384,  0.    ,  0.    ,  0.    ,  0.    ],
       [-0.0055,  0.9367,  0.    ,  0.    ,  0.    ,  0.    ],
       [ 0.    ,  0.    ,  0.9365,  0.9384,  0.    ,  0.    ],
       [ 0.    ,  0.    , -0.0055,  0.9367,  0.    ,  0.    ],
       [ 0.    ,  0.    ,  0.    ,  0.    ,  1.    , -0.    ],
       [ 0.    ,  0.    ,  0.    ,  0.    ,  0.    ,  0.8824]]),
 array([[1., 0., 0., 0., 0., 0.],
       [0., 1., 0., 0., 0., 0.],
       [0., 0., 1., 0., 0., 0.],
       [0., 0., 0., 1., 0., 0.],
       [0., 0., 0., 0., 1., 0.],
       [0., 0., 0., 0., 0., 1.]])]
```

In this example the entrance and exit maps are identity matrices because no coupler coefficients were provided.
