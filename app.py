from pathlib import Path
import streamlit as st
import cv2
import numpy as np
import tempfile
import subprocess
import hashlib
import shutil
import os
from modules.video_utils import (
    get_video_info, extract_three_frames, process_video,
    create_frame_difference, format_duration, normalize_uploaded_video
)

BASE=Path(__file__).resolve().parent
OUT=BASE/"output"
OUT.mkdir(exist_ok=True)

st.set_page_config(page_title="Clipster | Video Processing Studio",layout="wide",initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');
:root{--bg:#F5F2EE;--paper:#FFFFFF;--soft:#F1EBE8;--ink:#302D32;--muted:#68636A;--line:#DED8D4;--rose:#D9BDB7;--lav:#8C7A9D;--plum:#594953}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)!important}
.stApp,[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:var(--bg)!important}
header[data-testid="stHeader"]{background:transparent!important}
h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;color:var(--ink)!important}
p,li,label,[data-testid="stMarkdownContainer"],[data-testid="stMarkdownContainer"] p{color:var(--ink)!important}
small,[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p{color:var(--muted)!important}
section[data-testid="stSidebar"]{background:#EAE3DE!important;border-right:1px solid #D8CEC8}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] strong{color:var(--ink)!important}
section[data-testid="stSidebar"] hr{border-color:#D7CCC6!important}
.topbar{background:linear-gradient(110deg,#594953,#765D68);padding:18px 25px;border-radius:0 0 16px 16px;margin:-4rem -1rem 1.35rem -1rem;display:flex;justify-content:space-between;align-items:center;box-shadow:0 5px 18px rgba(64,48,56,.10)}
.brand{font-family:'Manrope';font-size:26px;font-weight:800;color:#FFF!important}
.brand small{display:block;color:#F3E5E0!important;font-size:10px;letter-spacing:1.8px}
.kicker{font-size:11px;letter-spacing:1.7px;font-weight:800;color:#98605D!important;text-transform:uppercase}
.filetitle{font-family:'Manrope';font-size:29px;font-weight:800;color:#302D32!important}
.metric{background:#fff;border:1px solid #DED8D4;border-radius:12px;padding:12px}
.metric .label{font-size:10px;letter-spacing:1px;font-weight:800;color:#777078}
.metric .value{font-size:20px;font-weight:800;color:#302D32}
hr{border-color:#DED8D4!important}
div.stButton>button,.stDownloadButton>button,[data-testid="stBaseButton-secondary"]{
 background:#F0E7E3!important;color:#493D46!important;border:1px solid #D6C4C0!important;border-radius:10px!important;font-weight:700!important;min-height:40px
}
div.stButton>button:hover,.stDownloadButton>button:hover{background:#E5D3CF!important;color:#302D32!important;border-color:#B98D88!important}
div.stButton>button[kind="primary"],[data-testid="stBaseButton-primary"]{
 background:#D9BDB7!important;color:#493D46!important;border:1px solid #CBA9A2!important;
 font-weight:700!important
}
div.stButton>button[kind="primary"]:hover,[data-testid="stBaseButton-primary"]:hover{
 background:#E9D7D2!important;color:#302D32!important;border-color:#B98D88!important
}
[data-testid="stSidebar"] .stButton>button{width:100%;text-align:left;background:#F8F5F2!important;color:#493D46!important;border-color:#D9CECA!important}
[data-testid="stSidebar"] .stButton>button:hover{background:#E9DCD7!important}
div[data-testid="stFileUploader"]{background:#FFFEFC!important;border:1.5px dashed #B98D88!important;border-radius:13px;padding:9px;color:#302D32!important}
div[data-testid="stFileUploader"] *{color:#302D32!important}
[data-testid="stFileUploaderDropzone"],section[data-testid="stFileUploaderDropzone"],div[data-testid="stFileUploaderDropzone"]{
 background:#F6F0ED!important;background-color:#F6F0ED!important;border:1px dashed #C9B6AF!important;border-radius:10px!important;color:#302D32!important
}
[data-testid="stFileUploaderDropzone"] *{color:#302D32!important;fill:#594953!important}
[data-testid="stFileUploaderDropzone"] button{background:#EADBD6!important;color:#493D46!important;border:1px solid #D6C4C0!important}

/* Tombol X untuk menghapus file unggahan terlihat jelas. */
[data-testid="stFileUploader"] button[aria-label*="Remove"],
[data-testid="stFileUploader"] button[title*="Remove"]{
 background:#EADBD6!important;border:1px solid #C9B6AF!important;
 border-radius:50%!important;color:#493D46!important;opacity:1!important;
}
[data-testid="stFileUploader"] button[aria-label*="Remove"] svg,
[data-testid="stFileUploader"] button[title*="Remove"] svg{
 fill:#493D46!important;color:#493D46!important;stroke:#493D46!important;
}
[data-testid="stFileUploaderDropzone"] small,[data-testid="stFileUploaderDropzone"] span,[data-testid="stFileUploaderDropzone"] p{color:#514950!important}
input,textarea,[data-baseweb="input"] input,[data-baseweb="textarea"] textarea{background:#fff!important;color:#302D32!important}
[data-baseweb="select"]>div{background:#fff!important;color:#302D32!important;border-color:#D6CECA!important}
[data-baseweb="popover"],[data-baseweb="menu"]{background:#fff!important;color:#302D32!important}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input{background:#fff!important;color:#302D32!important;border-color:#D6CECA!important}
[data-testid="stSlider"]{color:#302D32!important}
/* Lapisan luar dialog: meredupkan dashboard seperti modal TurboScribe. */
[data-testid="stDialog"]{
 background:rgba(35,30,34,.48)!important;
}
/* Lapisan pembungkus dialog harus putih solid, bukan transparan.
   Latar dashboard tetap diredupkan oleh overlay stDialog di belakangnya. */
[data-testid="stDialog"]>div{
 background:#FFFEFC!important;
 background-color:#FFFEFC!important;
 color:#302D32!important;
 color-scheme:light!important;
 border:1px solid #DED8D4!important;
 border-radius:18px!important;
 box-shadow:0 18px 55px rgba(30,24,28,.24)!important;
}
/* Pastikan elemen dialog dan area kontennya juga memiliki latar putih solid. */
[data-testid="stDialog"] [role="dialog"],
[data-testid="stDialog"] [aria-modal="true"],
div[role="dialog"],div[aria-modal="true"]{
 background:#FFFEFC!important;
 background-color:#FFFEFC!important;
 color:#302D32!important;
 color-scheme:light!important;
 border:1px solid #DED8D4!important;
 border-radius:18px!important;
 box-shadow:0 18px 55px rgba(30,24,28,.24)!important;
}
[data-testid="stDialog"] [data-testid="stVerticalBlock"],
[data-testid="stDialog"] [data-testid="stMainBlockContainer"]{
 background:#FFFEFC!important;
 background-color:#FFFEFC!important;
}
div[role="dialog"] *,div[aria-modal="true"] *,[data-testid="stDialog"] *{
 color:#302D32
}
div[role="dialog"] [data-testid="stMarkdownContainer"] p,
div[role="dialog"] [data-testid="stCaptionContainer"] p{color:#68636A!important}
div[role="dialog"] h1,div[role="dialog"] h2,div[role="dialog"] h3{color:#302D32!important}
div[role="dialog"] [data-testid="stFileUploader"] *{color:#302D32!important}
div[role="dialog"] .stButton>button{background:#F0E7E3!important;color:#493D46!important}
div[role="dialog"] .stButton>button[kind="primary"]{background:#D9BDB7!important;color:#493D46!important;border-color:#CBA9A2!important}
[data-testid="stAlert"]{background:#F4ECE8!important;border:1px solid #DDC9C3!important;color:#302D32!important}
[data-testid="stAlert"] p{color:#302D32!important}
[data-testid="stVideo"]{border-radius:12px;overflow:hidden;background:#fff!important}
[data-testid="stVideo"] video{background:#fff!important}
[class*="st-key-filename_"] button{
 background:transparent!important;border:0!important;box-shadow:none!important;
 color:#302D32!important;padding:0!important;min-height:unset!important;
 font-weight:700!important;text-align:left!important;justify-content:flex-start!important
}
[class*="st-key-filename_"] button:hover{background:transparent!important;color:#A96562!important;text-decoration:underline}
[class*="st-key-choose_"] button{height:126px!important;min-height:126px!important;width:100%!important;white-space:pre-line!important;text-align:center!important;line-height:1.55!important;display:flex!important;align-items:center!important;justify-content:center!important;padding:14px!important;background:#FFFFFF!important;border:1px solid #DED8D4!important;box-shadow:0 2px 8px rgba(50,45,50,.04)!important;color:#302D32!important}
[class*="st-key-choose_"] button p{white-space:pre-line!important;line-height:1.55!important;color:#302D32!important}
[class*="st-key-choose_"] button:hover{background:#F8F1EE!important;border-color:#B98D88!important}
[class*="st-key-feature_card_"] button{
 min-height:132px!important;height:132px!important;width:100%!important;
 white-space:pre-line!important;text-align:center!important;line-height:1.55!important;
 display:flex!important;align-items:center!important;justify-content:center!important;
 padding:16px!important;background:#FFFFFF!important;border:1.5px solid #DED8D4!important;
 border-radius:14px!important;box-shadow:0 2px 8px rgba(50,45,50,.05)!important;
 color:#302D32!important;font-weight:600!important
}
[class*="st-key-feature_card_"] button p{
 white-space:pre-line!important;line-height:1.55!important;color:#302D32!important;
 font-size:14px!important
}
[class*="st-key-feature_card_"] button:hover{
 background:#F8F1EE!important;border-color:#B98D88!important;transform:translateY(-1px)
}
[class*="st-key-remove_selected_"] button{
 width:auto!important;min-width:0!important;min-height:30px!important;height:30px!important;
 padding:3px 10px!important;margin:0 0 5px 0!important;display:inline-flex!important;
 background:#F7F2EF!important;border:1px solid #DED8D4!important;border-radius:7px!important;
 color:#493D46!important;font-size:13px!important;font-weight:500!important
}
[ class*="st-key-remove_selected_" ] button:hover{background:#F0E7E3!important;border-color:#B98D88!important}
</style>
""",unsafe_allow_html=True)

for key,val in {
    "video_path":None,"video_name":None,"video_info":None,"modal":"",
    "latest_result":None,"upload_version":0,"video_size_bytes":0,"uploaded_signature":None,
    "pending_feature":None
}.items():
    if key not in st.session_state: st.session_state[key]=val

FEATURES=[
 ("","Ekstraksi Frame","Mengambil dan menampilkan minimal tiga frame dari video.","extract"),
 ("","Pengolahan Frame","Menerapkan grayscale serta pengaturan brightness dan contrast pada frame.","process_frame"),
 ("","Frame Difference","Lihat bagian yang berubah dengan membandingkan dua gambar video yang berurutan.","difference"),
 ("","Transformasi Video","Ubah ukuran video, putar arah video, atau balik tampilannya.","transform"),
 ("","Video Slicing","Ambil bagian video saja dengan menentukan waktu mulai dan selesai.","slicing"),
 ("","Watermark Teks","Tambahkan tulisan pada video, misalnya nama pembuat atau identitas video.","watermark")
]
def has_video():
    return bool(st.session_state.video_path and Path(st.session_state.video_path).is_file())
def close_popup():
    st.session_state.modal=""
    # Pilihan fitur tidak disimpan sebagai riwayat setelah dialog ditutup.
    if "selected_features" in st.session_state:
        st.session_state.selected_features=[]
def info_cards(info):
    # Empat informasi inti tetap ada, tetapi istilahnya dibuat lebih akrab.
    vals=[
        ("RESOLUSI VIDEO",f"{info['width']} × {info['height']} piksel"),
        ("FPS",f"{info['fps']:.2f} FPS"),
        ("JUMLAH FRAME",f"{info['frame_count']:,} frame"),
        ("DURASI VIDEO",format_duration(info['duration']))
    ]
    cols=st.columns(4)
    for c,(label,value) in zip(cols,vals):
        c.markdown(f"<div class='metric'><div class='label'>{label}</div><div class='value'>{value}</div></div>",unsafe_allow_html=True)
def _ffmpeg_executable():
    """Cari FFmpeg dari instalasi komputer atau paket imageio-ffmpeg."""
    system_ffmpeg=shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None

def prepare_video_preview(path):
    """Siapkan preview MP4 yang ramah browser; file unduhan tetap file hasil asli."""
    source=Path(path)
    original_info=None
    try:
        original_info=get_video_info(source)
    except Exception:
        original_info=None

    ffmpeg=_ffmpeg_executable()
    if ffmpeg:
        try:
            stamp=f"{source.resolve()}|{source.stat().st_mtime_ns}|{source.stat().st_size}"
            token=hashlib.md5(stamp.encode("utf-8")).hexdigest()[:12]
            cache_dir=Path(tempfile.gettempdir())/"clipster_preview_cache"
            cache_dir.mkdir(parents=True,exist_ok=True)
            converted=cache_dir/f"{source.stem}_{token}_h264.mp4"
            if not converted.exists() or converted.stat().st_size==0:
                cmd=[ffmpeg,"-y","-i",str(source),"-map","0:v:0","-c:v","libx264",
                     "-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
                     "-movflags","+faststart","-an",str(converted)]
                result=subprocess.run(cmd,capture_output=True,text=True,timeout=180)
                if result.returncode==0 and converted.exists() and converted.stat().st_size>0:
                    return converted, original_info or get_video_info(converted), source
        except Exception:
            pass

    # Fallback: use the original file. The download target always remains the original.
    if original_info:
        return source, original_info, source
    return source, None, source

def show_source_preview():
    """Tampilkan video yang akan diproses di setiap alat."""
    preview,preview_info,_=prepare_video_preview(st.session_state.video_path)
    if preview_info:
        st.video(str(preview))
    else:
        st.warning("Video sumber belum dapat ditampilkan. Coba unggah ulang video MP4 yang dapat diputar.")

def make_segment_preview(path,start,end):
    """Buat cuplikan H.264 sementara untuk melihat rentang slicing sebelum dipotong."""
    ffmpeg=_ffmpeg_executable()
    if not ffmpeg or float(end)<=float(start):
        return None
    source=Path(path)
    try:
        stamp=f"{source.resolve()}|{source.stat().st_mtime_ns}|{start}|{end}"
        token=hashlib.md5(stamp.encode("utf-8")).hexdigest()[:12]
        cache_dir=Path(tempfile.gettempdir())/"clipster_preview_cache"
        cache_dir.mkdir(parents=True,exist_ok=True)
        segment=cache_dir/f"slicing_{token}.mp4"
        if not segment.exists() or segment.stat().st_size==0:
            cmd=[ffmpeg,"-y","-ss",str(float(start)),"-i",str(source),"-t",
                 str(float(end)-float(start)),"-map","0:v:0","-c:v","libx264",
                 "-preset","veryfast","-crf","25","-pix_fmt","yuv420p",
                 "-movflags","+faststart","-an",str(segment)]
            result=subprocess.run(cmd,capture_output=True,text=True,timeout=120)
            if result.returncode!=0 or not segment.exists() or segment.stat().st_size==0:
                return None
        return segment
    except Exception:
        return None


def frame_difference_visual(previous, current):
    """Menandai area yang berubah pada frame asli dengan overlay oranye."""
    raw = cv2.absdiff(previous, current)
    gray = cv2.cvtColor(raw, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)

    # Ambang batas dan morfologi membantu mengurangi noise perubahan kecil.
    _, mask = cv2.threshold(gray, 22, 255, cv2.THRESH_BINARY)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.dilate(mask, kernel, iterations=1)

    # Pertahankan video asli, lalu beri sorotan oranye pada area yang berubah.
    result = current.copy()
    orange = np.zeros_like(current)
    orange[:] = (0, 135, 255)  # oranye dalam format BGR
    highlighted = cv2.addWeighted(current, 0.42, orange, 0.58, 0)
    result[mask > 0] = highlighted[mask > 0]

    # Garis tepi tipis memperjelas batas area perubahan.
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(result, contours, -1, (0, 165, 255), 1)
    return result


# Mengganti helper impor agar tampilan statis dan video hasil memakai metode yang sama.
create_frame_difference = frame_difference_visual


def make_effect_preview(feature_key, params, seconds=5.0):
    """Buat cuplikan video sementara dengan efek yang sama seperti pengolahan akhir."""
    source=Path(st.session_state.video_path)
    info=get_video_info(source)
    start=float(params.get("start",0)) if feature_key=="slicing" else 0.0
    end=float(params.get("end",min(info["duration"],seconds))) if feature_key=="slicing" else min(info["duration"],seconds)
    end=min(end, start+seconds) if feature_key!="slicing" else end
    if end<=start:
        return None
    stamp=f"{source.resolve()}|{source.stat().st_mtime_ns}|{feature_key}|{repr(sorted(params.items()))}|{start}|{end}"
    token=hashlib.md5(stamp.encode("utf-8")).hexdigest()[:14]
    cache=Path(tempfile.gettempdir())/"clipster_preview_cache"
    cache.mkdir(parents=True,exist_ok=True)
    target=cache/f"effect_{feature_key}_{token}.mp4"
    if target.exists() and target.stat().st_size>0:
        return target

    cap=cv2.VideoCapture(str(source))
    if not cap.isOpened():
        return None
    fps=info["fps"] if info["fps"]>0 else 25.0
    start_frame=max(0,int(start*fps)); end_frame=min(info["frame_count"],int(end*fps))
    cap.set(cv2.CAP_PROP_POS_FRAMES,start_frame)
    writer=None
    written=0
    previous=None
    try:
        for _ in range(max(0,end_frame-start_frame)):
            ok,frame=cap.read()
            if not ok:
                break
            h,w=frame.shape[:2]
            if feature_key=="process_frame":
                if params.get("mode")=="Grayscale":
                    frame=cv2.cvtColor(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
                else:
                    frame=cv2.convertScaleAbs(frame,alpha=float(params.get("contrast",1.0)),beta=int(params.get("brightness",0)))
            elif feature_key=="transform":
                if params.get("resize_on"):
                    choice=params.get("resize","Ukuran asli")
                    if choice=="50% dari ukuran asli": size=(max(1,w//2),max(1,h//2))
                    elif choice=="75% dari ukuran asli": size=(max(1,int(w*.75)),max(1,int(h*.75)))
                    elif choice=="1280 × 720": size=(1280,720)
                    elif choice=="640 × 360": size=(640,360)
                    else: size=(w,h)
                    frame=cv2.resize(frame,size,interpolation=cv2.INTER_AREA)
                rotation=params.get("rotation","Tidak ada")
                if rotation=="90°": frame=cv2.rotate(frame,cv2.ROTATE_90_CLOCKWISE)
                elif rotation=="180°": frame=cv2.rotate(frame,cv2.ROTATE_180)
                elif rotation=="270°": frame=cv2.rotate(frame,cv2.ROTATE_90_COUNTERCLOCKWISE)
                flip=params.get("flip","Tidak ada")
                if flip=="Horizontal": frame=cv2.flip(frame,1)
                elif flip=="Vertikal": frame=cv2.flip(frame,0)
            elif feature_key=="watermark":
                text=str(params.get("text","Clipster")).strip()
                scale={"Kecil":.5,"Sedang":.8,"Besar":1.2}.get(params.get("scale"),.8)
                color={"Putih":(255,255,255),"Hitam":(0,0,0),"Merah":(0,0,255),"Biru":(255,0,0)}.get(params.get("color"),(255,255,255))
                thickness=max(1,int(scale*2))
                (tw,th),_=cv2.getTextSize(text,cv2.FONT_HERSHEY_SIMPLEX,scale,thickness)
                margin=20; pos=params.get("position","Kanan bawah")
                if pos=="Kiri atas": x,y=margin,th+margin
                elif pos=="Kanan atas": x,y=max(margin,w-tw-margin),th+margin
                elif pos=="Kiri bawah": x,y=margin,h-margin
                else: x,y=max(margin,w-tw-margin),h-margin
                overlay=frame.copy()
                cv2.putText(overlay,text,(x,y),cv2.FONT_HERSHEY_SIMPLEX,scale,color,thickness,cv2.LINE_AA)
                alpha=float(params.get("opacity",.7))
                frame=cv2.addWeighted(overlay,alpha,frame,1-alpha,0)
            elif feature_key=="difference":
                if previous is None:
                    previous=frame.copy()
                    continue
                current_frame=frame.copy()
                frame=frame_difference_visual(previous,current_frame)
                previous=current_frame
            out_size=(frame.shape[1],frame.shape[0])
            if writer is None:
                writer=cv2.VideoWriter(str(target),cv2.VideoWriter_fourcc(*"mp4v"),fps,out_size)
                if not writer.isOpened():
                    writer.release(); return None
            if frame.shape[1]!=out_size[0] or frame.shape[0]!=out_size[1]:
                frame=cv2.resize(frame,out_size)
            writer.write(frame); written+=1
    except Exception:
        target.unlink(missing_ok=True)
        raise
    finally:
        cap.release()
        if writer is not None:
            writer.release()
    if written==0 or not target.exists() or target.stat().st_size==0:
        target.unlink(missing_ok=True)
        return None
    return target


def execute_difference_video():
    """Simpan visual perbedaan antar-frame sebagai video baru."""
    source=Path(st.session_state.video_path)
    info=get_video_info(source)
    cap=cv2.VideoCapture(str(source))
    if not cap.isOpened():
        raise ValueError("Video sumber tidak dapat dibuka.")
    out_path=OUT/f"clipster_frame_difference_{__import__('time').strftime('%Y%m%d_%H%M%S')}.mp4"
    writer=cv2.VideoWriter(str(out_path),cv2.VideoWriter_fourcc(*"mp4v"),info["fps"],(info["width"],info["height"]))
    if not writer.isOpened():
        cap.release(); raise RuntimeError("Tidak dapat membuat video hasil Frame Difference.")
    ok,previous=cap.read(); written=0
    try:
        while ok:
            ok,current=cap.read()
            if not ok: break
            writer.write(frame_difference_visual(previous,current)); written+=1
            previous=current
    finally:
        cap.release(); writer.release()
    if written==0:
        out_path.unlink(missing_ok=True)
        raise RuntimeError("Tidak cukup frame untuk membuat Frame Difference.")

    ffmpeg=_ffmpeg_executable()
    if ffmpeg:
        normalized=out_path.with_name(out_path.stem+"_h264_tmp.mp4")
        cmd=[ffmpeg,"-y","-i",str(out_path),"-map","0:v:0","-c:v","libx264",
             "-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
             "-movflags","+faststart","-an",str(normalized)]
        converted=subprocess.run(cmd,capture_output=True,text=True,timeout=240)
        if converted.returncode==0 and normalized.exists() and normalized.stat().st_size>0:
            os.replace(normalized,out_path)
        elif normalized.exists():
            normalized.unlink(missing_ok=True)
    return out_path

def execute(label,params):
    try:
        with st.spinner("Clipster sedang memproses video..."):
            result=Path(process_video(st.session_state.video_path,OUT,label,params))
            # OpenCV mp4v kadang tidak dapat diputar oleh browser atau dibuka kembali
            # pada beberapa komputer Windows. Normalisasi file HASIL ke H.264 bila FFmpeg tersedia.
            ffmpeg=_ffmpeg_executable()
            if ffmpeg:
                normalized=result.with_name(result.stem+"_h264_tmp.mp4")
                cmd=[ffmpeg,"-y","-i",str(result),"-map","0:v:0","-c:v","libx264",
                     "-preset","veryfast","-crf","23","-pix_fmt","yuv420p",
                     "-movflags","+faststart","-an",str(normalized)]
                converted=subprocess.run(cmd,capture_output=True,text=True,timeout=240)
                if converted.returncode==0 and normalized.exists() and normalized.stat().st_size>0:
                    os.replace(normalized,result)
                elif normalized.exists():
                    normalized.unlink(missing_ok=True)
        st.session_state.latest_result=str(result)
        st.success("Video berhasil diproses dan disimpan sebagai file baru.")
        return result
    except Exception as exc:
        st.error(f"Proses belum berhasil: {exc}")
        return None
def show_result(path):
    p=Path(path) if path else None
    if p and p.exists():
        st.markdown("**Pratinjau hasil video**")
        preview,info,download_path=prepare_video_preview(p)
        if info:
            st.video(str(preview))
        else:
            st.video(str(p))
            st.warning("Video berhasil disimpan, tetapi belum dapat dibaca untuk pratinjau otomatis. Periksa codec atau coba buka file dengan pemutar video.")
        with open(download_path if info else p,"rb") as f:
            download_name=download_path.name if info and download_path!=p else p.name
            st.download_button("Unduh video hasil",f.read(),file_name=download_name,mime="video/mp4",use_container_width=True)

with st.sidebar:
    st.markdown("<div style='font-family:Manrope;font-size:25px;font-weight:800;color:#302D32'>✳ CLIPSTER</div><div style='font-size:10px;letter-spacing:1.7px;color:#68636A'>VIDEO PROCESSING STUDIO</div>",unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**FITUR PENGOLAHAN**")
    for emoji,title,desc,key in FEATURES:
        if st.button(f"{emoji}  {title}",key=f"sidebar_{key}",use_container_width=True):
            st.session_state.modal=f"guide:{key}"
    st.markdown("---")

st.markdown("<div class='topbar'><div class='brand'>✳ CLIPSTER<small>VIDEO PROCESSING STUDIO</small></div><div style='color:#FFF;font-size:12px;font-weight:700'>RUANG KERJA VIDEO</div></div>",unsafe_allow_html=True)
a,b=st.columns([3,1])
with a:
    st.markdown("<div class='kicker'>RUANG KERJA VIDEO</div><div class='filetitle'>Selamat datang di Clipster!</div><div style='color:#68636A;font-size:13px'>Pilih fitur yang ingin digunakan. Semua alat akan terbuka dalam pop-up di halaman ini.</div>",unsafe_allow_html=True)
with b:
    if st.button("☁  UNGGAH VIDEO",type="primary",use_container_width=True):
        # Setiap membuka dialog unggah dimulai dari pilihan kosong.
        st.session_state.selected_features=[]
        st.session_state.modal="upload"

if "selected_features" not in st.session_state:
    st.session_state.selected_features=[]

st.markdown("---")
st.markdown("## Hasil Pengolahan")
st.caption("Bagian ini hanya menampilkan video yang sudah selesai diproses. Video sumber tidak ditampilkan di daftar.")

rows=[]
for f in sorted(OUT.glob("*.mp4"),key=lambda p:p.stat().st_mtime,reverse=True):
    rows.append(("Hasil pengolahan",f.name,f,"output"))
head=st.columns([.35,4.3,1.5,1,1.2])
for c,label in zip(head,["","Nama","Jenis","Durasi","Status"]):
    c.markdown(f"<span style='color:#68636A;font-size:12px;font-weight:700'>{label}</span>",unsafe_allow_html=True)
st.markdown("<hr style='margin:8px 0'>",unsafe_allow_html=True)
if not rows:
    st.markdown("<div style='background:#fff;border:1px solid #DED8D4;border-radius:14px;text-align:center;padding:32px 20px'><div style='font-size:36px'></div><h3 style='color:#302D32'>Belum ada hasil pengolahan</h3><p style='color:#68636A'>Unggah video, pilih fitur, lalu proses untuk melihat hasilnya di sini.</p></div>",unsafe_allow_html=True)
else:
    for i,(kind,name,path,role) in enumerate(rows):
        cols=st.columns([.35,4.3,1.5,1,1.2])
        cols[0].write("🎬")
        if cols[1].button(name,key=f"filename_{i}_{name}",help="Klik untuk membuka pratinjau hasil"):
            st.session_state.modal=f"file:output:{name}"
        cols[2].caption(kind)
        try: cols[3].write(format_duration(get_video_info(path)["duration"]))
        except Exception: cols[3].write("—")
        cols[4].write("✓ Selesai")
        st.markdown("<hr style='margin:5px 0'>",unsafe_allow_html=True)

@st.dialog("Clipster",width="large")
def popup():
    modal=st.session_state.modal

    if modal=="upload":
        st.markdown("### Unggah video")
        st.write("Pilih video MP4 yang akan menjadi sumber pengolahan.")

        # Gunakan uploader bawaan Streamlit agar tombol X/batal file tampil
        # seperti kontrol unggah standar (bukan tombol bulat buatan aplikasi).
        uploaded=st.file_uploader(
            "Pilih file MP4",type=["mp4"],
            key=f"clipster_upload_{st.session_state.upload_version}"
        )
        if uploaded is None:
            # Jika pengguna menekan X pada file uploader, bersihkan video aktif.
            if has_video():
                old_path=st.session_state.video_path
                st.session_state.video_path=None
                st.session_state.video_name=None
                st.session_state.video_info=None
                st.session_state.video_size_bytes=0
                st.session_state.uploaded_signature=None
                st.session_state.selected_features=[]
                st.session_state.latest_result=None
                try:
                    if old_path and Path(old_path).exists():
                        Path(old_path).unlink()
                except Exception:
                    pass
        elif Path(uploaded.name).suffix.lower() != ".mp4" or (uploaded.type and uploaded.type not in ("video/mp4", "application/mp4")):
            st.error("Clipster hanya menerima file video berformat MP4. Gambar dan dokumen tidak dapat diunggah.")
        else:
            uploaded_bytes=uploaded.getvalue()
            signature=hashlib.md5(uploaded.name.encode("utf-8")+uploaded_bytes).hexdigest()
            if signature!=st.session_state.uploaded_signature:
                try:
                    raw=tempfile.NamedTemporaryFile(delete=False,suffix=".mp4")
                    raw.write(uploaded_bytes);raw.close()
                    normalized=tempfile.NamedTemporaryFile(delete=False,suffix=".mp4")
                    normalized.close()
                    with st.spinner("Menyiapkan video untuk diproses..."):
                        normalize_uploaded_video(raw.name,normalized.name)
                    try: os.remove(raw.name)
                    except Exception: pass
                    old_path=st.session_state.video_path
                    st.session_state.video_path=normalized.name
                    st.session_state.video_name=uploaded.name
                    st.session_state.video_size_bytes=uploaded.size
                    st.session_state.uploaded_signature=signature
                    st.session_state.latest_result=None
                    pending=st.session_state.get("pending_feature")
                    st.session_state.selected_features=[pending] if pending else []
                    st.session_state.pending_feature=None
                    st.session_state.video_info=get_video_info(normalized.name)
                    try:
                        if old_path and Path(old_path).exists():
                            Path(old_path).unlink()
                    except Exception:
                        pass
                    st.rerun()
                except Exception as exc:
                    st.error(f"Video tidak dapat dibuka atau dikonversi: {exc}")

        if has_video():
            try:
                inf=st.session_state.video_info or get_video_info(st.session_state.video_path)
                st.success(f"Video berhasil dibuka: {st.session_state.video_name}")
                info_cards(inf)
                st.markdown("### Pilih fitur yang ingin digunakan")
                st.write("Klik kartu untuk memilih satu atau beberapa fitur. Klik kembali kartu untuk membatalkan pilihan.")

                selected_now=list(st.session_state.selected_features)
                for row in (FEATURES[:3], FEATURES[3:]):
                    cols=st.columns(3, gap="medium")
                    for col,(emoji,title,desc,key) in zip(cols,row):
                        with col:
                            is_selected=key in selected_now
                            card_label=(f"{emoji}\n{title}\n✓ DIPILIH" if is_selected
                                        else f"{emoji}\n{title}\n{desc}")
                            if st.button(
                                card_label,
                                key=f"feature_card_{key}",
                                type="primary" if is_selected else "secondary",
                                use_container_width=True,
                                help="Klik untuk memilih atau membatalkan fitur ini"
                            ):
                                if is_selected:
                                    selected_now.remove(key)
                                else:
                                    selected_now.append(key)
                                st.session_state.selected_features=selected_now
                                st.rerun()

                st.session_state.selected_features=selected_now
                if selected_now:
                    st.markdown(f"**{len(selected_now)} fitur dipilih**")
                    # Daftar ringkas: satu baris per fitur, X langsung di samping nama.
                    for selected_key in selected_now:
                        selected_title=next(item[1] for item in FEATURES if item[3]==selected_key)
                        if st.button(f"✕  {selected_title}",key=f"remove_selected_{selected_key}",
                                     help=f"Batalkan pilihan {selected_title}"):
                            st.session_state.selected_features=[k for k in st.session_state.selected_features if k!=selected_key]
                            st.rerun()
                    st.caption("Klik tanda X pada nama fitur untuk membatalkan pilihan masing-masing.")
                    if st.button("Buka fitur yang dipilih",type="primary",use_container_width=True):
                        st.session_state.latest_result=None
                        st.session_state.modal=f"tool:{selected_now[0]}"
                        st.rerun()
                else:
                    st.caption("Belum ada fitur yang dipilih. Klik kartu fitur di atas.")
            except Exception as exc:
                st.error(f"Video tidak dapat dibuka atau dikonversi: {exc}")
        if st.button("Tutup",use_container_width=True):
            close_popup();st.rerun()

    elif modal.startswith("guide:"):
        key=modal.split(":",1)[1]
        feature=next((f for f in FEATURES if f[3]==key),None)
        guide_content={
            "extract":("Fitur Ekstraksi Frame digunakan untuk mengambil dan menampilkan minimal tiga gambar dari waktu yang berbeda pada video, yaitu bagian awal, tengah, dan akhir. Hasil ekstraksi ditampilkan sebagai gambar terpisah sehingga isi video pada beberapa bagian dapat diamati tanpa harus memutar seluruh video.",
                        "Biasanya digunakan untuk melihat cuplikan isi video, mengamati perubahan adegan, atau memilih bagian video yang ingin diperiksa lebih lanjut."),
            "process_frame":("Fitur Pengolahan Frame digunakan untuk menerapkan grayscale serta mengatur brightness (kecerahan) dan contrast (kontras) pada frame yang dipilih dari video. Pengguna dapat melihat perbandingan tampilan sebelum dan sesudah pengolahan.",
                             "Biasanya digunakan untuk mengubah frame berwarna menjadi hitam-putih, memperjelas gambar yang terlalu gelap, atau menyesuaikan perbedaan terang dan gelap pada gambar."),
            "difference":("Frame Difference adalah teknik untuk membandingkan dua gambar video yang diambil secara berurutan. Hasil perbandingan memperlihatkan bagian gambar yang mengalami perubahan dari satu frame ke frame berikutnya, misalnya ketika ada objek yang bergerak.",
                          "Biasanya digunakan untuk mengamati gerakan objek, mendeteksi perubahan pada suatu area, atau melihat aktivitas yang terjadi di dalam video."),
            "transform":("Transformasi Video adalah fitur untuk mengubah tampilan video, seperti memperkecil atau memperbesar ukuran, memutar arah video, serta membalik gambar secara horizontal atau vertikal. Perubahan dapat diatur terlebih dahulu agar hasilnya sesuai kebutuhan.",
                         "Biasanya digunakan untuk memperbaiki video yang miring, menyesuaikan ukuran video, atau mengubah arah tampilan agar lebih sesuai saat ditonton atau dibagikan."),
            "slicing":("Video Slicing adalah fitur untuk mengambil bagian tertentu dari sebuah video berdasarkan waktu mulai dan waktu selesai. Bagian yang berada di luar rentang waktu tersebut tidak dimasukkan ke dalam video hasil.",
                       "Biasanya digunakan untuk mengambil bagian penting dari rekaman, membuat cuplikan singkat, atau membuang bagian awal dan akhir video yang tidak diperlukan."),
            "watermark":("Watermark Teks adalah fitur untuk menambahkan tulisan pada video sebagai tanda pengenal atau informasi. Tulisan dapat diatur posisi, ukuran, warna, dan tingkat transparansinya agar tetap terlihat tanpa terlalu menutupi isi video.",
                         "Biasanya digunakan untuk mencantumkan nama pembuat, nama organisasi, atau identitas aplikasi pada video." )
        }
        if feature:
            emoji,title,desc,_=feature
            about,example=guide_content[key]
            st.markdown(f"### {emoji} {title}")
            st.markdown("**Apa Fungsi Fitur Ini?**")
            st.write(about)
            st.markdown("**Contoh Penggunaan**")
            st.write(example)
            st.info("Unggah video MP4 terlebih dahulu. Setelah berhasil diunggah, fitur ini akan otomatis dipilih.")
            if st.button("Gunakan fitur ini",type="primary",use_container_width=True):
                st.session_state.pending_feature=key
                st.session_state.selected_features=[]
                st.session_state.modal="upload"
                st.rerun()
        if st.button("Tutup",use_container_width=True):
            close_popup();st.rerun()

    elif modal.startswith("file:"):
        _,role,name=modal.split(":",2)
        target=Path(st.session_state.video_path) if role=="source" and has_video() else OUT/name
        st.markdown(f"### {name}")
        if target.exists():
            preview,inf,download_path=prepare_video_preview(target)
            if inf:
                info_cards(inf)
            else:
                st.warning("Informasi teknis video belum dapat dibaca oleh OpenCV. Clipster tetap mencoba menampilkan file aslinya.")
            try:
                st.video(str(preview if preview.exists() else target))
            except Exception as exc:
                st.error(f"Pratinjau video belum dapat ditampilkan: {exc}")
            chosen_download=download_path if inf else target
            with open(chosen_download,"rb") as f:
                st.download_button("Unduh video",f.read(),file_name=chosen_download.name,mime="video/mp4",use_container_width=True)
            if role=="source": st.caption("Video asli tetap aman. Setiap pengolahan menghasilkan file baru.")
        else: st.warning("File tidak ditemukan.")
        if st.button("Tutup",use_container_width=True):
            close_popup();st.rerun()

    elif modal.startswith("tool:"):
        key=modal.split(":",1)[1]
        available=[k for k in st.session_state.get("selected_features",[]) if k in [f[3] for f in FEATURES]]
        if len(available)>1:
            labels={f[3]:f"{f[0]} {f[1]}" for f in FEATURES}
            current=key if key in available else available[0]
            key=st.selectbox("Pilih fitur yang akan dikerjakan",available,index=available.index(current),format_func=lambda value: labels[value],key="active_selected_feature")
        feature=next((f for f in FEATURES if f[3]==key),None)
        if not feature: st.error("Fitur tidak ditemukan.")
        elif key!="results" and not has_video():
            st.warning("Unggah video MP4 terlebih dahulu.")
            if st.button("Unggah video",type="primary"):
                st.session_state.modal="upload";st.rerun()
        else:
            st.markdown(f"### {feature[0]} {feature[1]}")
            process_steps={
                "extract":["Periksa informasi video.","Amati minimal tiga frame yang diambil dari waktu berbeda."],
                "process_frame":["Pilih frame yang akan diolah.","Pilih Grayscale atau Brightness & Contrast.","Atur parameter dan periksa preview sebelum serta sesudah.","Periksa pratinjau video, lalu klik Simpan Video."],
                "difference":["Pilih nomor frame pertama.","Clipster mengambil frame tersebut dan frame tepat setelahnya.","Bandingkan kedua frame asli.","Periksa pratinjau perbedaan, lalu klik Simpan Video jika hasilnya sudah sesuai."],
                "transform":["Aktifkan resize jika ukuran video ingin diubah.","Pilih ukuran keluaran.","Pilih rotasi 90°, 180°, atau 270° jika diperlukan.","Pilih flip horizontal atau vertikal jika diperlukan.","Klik Terapkan transformasi dan periksa hasilnya."],
                "slicing":["Masukkan waktu mulai dalam detik.","Masukkan waktu selesai dalam detik.","Pastikan waktu selesai lebih besar daripada waktu mulai.","Periksa pratinjau, lalu klik Simpan Video."],
                "watermark":["Masukkan tulisan watermark.","Pilih posisi tulisan pada video.","Atur ukuran dan warna tulisan.","Atur transparansi tulisan.","Periksa pratinjau, lalu klik Simpan Video."]
            }
            if key in process_steps:
                st.markdown("**Langkah kerja**")
                for i,step in enumerate(process_steps[key],1):
                    st.markdown(f"{i}. {step}")
            inf=(st.session_state.video_info or get_video_info(st.session_state.video_path)) if has_video() else None

            if key=="extract":
                st.markdown("**Informasi video**")
                info_cards(inf)
                frames=extract_three_frames(st.session_state.video_path)
                labels=[f"Frame {i+1} · {format_duration(t)}" for i,(t,_) in enumerate(frames)]
                st.markdown("**Tiga frame yang diekstrak**")
                fcols=st.columns(3)
                for i,(t,frame) in enumerate(frames):
                    fcols[i].image(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB),caption=labels[i],use_container_width=True)
                st.caption("Clipster mengambil tiga frame dari waktu yang berbeda pada video, yaitu bagian awal, tengah, dan akhir.")

            elif key=="process_frame":
                st.markdown("**Informasi video**")
                info_cards(inf)
                frames=extract_three_frames(st.session_state.video_path)
                labels=[f"Frame {i+1} · {format_duration(t)}" for i,(t,_) in enumerate(frames)]
                st.markdown("**Pilih frame yang akan diolah**")
                selected=st.selectbox("Frame yang akan diproses",labels,key="chosen_frame")
                idx=labels.index(selected)
                original=frames[idx][1]
                method=st.radio("Efek pengolahan",["Grayscale","Brightness & Contrast"],horizontal=True,key="processing_method")
                brightness=0
                contrast=1.0
                if method=="Brightness & Contrast":
                    c1,c2=st.columns(2)
                    brightness=c1.slider("Brightness",-100,100,0,key="brightness_val")
                    contrast=c2.slider("Contrast",0.1,3.0,1.0,0.1,key="contrast_val")
                if method=="Grayscale":
                    gray=cv2.cvtColor(original,cv2.COLOR_BGR2GRAY)
                    preview=cv2.cvtColor(gray,cv2.COLOR_GRAY2RGB)
                else:
                    changed=cv2.convertScaleAbs(original,alpha=contrast,beta=brightness)
                    preview=cv2.cvtColor(changed,cv2.COLOR_BGR2RGB)
                st.markdown("**Pratinjau sebelum dan sesudah**")
                p1,p2=st.columns(2)
                p1.image(cv2.cvtColor(original,cv2.COLOR_BGR2RGB),caption="Sebelum diproses",use_container_width=True)
                p2.image(preview,caption="Pratinjau efek",use_container_width=True)
                st.caption("Pratinjau gambar menunjukkan efek pada frame terpilih.")
                frame_params={"mode":method,"brightness":brightness,"contrast":contrast}
                st.markdown("**Pratinjau video dengan efek yang dipilih**")
                frame_preview=make_effect_preview("process_frame",frame_params)
                if frame_preview:
                    preview_path,_,_=prepare_video_preview(frame_preview)
                    st.video(str(preview_path))
                else:
                    st.info("Pratinjau video belum tersedia.")
                if st.button("Simpan Video",type="primary",use_container_width=True):
                    result=execute("pengolahan_frame",frame_params)
                    if result:
                        st.session_state.latest_result=str(result)
                if st.session_state.latest_result and Path(st.session_state.latest_result).exists():
                    show_result(st.session_state.latest_result)

            elif key=="difference":
                st.markdown("**Informasi video**")
                info_cards(inf)
                st.caption("Membandingkan dua frame berurutan. Video asli tetap terlihat, sedangkan area yang berubah diberi sorotan oranye.")
                first=st.slider("Frame pertama",0,max(0,inf["frame_count"]-2),0)
                cap=cv2.VideoCapture(st.session_state.video_path)
                cap.set(cv2.CAP_PROP_POS_FRAMES,first);ok1,fr1=cap.read();ok2,fr2=cap.read();cap.release()
                if ok1 and ok2:
                    diff=create_frame_difference(fr1,fr2)
                    c1,c2,c3=st.columns(3)
                    c1.image(cv2.cvtColor(fr1,cv2.COLOR_BGR2RGB),caption=f"Gambar {first+1}",use_container_width=True)
                    c2.image(cv2.cvtColor(fr2,cv2.COLOR_BGR2RGB),caption=f"Gambar {first+2}",use_container_width=True)
                    c3.image(cv2.cvtColor(diff,cv2.COLOR_BGR2RGB),caption="Video asli dengan sorotan perubahan",use_container_width=True)
                    st.caption("Area tanpa sorotan tetap menampilkan video asli. Sorotan oranye menunjukkan piksel yang berubah di antara dua frame.")
                    ok_png,png_buffer=cv2.imencode(".png",diff)
                    if ok_png:
                        st.download_button("Unduh gambar perbedaan",png_buffer.tobytes(),
                                           file_name="clipster_frame_difference.png",
                                           mime="image/png",use_container_width=True)
                    st.markdown("**Pratinjau video asli dengan sorotan perubahan**")
                    diff_preview=make_effect_preview("difference",{})
                    if diff_preview:
                        preview_path,_,_=prepare_video_preview(diff_preview)
                        st.video(str(preview_path))
                    if st.button("Simpan Video",type="primary",use_container_width=True):
                        try:
                            with st.spinner("Membuat video Frame Difference..."):
                                result=execute_difference_video()
                            st.session_state.latest_result=str(result)
                            st.success("Video berhasil disimpan sebagai file baru.")
                        except Exception as exc:
                            st.error(f"Video belum berhasil disimpan: {exc}")
                    if st.session_state.latest_result and Path(st.session_state.latest_result).exists():
                        show_result(st.session_state.latest_result)
                else: st.error("Dua gambar berurutan tidak dapat dibaca.")

            elif key=="transform":
                st.markdown("**Informasi video**")
                info_cards(inf)
                st.caption("Pilih perubahan ukuran, rotasi, atau flip. Video asli tetap tidak ditimpa.")
                resize_on=st.checkbox("Aktifkan resize")
                size=st.selectbox("Ukuran video",["50% dari ukuran asli","75% dari ukuran asli","Ukuran asli","1280 × 720","640 × 360"])
                rotation=st.selectbox("Rotasi",["Tidak ada","90°","180°","270°"])
                flip=st.selectbox("Flip",["Tidak ada","Horizontal","Vertikal"])
                transform_params={"resize_on":resize_on,"resize":size,"rotation":rotation,"flip":flip}
                st.markdown("**Pratinjau hasil pengaturan**")
                transform_preview=make_effect_preview("transform",transform_params)
                if transform_preview:
                    preview_path,_,_=prepare_video_preview(transform_preview)
                    st.video(str(preview_path))
                else:
                    st.info("Pratinjau belum tersedia. Periksa video sumber atau pengaturan yang dipilih.")
                if st.button("Simpan Video",type="primary",use_container_width=True):
                    result=execute("transformasi",transform_params)
                    if result: st.session_state.latest_result=str(result)
                if st.session_state.latest_result and Path(st.session_state.latest_result).exists(): show_result(st.session_state.latest_result)

            elif key=="slicing":
                st.markdown("**Informasi video**")
                info_cards(inf)
                st.caption("Masukkan waktu mulai dan selesai untuk mengambil bagian video yang dibutuhkan.")
                c1,c2=st.columns(2)
                max_duration=float(inf["duration"])
                start=c1.number_input("Mulai dari (detik)",0.0,max_duration,0.0,0.5,key="slice_start")
                end_default=float(min(max_duration,10))
                end=c2.number_input("Sampai (detik)",0.0,max_duration,end_default,0.5,key="slice_end")
                if end<=start:
                    st.warning("Waktu selesai harus lebih besar daripada waktu mulai.")
                slicing_params={"start":start,"end":end}
                st.markdown("**Pratinjau bagian video yang akan disimpan**")
                if end>start:
                    slicing_preview=make_effect_preview("slicing",slicing_params)
                    if slicing_preview:
                        preview_path,_,_=prepare_video_preview(slicing_preview)
                        st.video(str(preview_path))
                    else:
                        st.info("Pratinjau potongan belum tersedia. Periksa rentang waktu yang dipilih.")
                if st.button("Simpan Video",type="primary",use_container_width=True):
                    if end<=start: st.error("Waktu selesai harus lebih besar daripada waktu mulai.")
                    else:
                        result=execute("slicing",slicing_params)
                        if result: st.session_state.latest_result=str(result)
                if st.session_state.latest_result and Path(st.session_state.latest_result).exists(): show_result(st.session_state.latest_result)

            elif key=="watermark":
                st.markdown("**Informasi video**")
                info_cards(inf)
                st.caption("Tambahkan tulisan pada video, lalu atur posisi, ukuran, warna, dan transparansinya.")
                text=st.text_input("Teks watermark","Clipster")
                c1,c2,c3=st.columns(3)
                pos=c1.selectbox("Posisi",["Kiri atas","Kanan atas","Kiri bawah","Kanan bawah"])
                size=c2.selectbox("Ukuran",["Kecil","Sedang","Besar"],index=1)
                color=c3.selectbox("Warna",["Putih","Hitam","Merah","Biru"])
                opacity=st.slider("Transparansi",0.1,1.0,0.7,0.1)
                watermark_params={"text":text,"position":pos,"scale":size,"color":color,"opacity":opacity}
                st.markdown("**Pratinjau video dengan watermark**")
                if text.strip():
                    watermark_preview=make_effect_preview("watermark",watermark_params)
                    if watermark_preview:
                        preview_path,_,_=prepare_video_preview(watermark_preview)
                        st.video(str(preview_path))
                    else:
                        st.info("Pratinjau watermark belum tersedia.")
                if st.button("Simpan Video",type="primary",use_container_width=True):
                    if not text.strip(): st.error("Masukkan teks watermark.")
                    else:
                        result=execute("watermark",watermark_params)
                        if result: st.session_state.latest_result=str(result)
                if st.session_state.latest_result and Path(st.session_state.latest_result).exists(): show_result(st.session_state.latest_result)

            elif key=="results":
                outputs=sorted(OUT.glob("*.mp4"),key=lambda p:p.stat().st_mtime,reverse=True)
                if not outputs:
                    st.info("Belum ada hasil pengolahan.")
                for i,f in enumerate(outputs):
                    inf_out=get_video_info(f)
                    st.markdown(f"**{f.name}**")
                    st.caption(f"{inf_out['width']} × {inf_out['height']} px  ·  {inf_out['fps']:.2f} FPS  ·  {format_duration(inf_out['duration'])}")
                    st.video(str(f))
                    with open(f,"rb") as fp:
                        st.download_button("Unduh video ini",fp.read(),file_name=f.name,mime="video/mp4",key=f"download_{i}_{f.name}",use_container_width=True)
                    st.divider()
        if st.button("Tutup",use_container_width=True):
            close_popup();st.rerun()

if st.session_state.modal:
    popup()