---
sidebar_position: 17
title: 17. Beam Based Alignment
description: Optics design
---
<small>
*This notebook was created by Sergey Tomin (sergey.tomin@desy.de). November 2025.*
</small>

# [Electron Beam–Based Alignment (eBBA)](https://github.com/ocelot-collab/ocelot/blob/dev/demos/docs/bba.ipynb)

In this tutorial (jupyter notebook can be found on [GitHub](https://github.com/ocelot-collab/ocelot/blob/dev/demos/docs/bba.ipynb)), we demonstrate how to use Ocelot to perform an electron beam–based alignment (BBA) procedure and obtain all necessary components for alignment analysis.

The approach follows [P. Emma et al., NIM A 429 (1999) 407–413](https://www.sciencedirect.com/science/article/pii/S0168900299001175?ref=pdf_download&fr=RR-2&rr=99e4f68d5880dc95), 
where offsets of beam position monitors (BPMs) and quadrupole magnets are deduced from beam trajectory measurements at different beam energies.

In this example we do not interface with an accelerator control system — instead, BPM readings are simulated using Ocelot functions.

The example uses the `bba` module and the launch options in the development checkout linked above.

---
## 1. Principle of the Method

The BPM readings of the electron beam in the undulator section can be written as:

$$
m_x = R_x x_{\text{init}} + P_x d_x - b_x, 
$$
$$
m_y = R_y y_{\text{init}} + P_y d_y - b_y,
$$

where:
* $m_x, m_y$ – measured BPM signals (horizontal, vertical),
* $x_{\text{init}} = [x_0, x_0^{\prime}]$,  $y_{\text{init}} = [y_0, y_0^{\prime}]$ – initial orbit coordinates at the lattice entrance,
* $d_x, d_y$ – quadrupole offsets (unknowns to determine),
* $b_x, b_y$ – BPM offsets (unknowns to determine),
* $R_{x,y}$ – launch response matrices ($N_{\text{BPM}}!\times!2$),
* $P_{x,y}$ – quadrupole response matrices ($N_{\text{BPM}}!\times!N_{\text{quad}}$).

### Quadrupole Response Matrix Elements

For each BPM $i$ and quadrupole $j$, the matrix elements are:

$$
P_x(i,j) = (1 - Q_{11}) R_{11} - Q_{21} R_{12},
$$
$$
P_y(i,j) = (1 - Q_{33}) R_{33} - Q_{43} R_{34},
$$

where $Q_{mn}$ are the transfer-matrix of quadrupole $j$,
and $R_{mn}$ are the transport coefficients from that quadrupole end to BPM $i$  


### Energy Dependence

Beam-based alignment exploits the fact that quadrupole-induced kicks scale with inverse momentum, while BPM offsets do not.
By recording trajectories at multiple beam energies, we can disentangle these effects.

Both $R_{x,y}$ and $P_{x,y}$ depend on the beam energy through optics scaling, whereas BPM offsets $b_{x,y}$ remain constant.

Ocelot computes these matrices from the lattice. The measured trajectories constrain combinations of offsets. In a straight section with free launch coordinates, a common transverse shift of the beam, BPM centers and quadrupoles gives the same readings. An independent position reference sets the absolute origin in each plane.

### Multi-Energy Linear System and Launch Assumptions

For each energy setting $s = 1, \ldots, S$:

$$
m_x^{(s)} = R_x^{(s)} x_{\text{init}}^{(s)} + P_x^{(s)} d_x - b_x,
$$
$$
m_y^{(s)} = R_y^{(s)} y_{\text{init}}^{(s)} + P_y^{(s)} d_y - b_y.
$$

This highlights the key assumptions:
* $d_x, d_y$ (quadrupole offsets) are common for all energies,
* $b_x, b_y$ (BPM offsets) are common for all energies,
* $R_{x,y}^{(s)}$ and $P_{x,y}^{(s)}$ are energy dependent,
* $x_{\text{init}}^{(s)}$, $y_{\text{init}}^{(s)}$ may be either common or energy dependent.

In the **energy-dependent launch** model, the stacked horizontal system is:

$$
\begin{bmatrix}
m_x^{(1)} \\
m_x^{(2)} \\
\vdots \\
m_x^{(S)}
\end{bmatrix}
=
\begin{bmatrix}
R_x^{(1)} & 0 & \cdots & 0 \\
0 & R_x^{(2)} & \cdots & 0 \\
\vdots & \vdots & \ddots & \vdots \\
0 & 0 & \cdots & R_x^{(S)}
\end{bmatrix}
\begin{bmatrix}
x_{\text{init}}^{(1)} \\
x_{\text{init}}^{(2)} \\
\vdots \\
x_{\text{init}}^{(S)}
\end{bmatrix}
+
\begin{bmatrix}
P_x^{(1)} \\
P_x^{(2)} \\
\vdots \\
P_x^{(S)}
\end{bmatrix} d_x
+
\begin{bmatrix}
-I \\
-I \\
\vdots \\
-I
\end{bmatrix} b_x.
$$

The same structure applies in the vertical plane with $m_y, R_y, y_{\text{init}}, P_y, d_y, b_y$.

The following two API illustrations use response matrices and offsets constructed later in the worked example. To execute the tutorial in order, begin with the lattice setup in section 2.

```python title="API illustration — launch assumptions"
# Shared launch (default): one x_init and one y_init for all energies
A = bba.build_full_matrix(R=[Rxs, Rys], P=[Pxs, Pys])

# Energy-dependent launch: independent x_init^(s), y_init^(s)
A = bba.build_full_matrix(R=[Rxs, Rys], P=[Pxs, Pys], per_measurement_launch=True)
```

When extracting the solution in this mode, the number of measurements must be provided:

```python title="API illustration — unpacking the solution"
Xinit_est, Yinit_est, dx_est, dy_est, bx_est, by_est = bba.extract_solution(
    X_est,
    Nquad=len(quads),
    Nbpm=len(bpms),
    n_measurements=len(energies),
    per_measurement_launch=True,
)
```

## 2. Lattice Setup and Twiss Parameters

Run the notebook from `demos/docs/` in the Ocelot checkout. The SASE1 lattice used below is bundled alongside it in `sase1.py`. Its source is the [EuXFEL lattice repository](https://github.com/ocelot-collab/EuXFEL-Lattice/blob/main/lattices/longlist_2024_07_04/sase1.py).

```python
import numpy as np

import sase1
from ocelot import MagneticLattice, Quadrupole, Monitor, twiss
from ocelot.utils import bba
```

```python
import matplotlib.pyplot as plt
from ocelot.gui.accelerator import plot_opt_func

lat = MagneticLattice(sase1.cell)

tws = twiss(lat, sase1.tws0)
plot_opt_func(lat, tws)
plt.show()
```

![BBA tutorial figure](/img/tutorials/bba/bba_2_0.png)

## 3. Selecting Quadrupoles and BPMs

A quadrupole steers an off-center beam as it passes through the magnet. Every selected BPM farther along the beamline can measure the resulting position change if the transport to that BPM gives a nonzero response. An upstream BPM has already measured that bunch.

The bundled line ends just after `QA.2461.SA1`. Its last BPM, `BPME.2461.SA1`, is upstream of that magnet. We keep all 37 SA1 BPMs and fit the 36 SA1 quadrupoles before the last reading. On a longer machine, include the downstream lattice and select its measured BPMs as well. The same selection then includes the last SA1 quadrupole.

```python
bpms = [e for e in lat.sequence if isinstance(e, Monitor) and ".SA1" in e.id]
# The BPM list is in beam order. End the analysis at the last measurement.
bba_lat = MagneticLattice(lat.sequence, stop=bpms[-1], method=lat.method)
quads = [e for e in bba_lat.sequence if isinstance(e, Quadrupole) and ".SA1" in e.id]
print(f"{len(bpms)} BPMs, {len(quads)} quadrupoles")
```

```text
37 BPMs, 36 quadrupoles
```

## 4. Response Matrices for Multiple Energies

In a typical BBA, beam energy is varied while quadrupole currents remain fixed.
This allows one to separate BPM offsets (energy-independent) from quadrupole kicks (∝ 1/E).

For each scan point we use the same entrance energy for the response matrices and the tracked particle. We model fixed currents in the selected quadrupoles by scaling their normalized strengths as

$$
k_1(E) = k_{1,\text{ref}}\frac{E_{\text{ref}}}{E},
$$

so a lower beam energy gives stronger focusing for the same current. The upstream matching quadrupoles retain their nominal normalized strengths in this example.

```python
Eref = 14 # GeV
energies = [16, 14, 10] # GeV 
Rxs, Rys, Pxs, Pys = bba.generate_response_matrices_for_energies(bba_lat, quads, bpms, energies, Eref, plot=True, tws0=sase1.tws0)
```

![BBA tutorial figure](/img/tutorials/bba/bba_6_0.png)

![BBA tutorial figure](/img/tutorials/bba/bba_6_1.png)

![BBA tutorial figure](/img/tutorials/bba/bba_6_2.png)

## 5. Building the Full System

For each energy setting $s = 1, \,\ldots,\, S$, the BPM equations are:

$$
\begin{aligned}
m_x^{(s)} &= R_x^{(s)} \, x_{\text{init}}^{(s)} + P_x^{(s)} \, d_x - b_x, \\
m_y^{(s)} &= R_y^{(s)} \, y_{\text{init}}^{(s)} + P_y^{(s)} \, d_y - b_y.
\end{aligned}
$$

Stacking all energies gives one global linear system:

$$
M = A \, X,
$$

with plane-wise blocks:

$$
A_x = [\,L_x\;\;P_{x,\text{all}}\;\;B_x\,],
\qquad
A_y = [\,L_y\;\;P_{y,\text{all}}\;\;B_y\,],
$$

$$
B_x = B_y =
\begin{bmatrix}
-I \\
-I \\
\vdots \\
-I
\end{bmatrix}
\text{ (}S\text{ blocks)}.
$$

The difference between the two models is in $L_x, L_y$.

### Case A: Shared Launch for All Energies (default)

Assume:

$$
x_{\text{init}}^{(1)} = \cdots = x_{\text{init}}^{(S)} = x_{\text{init}},
\qquad
y_{\text{init}}^{(1)} = \cdots = y_{\text{init}}^{(S)} = y_{\text{init}}.
$$

Then:

$$
L_x =
\begin{bmatrix}
R_x^{(1)} \\
R_x^{(2)} \\
\vdots \\
R_x^{(S)}
\end{bmatrix}
\in \mathbb{R}^{S N_{\text{BPM}} \times 2},
\qquad
L_y =
\begin{bmatrix}
R_y^{(1)} \\
R_y^{(2)} \\
\vdots \\
R_y^{(S)}
\end{bmatrix}
\in \mathbb{R}^{S N_{\text{BPM}} \times 2}.
$$

Number of unknown columns:

$$
N_{\text{col,shared}} = 2\times(2 + N_{\text{BPM}} + N_{\text{quad}}).
$$

Ocelot call:

```python
A = bba.build_full_matrix(R=[Rxs, Rys], P=[Pxs, Pys])
```

### Case B: Energy-Dependent Launch

Assume $x_{\text{init}}^{(s)}$ and $y_{\text{init}}^{(s)}$ are independent for each energy.

Then:

$$
L_x = \operatorname{blockdiag}(R_x^{(1)},\ldots,R_x^{(S)})
\in \mathbb{R}^{S N_{\text{BPM}} \times 2S},
$$

$$
L_y = \operatorname{blockdiag}(R_y^{(1)},\ldots,R_y^{(S)})
\in \mathbb{R}^{S N_{\text{BPM}} \times 2S}.
$$

Number of unknown columns:

$$
N_{\text{col,per-launch}} = 2\times(2S + N_{\text{BPM}} + N_{\text{quad}}).
$$

Ocelot calls:

```python
A = bba.build_full_matrix(R=[Rxs, Rys], P=[Pxs, Pys], per_measurement_launch=True)
```

After solving, unpack the result with the same launch setting and the number of energies. The full calls appear in the reconstruction below.

### Matrix Size in This Example

Here $N_{\text{BPM}}=37$, $N_{\text{quad}}=36$, and $S=3$:

- Shared launch: $N_{\text{col,shared}} = 2\times(2+37+36)=150$
- Energy-dependent launch: $N_{\text{col,per-launch}} = 2\times(2\times3+37+36)=158$
- Rows in both cases:

$$
N_{\text{row}} = 2\times S\times N_{\text{BPM}} = 2\times3\times37 = 222.
$$

```python
A = bba.build_full_matrix(R=[Rxs, Rys], P=[Pxs, Pys], per_measurement_launch=True)
print(f"Design matrix: {A.shape[0]} readings, {A.shape[1]} parameters")
```

```text
Design matrix: 222 readings, 158 parameters
```

## 6. Introducing Offsets and Simulating BPM Readings

For this simulation, assume an independent survey puts the first selected BPM's electrical center at the design position in both planes. Give that BPM zero offset and fix those two values in the fit. On a machine, the same choice without a survey only defines a local coordinate system.

```python
np.random.seed(42)  # Reproduce the simulated offsets, launch jitter and BPM noise.
dx, dy = bba.get_random_offsets(quads, sigma_x=100e-6, sigma_y=100e-6)
for q, x, y in zip(quads, dx, dy):
    q.dx, q.dy = x, y

bx, by = bba.get_random_offsets(bpms, sigma_x=100e-6, sigma_y=100e-6)
bx[0] = by[0] = 0.0
```

## 7. Getting BPM Readings for Different Beam Energies

The continuous line shows the trajectory for the nominal launch at each energy. The BPM markers also include a random launch variation for that shot, the electrical offsets and BPM readout noise.

```python
Xinit=(10e-6, -3e-6)
Yinit=(-10e-6, 2e-6)
Mx, My = bba.read_bpm_trajectories_vs_energy(
    bba_lat,
    quads,
    bpms,
    energies,
    Eref,
    Xinit=Xinit, 
    Yinit=Yinit,
    bpm_offset_x=bx,
    bpm_offset_y=by,
    noise_rms=(2e-6, 2e-6), # BPM accuracy
    noise_truncated=3,
    launch_jitter = (1e-6, 0.0, 1e-6, 0.0), # launch orbit jitter in m or rad (x, x', y, y')
    launch_jitter_truncated = 3.0,
    plot=True,
)
```

![BBA tutorial figure](/img/tutorials/bba/bba_12_0.png)

![BBA tutorial figure](/img/tutorials/bba/bba_12_1.png)

## 8. Solving the System of Linear Equations

As discussed above, we need to solve the following linear system:

$$
M = A \, X,
$$

where:
- $ M $ — the vector of measured BPM readings (horizontal and vertical),
- $ A $ — the full response matrix built from the launch, quadrupole, and BPM offset contributions,
- $ X $ — the unknown vector containing initial beam parameters, quadrupole offsets, and BPM offsets.

To obtain $ X $, we use the **Singular Value Decomposition (SVD)** method, which allows us to compute a stable **pseudo-inverse** of the matrix $ A $.  
This approach is particularly useful when the system is overdetermined or when $ A $ is ill-conditioned.

The estimated solution can be written as:

$$
X_{\text{est}} = \text{solve\_svd}(A, M, rcutoff = 1 \times 10^{-4}),
$$

where `rcutoff` defines the relative threshold for small singular values to be ignored (regularization).

Before solving, we must first build the measurement vector $ M $, which combines all BPM readings for the different energy settings.

Each plane's parameter block contains the launch pairs, the quadrupole offsets and then the BPM offsets. We hold the first BPM offset in each plane at its surveyed value of zero and solve for the remaining 156 parameters. With a nonzero surveyed offset, subtract its known contribution from the readings before solving. The SVD cutoff suppresses weakly constrained combinations of the remaining parameters.

```python
first_bpm_column = 2 * len(energies) + len(quads)
free = np.ones(A.shape[1], dtype=bool)
free[[first_bpm_column, A.shape[1] // 2 + first_bpm_column]] = False

def fit_offsets(mx, my):
    readings = np.concatenate([np.concatenate(mx), np.concatenate(my)])
    params = np.zeros(A.shape[1])
    params[free] = bba.solve_svd(A[:, free], readings, rcutoff=1e-4, print_spectrum=False)
    return bba.extract_solution(params, len(quads), len(bpms),
                                n_measurements=len(energies), per_measurement_launch=True)

Xinit_est, Yinit_est, dx_est, dy_est, bx_est, by_est = fit_offsets(Mx, My)
```

## 9. Plot results

```python
import matplotlib.pyplot as plt

bpm_ids = [bpm.id for bpm in bpms]
quad_ids = [q.id for q in quads]

# ======== Plotting ========
print("X:")
print(f"Nominal launch {Xinit}" )
print(f"Fitted launches by energy {Xinit_est}" )
print("Y:")
print(f"Nominal launch {Yinit}" )
print(f"Fitted launches by energy {Yinit_est}" )
fig, axs = plt.subplots(2, 2, figsize=(10, 6), tight_layout=True)
axs = axs.ravel()

def plot_offsets(ax, gt, est1, ids, title, est2=None, label1="SVD", label2=None):
    ax.plot(gt*1e6, "o-", label="ground truth")
    ax.plot(est1*1e6, "x--", label=label1)
    if est2 is not None:
        ax.plot(est2*1e6, "s:", label=label2)
    ax.set_title(title)
    ax.set_xlabel("index")
    ax.set_ylabel("offset [µm]")
    if len(ids) < 20:
        ax.set_xticks(range(len(ids)))
        ax.set_xticklabels(ids, rotation=90, fontsize=8)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)

plot_offsets(axs[0], bx, bx_est, bpm_ids, "BPM X offsets", est2=None)
plot_offsets(axs[1], by, by_est, bpm_ids, "BPM Y offsets", est2=None)
plot_offsets(axs[2], dx, dx_est, quad_ids, "QUAD X offsets", est2=None)
plot_offsets(axs[3], dy, dy_est, quad_ids, "QUAD Y offsets", est2=None)

plt.suptitle("Recovered vs Ground Truth Offsets", fontsize=12)
plt.show()
```

```text
X:
Nominal launch (1e-05, -3e-06)
Fitted launches by energy [[ 1.50103274e-05 -3.42597563e-06]
 [ 1.22662044e-05 -3.25507350e-06]
 [ 8.09870012e-06 -2.51961097e-06]]
Y:
Nominal launch (-1e-05, 2e-06)
Fitted launches by energy [[-1.30721466e-05  1.98981088e-06]
 [-1.20459181e-05  2.07115601e-06]
 [-1.30310712e-05  1.97369210e-06]]
```

![BBA tutorial figure](/img/tutorials/bba/bba_16_1.png)

# Second iteration. 
### Calculate new offsets
> **Note:**
> for the quads we need to introduce offsets manually

```python
dx1 = dx - dx_est
dy1 = dy - dy_est
bx1 = bx - bx_est
by1 = by - by_est
# introduce them in quadrupoles
for i, q in enumerate(quads):
    q.dx = dx1[i]
    q.dy = dy1[i]
```

### Read BMPs 
here we need to introduce new bpm offsets

```python
Mx, My = bba.read_bpm_trajectories_vs_energy(
    bba_lat,
    quads,
    bpms,
    energies,
    Eref,
    Xinit=Xinit, 
    Yinit=Yinit,
    bpm_offset_x=bx1,
    bpm_offset_y=by1,
    noise_rms=(2e-6, 2e-6), # BPM accuracy
    noise_truncated=3,
    launch_jitter = (1e-6, 0.0, 1e-6, 0.0), # launch orbit jitter in m or rad (x, x', y, y')
    launch_jitter_truncated = 3.0,
    plot=True,
)
```

![BBA tutorial figure](/img/tutorials/bba/bba_20_0.png)

![BBA tutorial figure](/img/tutorials/bba/bba_20_1.png)

### Fit the residual offsets

Use the same surveyed BPM and SVD cutoff in the second fit. A fresh acquisition has fresh BPM noise and launch jitter.

```python
Xinit_est, Yinit_est, dx_est, dy_est, bx_est, by_est = fit_offsets(Mx, My)
```

### Plot results

```python
import matplotlib.pyplot as plt

bpm_ids = [bpm.id for bpm in bpms]
quad_ids = [q.id for q in quads]

# ======== Plotting ========
print("X:")
print(f"Nominal launch {Xinit}" )
print(f"Fitted launches by energy {Xinit_est}" )
print("Y:")
print(f"Nominal launch {Yinit}" )
print(f"Fitted launches by energy {Yinit_est}" )
fig, axs = plt.subplots(2, 2, figsize=(10, 6), tight_layout=True)
axs = axs.ravel()


plot_offsets(axs[0], bx1, bx_est, bpm_ids, "BPM X offsets", est2=None)
plot_offsets(axs[1], by1, by_est, bpm_ids, "BPM Y offsets", est2=None)
plot_offsets(axs[2], dx1, dx_est, quad_ids, "QUAD X offsets", est2=None)
plot_offsets(axs[3], dy1, dy_est, quad_ids, "QUAD Y offsets", est2=None)

plt.suptitle("Recovered vs Ground Truth Offsets", fontsize=12)
plt.show()
```

```text
X:
Nominal launch (1e-05, -3e-06)
Fitted launches by energy [[ 1.60155525e-05 -4.07101215e-06]
 [ 1.73927838e-05 -3.71983455e-06]
 [ 1.19042015e-05 -3.05089968e-06]]
Y:
Nominal launch (-1e-05, 2e-06)
Fitted launches by energy [[7.71660397e-06 2.25862458e-06]
 [9.10388751e-06 2.29128445e-06]
 [2.05753884e-06 2.00307877e-06]]
```

![BBA tutorial figure](/img/tutorials/bba/bba_24_1.png)
