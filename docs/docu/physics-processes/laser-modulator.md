---
sidebar_position: 6
title: LaserModulator 
description: LaserModulator class
---

# [LaserModulator](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L168) Class

The [`LaserModulator`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/physics_proc.py#L168) class is a subclass of `PhysProc` that simulates the energy modulation of a particle beam in an undulator.
It provides methods to calculate laser wavelength, undulator transport matrix element $R_{56}$, and apply laser modulation to the beam.


### Parameters
- **step** (`int`): Number of navigator unit steps between kicks (default 1). Specify this and the laser parameters below as keyword arguments.

---

## Attributes

- **dE** (`float`): Amplitude of the energy modulation on-axis in [GeV] (default is 12500e-9).
- **Ku** (`float`): The undulator parameter (default is 1.294).
- **Lu** (`float`): The undulator length in meters (default is 0.8).
- **lperiod** (`float`): The undulator period length in meters (default is 0.074).
- **sigma_l** (`float`): The laser pulse length (longitudinal Gaussian sigma) in meters (default is 300e-6).
- **sigma_x** (`float`): The horizontal rms intensity width of the laser in meters (default is equal to `sigma_l`).
- **sigma_y** (`float`): The vertical rms intensity width of the laser in meters (default is equal to `sigma_l`).
- **x_mean** (`float`): Horizontal centre of the laser profile in meters (default is 0).
- **y_mean** (`float`): Vertical centre of the laser profile in meters (default is 0).
- **z_waist** (`float` or `None`): The shift of the laser waist position in meters. If `None`, a simple Gaussian beam model is used.
- **include_r56** (`bool`): Flag to include the R56 effect in the modulation. Default is `False`.
- **laser_peak_pos** (`float`): The laser envelope is centred at `mean(tau) + laser_peak_pos`, in metres. Default is 0.

---

## Methods

### `lambda_ph(self, energy)`
Calculate the wavelength of the laser pulse.

#### Parameters
- **energy** (`float`): The beam energy in [GeV].

#### Returns
- **float**: The laser wavelength in [m].

#### Notes
This method computes the laser wavelength based on the undulator period (`lperiod`), the undulator parameter (`Ku`), and the beam's gamma factor (calculated from the given energy).

---

### `r56(self, energy)`
Calculate the $R_{56}$ for the undulator.

#### Parameters
- **energy** (`float`): The beam energy in [GeV].

#### Returns
- **float**: The value of $R_{56}$ in [m].

#### Notes
This method computes the dispersion-like term introduced by the undulator, dependent on the beam's Lorentz factor (`gamma`) and undulator parameter (`Ku`).

---

### `apply(self, p_array, dz)`
Apply the laser modulation to the particle array over a distance `dz`.

#### Parameters
- **p_array** (`ParticleArray`): The particle array object containing phase space variables.
- **dz** (`float`): The integration step length for applying the modulation.

#### Returns
- `None`

#### Notes
- Verifies the effective undulator length `L` and checks if it matches the undulator length `Lu`. If the lengths do not match, a warning is issued.
- Calculates the laser wavelength `lambda_ph` and wave number `k_ph`.
- Computes the energy modulation amplitude `A` and applies the modulation based on transverse offsets (`x`, `y`), longitudinal offset (`tau`), and a Gaussian profile.
- With `z_waist=None` and `include_r56=True`, the process adds $R_{56}p\,dz/L$ to the arrival-time coordinate after the energy kick. Here $L$ is the distance between the process markers.
- A numeric `z_waist` selects the laser model with diffraction and wavefront curvature. This branch applies only the energy kick, including when `include_r56=True`.


