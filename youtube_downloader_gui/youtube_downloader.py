import tkinter as tk
from tkinter import messagebox, ttk
import yt_dlp
import threading
import os

DOWNLOAD_PATH = r"C:\Users\abdol\Downloads"

def get_video_info():
    url = url_entry.get().strip()
    if not url:
        messagebox.showwarning("تنبيه", "يرجى إدخال رابط الفيديو")
        return

    ydl_opts = {'quiet': True, 'skip_download': True}
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        formats = info.get('formats', [])
        options_list.delete(0, tk.END)

        common_res = [144, 360, 720]
        added_ids = set()
        for f in formats:
            if f.get('vcodec') != 'none' and f.get('acodec') != 'none':  # فيديو وصوت
                height = f.get('height')
                if height in common_res:
                    format_id = f.get('format_id')
                    if format_id not in added_ids:
                        ext = f.get('ext')
                        size = f.get('filesize') or 0
                        size_str = f"{size / 1024 / 1024:.1f} MB" if size else "N/A"
                        options_list.insert(tk.END, f"ID: {format_id} - {ext} - {height}p - {size_str}")
                        added_ids.add(format_id)

        # خيار صوت فقط MP3
        options_list.insert(tk.END, "AUDIO_MP3_128K")
    except Exception as e:
        messagebox.showerror("خطأ", f"حدث خطأ أثناء جلب المعلومات:\n{e}")

def download_video():
    url = url_entry.get().strip()
    if not url:
        messagebox.showwarning("تنبيه", "يرجى إدخال رابط الفيديو")
        return

    selected_index = options_list.curselection()
    if not selected_index:
        messagebox.showwarning("تنبيه", "يرجى اختيار صيغة التنزيل")
        return

    selected_option = options_list.get(selected_index)
    if "AUDIO_MP3_128K" in selected_option:
        ydl_opts = {
            'format': 'bestaudio',
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '128',
            }],
            'progress_hooks': [progress_hook],
            'quiet': True
        }
    else:
        try:
            format_id = selected_option.split(" - ")[0].split(":")[1].strip()
        except:
            messagebox.showerror("خطأ", "لم نستطع تحديد معرّف الصيغة")
            return

        ydl_opts = {
            'format': format_id,
            'outtmpl': os.path.join(DOWNLOAD_PATH, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
            'progress_hooks': [progress_hook],
            'quiet': True
        }

    def run_download():
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            messagebox.showinfo("نجاح", "✅ تم تنزيل المقطع بنجاح!")
            progress_bar['value'] = 0
            progress_label.config(text="")
        except Exception as e:
            messagebox.showerror("خطأ", f"❌ حدث خطأ أثناء التنزيل:\n{e}")

    threading.Thread(target=run_download).start()

def progress_hook(d):
    if d['status'] == 'downloading':
        percent = d.get('_percent_str', '').strip()
        try:
            progress = float(percent.replace('%', '').strip())
            progress_bar['value'] = progress
            progress_label.config(text=f"جاري التنزيل: {percent}")
        except:
            pass

# واجهة المستخدم
root = tk.Tk()
root.title("برنامج تحميل الفيديو والصوت")

tk.Label(root, text="أدخل رابط المقطع:").pack(pady=5)
url_entry = tk.Entry(root, width=70)
url_entry.pack(pady=5)

tk.Button(root, text="عرض خيارات التنزيل", command=get_video_info).pack(pady=5)

tk.Label(root, text="خيارات التنزيل (صوت وفيديو):").pack(pady=5)
options_list = tk.Listbox(root, width=70, height=10)
options_list.pack(pady=5)

progress_bar = ttk.Progressbar(root, length=400)
progress_bar.pack(pady=5)
progress_label = tk.Label(root, text="")
progress_label.pack()

tk.Button(root, text="بدء التنزيل", command=download_video).pack(pady=10)

root.mainloop()
