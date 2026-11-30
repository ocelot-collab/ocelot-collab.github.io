---
title: Beam file interchange
sidebar_position: 6
---

# Transfer a bunch between tracking sections

A native `.npz` file stores the six `ParticleArray` coordinate rows, macroparticle charges, reference energy `E` in GeV and lattice position `s` in metres. Use it at a section boundary when the next calculation needs the same reference particle and coordinate convention.

```python
import numpy as np
import ocelot as ocl

beam = ocl.generate_parray(nparticles=1000, energy=0.130, charge=250e-12)
ocl.save_particle_array("section_exit.npz", beam)
restored = ocl.load_particle_array("section_exit.npz")
np.testing.assert_array_equal(restored.rparticles, beam.rparticles)
np.testing.assert_array_equal(restored.q_array, beam.q_array)
assert restored.E == beam.E and restored.s == beam.s
```

| File or dataset | Interface | Check when exchanging data |
|---|---|---|
| Ocelot `.npz` | `load_particle_array`, `save_particle_array` | Row 4 is the arrival-time offset in metres, positive for later arrival. Row 5 is energy deviation divided by reference momentum times c. |
| ASTRA `.ast`, `.001` | Load either extension. Write `.ast`. | ASTRA stores a reference-particle record separately. The adapter reconstructs an output reference, so an exported file can differ from the input. Compare reconstructed energies, arrival times and charge after conversion. |
| CSRtrack `.fmt1` | `load_particle_array`, `save_particle_array` | Use the format-specific conversion to account for the external reference particle and trajectory coordinates. |
| ParticleGroup HDF5 `.h5` | `load_particle_array`, `save_particle_array` with the `pmd` extra | The extension selects the ParticleGroup adapter. Confirm the dataset schema before loading. |
| openPMD series | `read_openpmd_to_parray`, `write_parray_to_openpmd` in `ocelot.adaptors.openpmd` with the `openpmd` extra | Identify the iteration and species. The reader accepts a reference Lorentz factor and reference position for conversion. |

For multi-section studies, the [section tracking regression](https://github.com/ocelot-collab/ocelot/blob/dev/unit_tests/ebeam_test/section_track/section_track_test.py) demonstrates process selection and tracking through successive sections. [Coordinate conventions](../OCELOT%20fundamentals/coordinate_system.md) · [Source for format dispatch](https://github.com/ocelot-collab/ocelot/blob/dev/ocelot/cpbd/io.py)
