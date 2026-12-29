import sys; sys.argv=['x','--']; sys.path.insert(0,'/home/claude/real')
exec(open('/home/claude/real/pen5.py').read())
c=sc.cycles; r=sc.render
def go(tag,look_,w,h,smp,thr,dq,pre,mb=6):
    r.resolution_x,r.resolution_y=w,h; c.samples=smp; c.adaptive_threshold=thr; c.adaptive_min_samples=4; c.denoising_quality=dq; c.denoising_prefilter=pre; c.max_bounces=mb; c.glossy_bounces=3; r.filepath=f"/home/claude/real/test/{tag}.png"; t0=time.time(); bpy.ops.render.render(write_still=True); print("S",tag,round(time.time()-t0,1),flush=True)
look("hero")
go("h0","",720,1280,12,.1,"FAST","NONE"); go("h1","",720,1280,12,.1,"FAST","NONE"); go("h2","",720,1280,6,.1,"FAST","NONE",4); go("h3","",576,1024,12,.1,"FAST","NONE",4); go("h4","",540,960,8,.1,"FAST","NONE",4)
c.use_denoising=False; go("h5","",540,960,8,.1,"FAST","NONE",4)
