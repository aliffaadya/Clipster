from pathlib import Path
import cv2
import numpy as np
import re
import time
import subprocess
import imageio_ffmpeg

def get_video_info(path):
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened():
        raise ValueError("OpenCV tidak dapat membuka video. Pastikan file MP4 valid.")
    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps=float(cap.get(cv2.CAP_PROP_FPS))
    frame_count=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    cap.release()
    if width<=0 or height<=0 or fps<=0 or frame_count<=0:
        raise ValueError("Informasi video tidak valid atau video tidak memiliki frame.")
    return {"width":width,"height":height,"fps":fps,"frame_count":frame_count,"duration":frame_count/fps}

def format_duration(seconds):
    seconds=max(0,int(seconds))
    h,rem=divmod(seconds,3600)
    m,s=divmod(rem,60)
    return f"{h:02d}:{m:02d}:{s:02d}"

def read_frame_at(path,seconds):
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened(): raise ValueError("Video tidak dapat dibuka.")
    cap.set(cv2.CAP_PROP_POS_MSEC,max(0,float(seconds))*1000)
    ok,frame=cap.read()
    cap.release()
    if not ok: raise ValueError("Frame pada waktu tersebut tidak dapat dibaca.")
    return frame

def extract_three_frames(path):
    info=get_video_info(path)
    # Pilih tiga titik berbeda; untuk video sangat pendek, gunakan indeks frame unik.
    indexes=sorted(set([0, max(0,(info["frame_count"]-1)//2), max(0,info["frame_count"]-1)]))
    while len(indexes)<3 and info["frame_count"]>=3:
        for candidate in range(info["frame_count"]):
            if candidate not in indexes:
                indexes.append(candidate)
                break
        indexes=sorted(indexes)
    if len(indexes)<3 and info["frame_count"]<3:
        indexes=(indexes+[indexes[-1]]*3)[:3]
    results=[]
    cap=cv2.VideoCapture(str(path))
    for idx in indexes[:3]:
        cap.set(cv2.CAP_PROP_POS_FRAMES,idx)
        ok,frame=cap.read()
        if not ok: raise ValueError(f"Frame ke-{idx} tidak dapat dibaca.")
        results.append((idx/info["fps"],frame))
    cap.release()
    return results

def create_frame_difference(frame1,frame2):
    diff=cv2.absdiff(frame1,frame2)
    return cv2.cvtColor(diff,cv2.COLOR_BGR2RGB)

def safe_output_path(output_dir,label):
    output_dir=Path(output_dir); output_dir.mkdir(parents=True,exist_ok=True)
    stamp=time.strftime("%Y%m%d_%H%M%S")+f"_{time.time_ns()%1000000:06d}"
    clean=re.sub(r"[^a-zA-Z0-9_-]+","_",label.strip()).strip("_") or "hasil"
    return output_dir/f"clipster_{clean}_{stamp}.mp4"

def _writer(path,fps,size):
    writer=cv2.VideoWriter(str(path),cv2.VideoWriter_fourcc(*"mp4v"),fps,size)
    if not writer.isOpened():
        writer.release()
        raise RuntimeError("Tidak dapat membuat file MP4. Periksa codec OpenCV dan izin folder output.")
    return writer

def _transform_dimensions(width,height,params):
    w,h=width,height
    if params.get("resize_on"):
        choice=params.get("resize","Ukuran asli")
        if choice=="50% dari ukuran asli": w,h=max(1,width//2),max(1,height//2)
        elif choice=="75% dari ukuran asli": w,h=max(1,int(width*.75)),max(1,int(height*.75))
        elif choice=="1280 × 720": w,h=1280,720
        elif choice=="640 × 360": w,h=640,360
    if params.get("rotation") in ("90°","270°"): w,h=h,w
    return w,h

def process_video(input_path,output_dir,label,params):
    info=get_video_info(input_path)
    cap=cv2.VideoCapture(str(input_path))
    if not cap.isOpened(): raise ValueError("Video sumber tidak dapat dibuka.")
    fps,width,height=info["fps"],info["width"],info["height"]
    out_path=safe_output_path(output_dir,label)

    if label=="slicing":
        start=float(params["start"]); end=float(params["end"])
        if start<0 or end<=start or start>=info["duration"]:
            cap.release(); raise ValueError("Rentang waktu slicing tidak valid.")
        start_frame=max(0,int(round(start*fps)))
        end_frame=min(info["frame_count"],int(round(end*fps)))
        if end_frame<=start_frame:
            cap.release(); raise ValueError("Durasi potongan terlalu pendek.")
        cap.set(cv2.CAP_PROP_POS_FRAMES,start_frame)
        writer=_writer(out_path,fps,(width,height))
        written=0
        for _ in range(end_frame-start_frame):
            ok,frame=cap.read()
            if not ok: break
            writer.write(frame); written+=1
        writer.release(); cap.release()
        if written==0:
            out_path.unlink(missing_ok=True)
            raise RuntimeError("Tidak ada frame yang berhasil dipotong.")
        return make_browser_compatible(out_path)

    out_w,out_h=width,height
    if label=="transformasi":
        out_w,out_h=_transform_dimensions(width,height,params)
    writer=_writer(out_path,fps,(out_w,out_h))
    written=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            if label=="pengolahan_frame":
                mode=params.get("mode")
                if mode=="Grayscale":
                    gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
                    frame=cv2.cvtColor(gray,cv2.COLOR_GRAY2BGR)
                elif mode=="Brightness & Contrast":
                    frame=cv2.convertScaleAbs(frame,alpha=float(params.get("contrast",1.0)),beta=int(params.get("brightness",0)))
                else:
                    raise ValueError("Metode pengolahan frame tidak dikenali.")
            elif label=="transformasi":
                if params.get("resize_on"):
                    choice=params.get("resize","Ukuran asli")
                    if choice=="50% dari ukuran asli": target=(max(1,width//2),max(1,height//2))
                    elif choice=="75% dari ukuran asli": target=(max(1,int(width*.75)),max(1,int(height*.75)))
                    elif choice=="1280 × 720": target=(1280,720)
                    elif choice=="640 × 360": target=(640,360)
                    else: target=(width,height)
                    frame=cv2.resize(frame,target,interpolation=cv2.INTER_AREA)
                rotation=params.get("rotation","Tidak ada")
                if rotation=="90°": frame=cv2.rotate(frame,cv2.ROTATE_90_CLOCKWISE)
                elif rotation=="180°": frame=cv2.rotate(frame,cv2.ROTATE_180)
                elif rotation=="270°": frame=cv2.rotate(frame,cv2.ROTATE_90_COUNTERCLOCKWISE)
                flip=params.get("flip","Tidak ada")
                if flip=="Horizontal": frame=cv2.flip(frame,1)
                elif flip=="Vertikal": frame=cv2.flip(frame,0)
            elif label=="watermark":
                text=str(params.get("text","Clipster")).strip()
                if not text: raise ValueError("Teks watermark tidak boleh kosong.")
                scale={"Kecil":.5,"Sedang":.8,"Besar":1.2}.get(params.get("scale"),.8)
                color={"Putih":(255,255,255),"Hitam":(0,0,0),"Merah":(0,0,255),"Biru":(255,0,0)}.get(params.get("color"),(255,255,255))
                thickness=max(1,int(scale*2))
                (tw,th),_=cv2.getTextSize(text,cv2.FONT_HERSHEY_SIMPLEX,scale,thickness)
                margin=20; pos=params.get("position","Kanan bawah")
                if pos=="Kiri atas": x,y=margin,th+margin
                elif pos=="Kanan atas": x,y=max(margin,width-tw-margin),th+margin
                elif pos=="Kiri bawah": x,y=margin,height-margin
                else: x,y=max(margin,width-tw-margin),height-margin
                overlay=frame.copy()
                cv2.putText(overlay,text,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,color,thickness,cv2.LINE_AA)
                frame=cv2.addWeighted(overlay,float(params.get("opacity",.7)),frame,1-float(params.get("opacity",.7)),0)
            if frame.shape[1]!=out_w or frame.shape[0]!=out_h:
                frame=cv2.resize(frame,(out_w,out_h),interpolation=cv2.INTER_AREA)
            writer.write(frame); written+=1
    except Exception:
        writer.release(); cap.release(); out_path.unlink(missing_ok=True)
        raise
    writer.release(); cap.release()
    if written==0:
        out_path.unlink(missing_ok=True)
        raise RuntimeError("Tidak ada frame yang berhasil diproses.")
    return make_browser_compatible(out_path)


def make_browser_compatible(path):
    """Transcode OpenCV mp4v output to H.264/yuv420p for reliable browser playback."""
    path=Path(path)
    temp=path.with_name(path.stem+"_h264.mp4")
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    command=[
        ffmpeg,"-y","-i",str(path),"-map","0:v:0","-map","0:a?","-c:v","libx264",
        "-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",
        "-c:a","aac","-b:a","128k",str(temp)
    ]
    try:
        completed=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=900)
        if completed.returncode!=0 or not temp.exists() or temp.stat().st_size==0:
            raise RuntimeError(completed.stderr[-1200:] or "Konversi H.264 gagal.")
        temp.replace(path)
    except Exception as exc:
        temp.unlink(missing_ok=True)
        path.unlink(missing_ok=True)
        raise RuntimeError(f"Gagal menyiapkan video agar dapat diputar di browser. Pastikan imageio-ffmpeg terpasang. Detail: {exc}")
    return _validate_output(path)

def normalize_uploaded_video(input_path, output_path):
    """Normalize uploaded MP4 to browser-friendly H.264 for preview and later processing."""
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    output_path=Path(output_path)
    command=[
        ffmpeg,"-y","-i",str(input_path),"-map","0:v:0","-map","0:a?","-c:v","libx264",
        "-preset","veryfast","-crf","22","-pix_fmt","yuv420p","-movflags","+faststart",
        "-c:a","aac","-b:a","128k",str(output_path)
    ]
    completed=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=900)
    if completed.returncode!=0 or not output_path.exists() or output_path.stat().st_size==0:
        output_path.unlink(missing_ok=True)
        raise RuntimeError(completed.stderr[-1200:] or "Video MP4 tidak dapat dikonversi untuk preview.")
    return output_path

def _validate_output(path):
    cap=cv2.VideoCapture(str(path))
    if not cap.isOpened():
        cap.release(); Path(path).unlink(missing_ok=True)
        raise RuntimeError("File hasil dibuat tetapi tidak dapat dibuka kembali. Periksa codec MP4.")
    ok,frame=cap.read()
    cap.release()
    if not ok or frame is None:
        Path(path).unlink(missing_ok=True)
        raise RuntimeError("File hasil kosong atau frame hasil tidak dapat dibaca.")
    return Path(path)
