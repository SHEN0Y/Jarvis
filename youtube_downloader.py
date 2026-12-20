import os
from pytube import YouTube
from tkinter import *
from tkinter.filedialog import *
from tkinter.messagebox import *
from threading import *

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
file_size = 0


def progress(stream=None, chunk=None,  remaining=None):
    file_downloaded = (file_size-remaining)
    per = round((file_downloaded/file_size)*100, 1)
    dBtn.config(text=f'{per}% downloaded')


def startDownload():
    global file_size
    try:
        URL = urlField.get()
        dBtn.config(text='Please wait...')
        dBtn.config(state=DISABLED)
        path_save = askdirectory()
        if not path_save:
            dBtn.config(text='Start Download')
            dBtn.config(state=NORMAL)
            return
        ob = YouTube(URL, on_progress_callback=progress)
        strm = ob.streams.filter(progressive=True, file_extension="mp4").order_by("resolution").desc().first()
        if strm is None:
            strm = ob.streams.get_highest_resolution()
        if strm is None:
            raise RuntimeError("No downloadable stream found")
        file_size = strm.filesize
        dfile_size = file_size
        dfile_size /= 1000000
        dfile_size = round(dfile_size, 2)
        label.config(text='Size: ' + str(dfile_size) + ' MB')
        label.pack(side=TOP, pady=10)
        desc.config(text=ob.title + '\n\n' + 'Label: ' + ob.author + '\n\n' + 'length: ' + str(round(ob.length/60, 1)) + ' mins\n\n'
                    'Views: ' + str(round(ob.views/1000000, 2)) + 'M')
        desc.pack(side=TOP, pady=10)
        strm.download(path_save, strm.title)
        dBtn.config(state=NORMAL)
        showinfo("Download Finished", 'Downloaded Successfully')
        urlField.delete(0, END)
        label.pack_forget()
        desc.pack_forget()
        dBtn.config(text='Start Download')

    except Exception as e:
        print(e)
        print('Error!!')
        dBtn.config(state=NORMAL)
        dBtn.config(text='Start Download')
        showinfo("Download Failed", "Could not download that video. Check the URL and try again.")


def startDownloadthread():
    thread = Thread(target=startDownload)
    thread.start()


def start_app():
    global main, urlField, dBtn, label, desc, author, file
    main = Tk()

    main.title("My YouTube Downloader")
    main.config(bg='#3498DB')

    icon_path = os.path.join(BASE_DIR, "images", "youtube-ios-app.ico")
    if os.path.isfile(icon_path):
        try:
            main.iconbitmap(icon_path)
        except Exception:
            pass

    main.geometry("500x600")

    photo_path = os.path.join(BASE_DIR, "images", "photo.png")
    if os.path.isfile(photo_path):
        file = PhotoImage(file=photo_path)
        headingIcon = Label(main, image=file)
        headingIcon.pack(side=TOP)

    urlField = Entry(main, font=("Times New Roman", 18), justify=CENTER)
    urlField.pack(side=TOP, fill=X, padx=10, pady=15)

    dBtn = Button(main, text="Start Download", font=(
        "Times New Roman", 18), relief='ridge', activeforeground='red', command=startDownloadthread)
    dBtn.pack(side=TOP)
    label = Label(main, text='')
    desc = Label(main, text='')
    author = Label(main, text="@G.S.")
    author.config(font=("Courier", 44))
    author.pack(side=BOTTOM)
    main.mainloop()


if __name__ == "__main__":
    start_app()
