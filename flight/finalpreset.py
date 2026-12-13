"""Production sampling for single-camera sequence, optically stable sampling within each span."""
def configure(s,k,n):
    t=(k-1)/24.
    s.render.use_motion_blur=True
    s.render.motion_blur_shutter=.326 if t<=18.5 else .305
    s.render.compositor_device='GPU'
    c=s.cycles;c.use_adaptive_sampling=True;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_use_gpu=True
    c.adaptive_threshold=.04;c.adaptive_min_samples=8;c.volume_step_rate=5.35;c.volume_max_steps=64
    c.max_bounces=2;c.diffuse_bounces=1;c.glossy_bounces=1;c.volume_bounces=0
    c.transparent_max_bounces=48
    # Multiple camera-only transmission layers stack at the curved limb. Keep paths alive across both cloud shells.
    c.min_transparent_bounces=12 if t>=27.35 else 0
    c.use_animated_seed=False;c.seed=83
    c.samples=n
    if t<4.75:
        c.samples=max(n,24);c.adaptive_min_samples=9;c.adaptive_threshold=.034
    elif t<19.2:
        c.samples=max(n,20)
    elif t<25.5:
        c.samples=max(n,22);c.volume_max_steps=77;c.volume_step_rate=4.68
    elif t<30.8:
        c.samples=max(n,24);c.volume_max_steps=81;c.volume_step_rate=4.31
    else:
        c.samples=max(n,24);c.adaptive_min_samples=9;c.adaptive_threshold=.031
