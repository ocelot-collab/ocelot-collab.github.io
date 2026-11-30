---
sidebar_position: 6
title: 6. Spectral Filtering
---
<small>
*This notebook was created by Svitozar Serkez. Source and license info is on [GitHub](https://github.com/ocelot-collab/ocelot). August 2019.*
</small>

# [6. Spectral Filtering](https://github.com/ocelot-collab/ocelot/blob/dev/demos/ipython_tutorials/pfs_6_spectral_filtering.ipynb)


```python
import logging
import matplotlib.pyplot as plt
import numpy as np

from ocelot.common.globals import h_eV_s, speed_of_light
from ocelot.common.ocelog import ocelog
from ocelot.gui.dfl_plot import plot_dfl, plot_trf, plot_wigner
from ocelot.optics.new_wave import imitate_sase_dfl
from ocelot.optics.wave import TransferFunction, dfl_trf, wigner_dfl

ocelog.setLevel(logging.INFO)
```
```python
    initializing ocelot...

    <Figure size 640x480 with 0 Axes>
```


```python
E_pohoton = 16000 #central photon energy [eV]
kwargs={'xlamds':(h_eV_s * speed_of_light / E_pohoton), #[m] - central wavelength
        'shape':(5,5,1000),           #(x,y,z) shape of field matrix (reversed) to dfl.fld
        'dgrid':(20e-6,20e-6,20e-6), #(x,y,z) [m] - size of field matrix
        'power_rms':(3e-6,10e-6,1e-6),#(x,y,z) [m] - rms size of the radiation distribution (gaussian)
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
```python
    [INFO    ] imitating SASE radiation
    [INFO    ] : generating radiation field of shape (nz,ny,nx): (5, 5, 1000)
    [INFO    ] : generating 1d radiation field imitating SASE
```

To inspect the intensity before filtering, plot it in the space–time and space–frequency domains.

```python
plot_dfl(dfl, domains='st', figsize=2)
plot_dfl(dfl, domains='sf', figsize=2)
```
                                                                   
```python
wig = wigner_dfl(dfl)
plot_wigner(wig, downsample=2)
```
```python
    [INFO    ] : calculating Wigner distribution from dfl (on-axis fillament)
    [INFO    ] : : evaluating wigner distribution from 1 event(s)
    [INFO    ] : : plotting Wigner distribution
```


    
![png](/img/pfs_6_spectral_filtering_files/pfs_6_spectral_filtering_5_1.png)
    



```python
E_filt = 16000
dEE_filt = 1e-4

trf = TransferFunction()
dfl.to_domain('f')

k0 = 2*np.pi * E_filt / h_eV_s / speed_of_light
delta_k = k0 * dEE_filt

trf.k = dfl.grid_kz()
trf.tr = np.exp(-(trf.k-k0)**2 / 2 / delta_k**2)

plot_trf(trf)

dfl_trf(dfl, trf, 'tr', dump_proj=False)
```


    
![png](/img/pfs_6_spectral_filtering_files/pfs_6_spectral_filtering_6_0.png)
    

```python
    [INFO    ] multiplying dfl by trf
```


The next cell applies the same amplitude transmission a second time. The final Wigner distribution shows the two-pass field. For one pass, omit the second `dfl_trf` call and convert the field back to the time domain.

```python
dfl_trf(dfl, trf, 'tr', dump_proj=False)
dfl.to_domain('t')
```
```python
    [INFO    ] multiplying dfl by trf
```


```python
wig = wigner_dfl(dfl)
plot_wigner(wig, downsample=2)
```
```python
    [INFO    ] : calculating Wigner distribution from dfl (on-axis fillament)
    [INFO    ] : : evaluating wigner distribution from 1 event(s)
    [INFO    ] : : plotting Wigner distribution
```


    
![png](/img/pfs_6_spectral_filtering_files/pfs_6_spectral_filtering_8_1.png)
    

