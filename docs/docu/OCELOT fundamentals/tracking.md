---
sidebar_position: 7
title: Tracking
description: Particle tracking through a magnetic lattice with optional envelope calculation.
---

# [`track`](https://github.com/ocelot-collab/ocelot/blob/6a8abed5b714fb9447d227d72de1f5c208d2b7f9/ocelot/cpbd/track.py#L450) function


The `track` function is a core component in Ocelot for simulating particle beam dynamics through a [`MagneticLattice`](magnet-lattice.md). 
It applies transformations from lattice elements and physics processes (like [Space Charge](../physics-processes/sc.md),  [Wakefields](../physics-processes/wake.md) and etc.) to a [`ParticleArray`](particle-array.md). 
Optionally, it calculates beam envelope (Twiss) parameters at specified intervals using the [`get_envelope`](../functions/get_envelope.md) function.

## Function Signature

```python
from ocelot.cpbd.track import track

# p_array is advanced in place.
tws_track, p_array = track(
    lattice, p_array, navi=None, print_progress=True, calc_tws=True,
    bounds=None, return_df=False, overwrite_progress=True, slice=None,
    twiss_disp_correction=False, get_twiss=None,
)
```

## Description

The `track` function simulates the passage of a [`ParticleArray`](particle-array.md) through a given [`MagneticLattice`](magnet-lattice.md). It utilizes a [`Navigator`](navigator.md) to determine the sequence of optical element transformations (transfer maps) and physics processes to apply.

-   At each step dictated by the navigator, the corresponding transfer maps are applied to the `p_array`.
-   Subsequently, any physics processes scheduled for that step are applied.
-   If `calc_tws` is true, beam statistics (Twiss parameters, moments, etc.) are calculated from the `p_array` using the [`get_envelope`](../functions/get_envelope.md) function after each step. These intermediate Twiss parameters are accumulated and returned.
-   The tracking continues until the end of the lattice is reached or the particle array becomes empty.

## Parameters

-   **`lattice`** ([`MagneticLattice`](magnet-lattice.md))
    The magnetic lattice structure through which the particles will be tracked.

-   **`p_array`** ([`ParticleArray`](particle-array.md))
    The input array of particles to be tracked. This array is modified in place.

-   **`navi`** ([`Navigator`](navigator.md), optional)
    The navigator object that orchestrates the tracking steps, including the application of physics processes. If `None` (default), a basic `Navigator` is instantiated for the given `lattice` without any physics processes.
    *Note: If providing a custom navigator, ensure its associated lattice is the same as the `lattice` argument.*

-   **`print_progress`** (`bool`, optional, default: `True`)
    If `True`, prints the tracking progress to the console, indicating the current longitudinal position (`z`) and the physics processes being applied.

-   **`calc_tws`** (`bool`, optional, default: `True`)
    If `True`, Twiss parameters and other beam envelope characteristics are calculated from the `p_array` using [`get_envelope`](../functions/get_envelope.md) at the beginning and after each significant step in the lattice. The results are collected and returned. If `False`, this calculation is skipped, and tracking records a default `Twiss` at the start and a position-only sample after each completed step.

-   **`bounds`** (`list`, optional, default: `None`)
    Passed directly to the [`get_envelope`](../functions/get_envelope.md) function when `calc_tws` is `True`. Defines longitudinal bounds `[left_bound, right_bound]` in units of $\sigma_\tau$ (standard deviation of `p_array.tau()`) for slicing the particle distribution before calculating Twiss parameters. If `None`, the full bunch is used.

-   **`return_df`** (`bool`, optional, default: `False`)
    On normal completion, `True` converts the samples to a pandas `DataFrame`, including the position-only samples recorded with `calc_tws=False`.

-   **`overwrite_progress`** (`bool`, optional, default: `True`)
    If `True` and `print_progress` is `True`, the progress message will overwrite the previous message on the same line in the console, creating a dynamic progress bar effect. If `False`, each progress message is printed on a new line.

-   **`slice`** (`str`, optional, default: `None`)
    Passed directly to the [`get_envelope`](../functions/get_envelope.md) function when `calc_tws` is `True` and `bounds` are specified. Determines the reference point for longitudinal slicing:
    -   `None`: Uses the mean of `p_array.tau()` ($\langle \tau \rangle$).
    -   `"Imax"`: Uses the longitudinal position of maximum current.

-   **`twiss_disp_correction`** (`bool`, optional, default: `False`)
    Passed directly to the `auto_disp` parameter of the [`get_envelope`](../functions/get_envelope.md) function when `calc_tws` is `True`. If `True`, [`get_envelope`](../functions/get_envelope.md) will attempt to estimate and subtract the linear dispersion effects from the particle statistics when calculating Twiss parameters. This is useful for obtaining betatron Twiss parameters in dispersive regions.

- **`get_twiss`** (callable, optional). Defaults to `get_envelope`. With `calc_tws=True`, the callback receives `p_array` and the keyword arguments `bounds`, `slice` and `auto_disp` at the start and after each completed step. Return a `Twiss` object.

## Returns

The result is `(tws_track, p_array_final)`. On normal completion the first item contains the initial sample and one sample after every step. The second item is the input particle array advanced in place. If all particles are lost, tracking returns the accumulated list immediately, even with `return_df=True`. That step adds no sample and process finalization is skipped.

:::warning Important: In-Place Modification of `p_array`

The input `p_array` object is modified **in-place** during the execution of the `track` function. Consequently, the returned `p_array_final` is the same object as the input `p_array`, now reflecting its state after tracking.

While returning `p_array_final` might seem redundant given the in-place modification, this behavior is maintained for consistency with existing scripts and a common functional programming pattern of returning outputs. Users should be aware that any references to the original `p_array` outside the function will also point to the modified particle data. If the original state of `p_array` needs to be preserved, create a copy before calling `track()` (e.g., `p_array_copy = p_array.copy()`).
:::

## Key Operations within `track` (Conceptual Flow)

1.  **Initialization:**
    -   A default `Navigator` is created if one isn't provided.
    -   If `calc_tws` is enabled, initial Twiss parameters are calculated using [`get_envelope`](../functions/get_envelope.md) with the specified `bounds`, `slice`, and `twiss_disp_correction` settings. This initial [`Twiss`](twiss.md) object is stored.

2.  **Tracking Loop (Iterating through `navi.get_next_step()`):**
    The navigator yields steps, each typically comprising:
    -   `t_maps`: A list of transfer map objects (e.g., from drift, quadrupole).
    -   `dz`: The length of this step.
    -   `proc_list`: A list of physics process objects to be applied during this step.
    -   `phys_steps`: The integration lengths for each process in `proc_list`.

    For each such step from the navigator:
    -   **Apply Transfer Maps:** Each transfer map in `t_maps` is applied to the `p_array`.
    -   **Apply Physics Processes:** Each physics process in `proc_list` is applied to the `p_array` over its corresponding `z_step`.
    -   **Check Particle Count:** If `p_array.n` reaches zero, tracking returns immediately as described above.
    -   **Calculate Twiss (if enabled):** `get_envelope` is called again on the (now updated) `p_array` with the same `bounds`, `slice`, and `twiss_disp_correction` settings. The `s` coordinate of the resulting `Twiss` object is updated to reflect the current total path length `L`. This new `Twiss` object is appended to `tws_track`.
    -   **Print Progress (if enabled):** Information about the current position `z` and applied processes is printed.

3.  **Finalization:**
    -   On normal completion, the `finalize()` methods of the physics processes registered with the navigator are called.

4.  **Return Values:**
    -   The accumulated list of [`Twiss`](twiss.md) objects (or DataFrame) and the final state of the `p_array` are returned.

## Notes

-   The `p_array` is modified **in place** throughout the tracking. If you need to preserve the initial `p_array`, make a copy before calling `track` (e.g., `p_array_copy = p_array.copy()`).
-   The accuracy and types of physical effects included depend on the [`Navigator`](navigator.md) setup and the [`PhysProc`](../physics-processes/phys-proc.md) objects added to it.
-   Parameters `bounds`, `slice`, and `twiss_disp_correction` directly influence how the intermediate Twiss parameters are calculated by [`get_envelope`](../functions/get_envelope.md), allowing for flexible analysis (e.g., sliced analysis, dispersion-corrected betatron functions).

