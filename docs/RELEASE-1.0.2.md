Draft of the next version. Not released.

### Changes since 1.0.1

- **Windows, faster start with the old shader compiler:** if Direct3D 12 falls back to FXC, the start no longer prepares the resolutions that you don't use. The first switch to another resolution by hand can take longer then. Auto still returns to 1x at once. Other systems and compilers start as before.
