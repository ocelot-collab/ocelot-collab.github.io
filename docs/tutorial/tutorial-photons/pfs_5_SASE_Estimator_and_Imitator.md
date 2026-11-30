---
sidebar_position: 5
title: 5. SASE estimation and imitation
---
<small>
*This notebook was created by Svitozar Serkez. Source and license info is on [GitHub](https://github.com/ocelot-collab/ocelot). August 2019.*
</small>

# [5. SASE estimation and imitation (unfinished)](https://github.com/ocelot-collab/ocelot/blob/dev/demos/ipython_tutorials/pfs_5_SASE_Estimator_and_Imitator.ipynb)


```python
import matplotlib.pyplot as plt
from ocelot.common.ocelog import ocelog

%matplotlib inline 
import numpy as np
import logging

#ocelog.setLevel(logging.ERROR)
#ocelog.setLevel(logging.DEBUG)
ocelog.setLevel(logging.INFO)
plt.clf()
#%matplotlib notebook
```
```text
    initializing ocelot...
    <Figure size 640x480 with 0 Axes>
```

## Contents
1. [SASE estimator](#estimator)
2. [SASE imitator](#imitator)

<a id='estimator'></a>
## SASE estimator
The estimator uses electron slice parameters to estimate gain and average saturation power. Treating the slices independently approximates a bunch that varies slowly over a cooperation length. The example uses `beamlat2fel` to smooth the beam and calculate effective beta functions from the lattice. In the reviewed development implementation its final gain calculation uses the planar Ming Xie model. For an explicit model or polarization, pass the slice parameters to `beam2fel(beam, lu, K_peak, iwityp=..., method=...)`. Use `method="ssy_opt"` for the optimum-beta approximation. [Ming Xie (2000)](https://doi.org/10.1016/S0168-9002(00)00114-5) · [Saldin, Schneidmiller and Yurkov (2004)](https://doi.org/10.1016/j.optcom.2004.02.071)

First, let us generate the beam and lattice objects


```python
from ocelot.cpbd.beam import generate_beam
from ocelot.gui.beam_plot import plot_beam

beam = generate_beam(E=14.0, dE=4e-3, I=5000, l_beam=10e-6, emit_n=0.8e-6, beta=40, l_window=30e-6, shape='gaussian', chirp=0.0001)
plot_beam(beam, figsize=2)
```
```text
    [INFO    ] generating electron beam distribution
    [INFO    ] : plotting beam
```


    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_5_1.png)
    



```python
from ocelot.utils.xfel_utils import create_fel_lattice, prepare_el_optics
from ocelot.gui.accelerator import plot_opt_func

#lat_pkg = create_fel_beamline('EuXFEL_SASE1')
lat_pkg = create_fel_lattice(
                    und_N = 35,
                    und_L = 5,
                    und_l = 0.04,
                    und_Kx = 0,
                    und_Ky = 0,
                    inters_L = 1.08,
                    inters_K = 'K_und',
                    inters_phi=0,
                    quad_L = 0.4,
                    quad_K = 0,
                    phs_L = 0.0,
                    quad_start = 'd')

E_photon=8000
beta_av=20
prepare_el_optics(beam, lat_pkg, E_photon, beta_av, s=None)
lat = lat_pkg[0]

#tws0 = Twiss(beam.pk())
#tws = twiss(lat, tws0=tws0)
#plot_opt_func(lat, tws, top_plot=["E"], legend=False)
#plt.show()
```

There are several ways to estimate SASE power growth


```python
from ocelot.rad.fel_estimator import beamlat2fel

#fel = beam2fel(beam, lu=0.04, K_peak=3, iwityp=0)
fel = beamlat2fel(beam, lat, smear_m=None, method='mxie', qf=0) #slower, propagates the beam through the magnettic lattice to estimate average beta of poorly matched slices
#fel = parraylat2fel(parray, lat, step=1e-7) # would convert parray to beam and execute beamlat2fel
print('zsat = {:.2f}'.format(fel.z_sat_min))
print('E_pulse_sat = {:.2f} uJ'.format(fel.E() * 1e6))
```
```text
    [INFO    ] estimating fel from beam and lat


    zsat = 79.94
    E_pulse_sat = 1145.56 uJ
```

Results can be plotted using the following functions


```python
from ocelot.gui.beam_plot import (
    plot_estimator_energy_evo, plot_estimator_power_evo, plot_estimator_power_z,
    plot_estimator_spectrogram, plot_estimator_spectrum,
)

#fel.log('print')
plot_estimator_power_z(fel, und_duty_factor=5/6.08)
plot_estimator_spectrogram(fel)
plot_estimator_spectrum(fel)
plot_estimator_power_evo(fel, und_duty_factor=5/6.08)
plot_estimator_energy_evo(fel, und_duty_factor=5/6.08)
```


    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_0.png)
    



    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_1.png)
    



    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_2.png)
    



    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_3.png)
    



    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_4.png)
    





    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_10_5.png)
    




```python
from ocelot.common.globals import speed_of_light

np.trapezoid(fel.P_sn, fel.s / speed_of_light)
```



```text
    1.8487665968771016e-10
```


<a id='imitator'></a>
## SASE imitator

One can imitate SASE by simulating Gaussian noise and multiplying it by power profile and spectrum profile envelopes in the time and frequency domains respectively, see [T. Pfeifer et al. “Partial-coherence method to model experimental free-electron laser pulse statistics”. In: Opt. Lett. 35.20 (2010), p. 3441](https://doi.org/10.1364/OL.35.003441)
The `imitate_sase_dfl` function will yield `RadiationField` object, based on `generate_gaussian_dfl`, except longitudinally both the amplitudes and phases are modified to yield SASE like spectrum and power. Therefore only the spectral properties of SASE radiation are imitated, while transverse distribution is gaussian, which strictly speaking is not the case.


```python
from ocelot.common.globals import h_eV_s, speed_of_light
from ocelot.optics.new_wave import imitate_sase_dfl

help(imitate_sase_dfl)

E_pohoton = 16000 #central photon energy [eV]
kwargs={'xlamds':(h_eV_s * speed_of_light / E_pohoton), #[m] - central wavelength
        'shape':(101,101,300),           #(x,y,z) shape of field matrix (reversed) to dfl.fld
        'dgrid':(200e-6,200e-6,15e-6), #(x,y,z) [m] - size of field matrix
        'power_rms':(3e-6,10e-6,2e-6),#(x,y,z) [m] - rms size of the radiation distribution (gaussian)
        'power_center':(0,0,None),     #(x,y,z) [m] - position of the radiation distribution
        'power_angle':(0,0),           #(x,y) [rad] - angle of further radiation propagation
        'power_waistpos':(-5,-15),     #(Z_x,Z_y) [m] downstrean location of the waist of the beam
        'wavelength':None,             #central frequency of the radiation, if different from xlamds
        'zsep':None,                   #distance between slices in z as zsep*xlamds
        'freq_chirp':0,                #dw/dt=[1/fs**2] - requency chirp of the beam around power_center[2]
        #'en_pulse':1e-6,               #total energy or max power of the pulse, use only one
        'power':1e8,
        'rho':1e-4
        }
dfl = imitate_sase_dfl(**kwargs);
```
```text
    [INFO    ] imitating SASE radiation
    [INFO    ] : generating radiation field of shape (nz,ny,nx): (101, 101, 300)
    [INFO    ] : generating 1d radiation field imitating SASE


    Help on function imitate_sase_dfl in module ocelot.optics.wave:
    
    imitate_sase_dfl(xlamds, rho=0.0002, seed=None, **kwargs)
        imitation of SASE radiation in 3D
        
        xlamds - wavelength of the substracted fast-varying component
        rho - half of the expected FEL bandwidth
        **kwargs identical to generate_dfl()
        
        returns RadiationField object
```



```python
from ocelot.gui.dfl_plot import plot_dfl

plot_dfl(dfl, domains = 'st', figsize=2)
plot_dfl(dfl, domains = 'sf', figsize=2)
```
```text
    [INFO    ] : plotting radiation field (dfl)
    [INFO    ] : : domains=st
```


    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_14_1.png)
    

```text
    [INFO    ] : plotting radiation field (dfl)
    [INFO    ] : : domains=sf
```


    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_14_3.png)
    


We can study longitudinal Wigner distribution of this SASE-like radiation.
extensively discussed in https://journals.iucr.org/s/issues/2021/01/00/co5148/


```python
from ocelot.gui.dfl_plot import plot_wigner
from ocelot.optics.wave import dfl2wig

plot_wigner(dfl2wig(dfl, pad=2))
```
```text
    [INFO    ] calculating Wigner distribution from dfl (on-axis fillament)
    [INFO    ] : evaluating wigner distribution from 1 event(s)
    [INFO    ] : : plotting Wigner distribution
```


    
![png](/img/pfs_5_SASE_Estimator_and_Imitator_files/pfs_5_SASE_Estimator_and_Imitator_16_1.png)
    

