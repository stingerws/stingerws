import bpy,sys
f,out=sys.argv[-5],sys.argv[-4]; w,h,s=int(sys.argv[-3]),int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath=f); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=s; sc.cycles.use_denoising=True; sc.cycles.denoiser='OPENIMAGEDENOISE'
sc.cycles.device='CPU'; sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
sc.cycles.max_bounces=6; sc.cycles.volume_bounces=1; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast' if False else 'None'
sc.render.filepath=out; sc.render.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
