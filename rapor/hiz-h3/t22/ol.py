import subprocess,sys,numpy as np
def mean(p,w,h):
    r=subprocess.run(["ffmpeg","-v","error","-i",p,"-vf",f"scale={w}:{h},fps=5","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    a=np.frombuffer(r,np.uint8).reshape(-1,h,w,3).astype(float); return a
ref=mean(r"C:\AI\ComfyUI\input\turn_e.mp4",208,368); out=mean(r"v2v_e5_2k.mp4",208,368)
n=min(len(ref),len(out)); ref=ref[:n]; out=out[:n]
mr=ref.reshape(n,-1,3).mean(1); mo=out.reshape(n,-1,3).mean(1)
print("ref RGB",mr.mean(0).round(1),"out RGB",mo.mean(0).round(1))
print("sapma % (ort mutlak /255)",(abs(mr-mo).mean()/255*100).round(2),"; toplam ortalama farki %",(abs(mr.mean(0)-mo.mean(0)).mean()/255*100).round(2))
