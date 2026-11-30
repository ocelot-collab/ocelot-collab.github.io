---
sidebar_position: 2
title: Ocelot Coordinate System
description: Introduction to Ocelot basics
---

# Ocelot Coordinate System

`ParticleArray` stores each electron's state in the order
$(x, p_x, y, p_y, \tau, p)$. The transverse positions and $\tau$ are in metres.
The other three coordinates are dimensionless.

| Coordinate | Definition |
|---|---|
| $x,y$ | Transverse positions at the observation plane. |
| $p_x,p_y$ | Transverse momentum components divided by the reference momentum $P_0$. |
| $\tau$ | $c(t-t_{\rm ref})$ at the same observation plane. Positive values denote later arrival, negative values earlier arrival. |
| $p$ | $(E-E_0)/(P_0c)$, where $E$ and $E_0$ are total particle and reference energies. `ParticleArray.E` stores $E_0$ in GeV. |

For an electron, $P_0c=\sqrt{E_0^2-(m_ec^2)^2}$. At constant reference
velocity $\beta_0c$, travel along reference arc length $s$ takes
$s/(\beta_0 c)$. With the entrance time chosen as zero, $\tau=ct-s/\beta_0$.
In an accelerating lattice use the reference arrival time accumulated along
the trajectory.

### Momentum, slope and observation plane

In a Cartesian frame the trajectory slope is $dX/dZ=P_X/P_Z$.
Approximating it by $P_X/P_0$ requires $P_Z\simeq P_0$. This distinction
matters for particles with appreciable angle or energy offset.

`RungeKuttaGlobalTM` reports normalized mechanical momentum on a plane of
constant Cartesian $Z$. `RungeKuttaOcelotTM` uses the plane normal to the
bent reference trajectory at $s$. The low-level `rk_track_in_field` routine
uses Cartesian slopes. When comparing codes, specify the observation plane,
the sign of the time coordinate and the momentum definition. A conversion
to canonical transverse momentum inside a magnetic field also requires the
vector potential in the chosen gauge. [Runge–Kutta tracking](../trasfer-maps/runge-kutta.md)
