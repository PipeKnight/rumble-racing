Draft of the next version. Not released.

### Changes since 1.0.1

- **Windows, faster start with the old shader compiler:** if Direct3D 12 falls back to FXC, the start no longer prepares the resolutions that you don't use. The first switch to another resolution by hand can take longer then. Auto still returns to 1x at once. Other systems and compilers start as before.
- **16:9 as an option, off by default:** the setting "Picture format" in RecompLauncher, or `--widescreen`. You see more at both sides. The race display, the texts, the menus and the films are stretched, because the game has them for 4:3 only. A quick save keeps the format it was made in until the next race begins.
- **Less waiting for the graphics card:** the game no longer waits twice in every picture for the test whether the sun is hidden. This matters most at high resolutions. The sun's glow comes and goes one picture later, and leaves and smoke can fly a little differently than before. The race stays the same.
- **Sound comes back** after a headset or a sound device was gone.
- **Sooner first picture:** the other resolutions are prepared after the start. On Windows with Direct3D 12 the finished programs for the graphics card stay on the disk.
