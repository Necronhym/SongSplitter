import os
import threading
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox

from demucs import separate
from pydub import AudioSegment


class DemucsGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Demucs Stem Mixer")
        self.root.geometry("850x420")

        self.files = []

        # ---------------- LEFT PANEL ----------------
        self.left = tk.Frame(root)
        self.left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(self.left, text="Selected Songs").pack()

        self.listbox = tk.Listbox(self.left, selectmode=tk.EXTENDED)
        self.listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        tk.Button(self.left, text="Add Songs", command=self.add_files).pack()
        tk.Button(self.left, text="Remove Selected", command=self.remove_files).pack()

        # ---------------- RIGHT PANEL ----------------
        self.right = tk.Frame(root)
        self.right.pack(side=tk.RIGHT, fill=tk.Y)

        tk.Label(self.right, text="Select stems to MIX").pack(pady=5)

        self.stems = {
            "vocals": tk.BooleanVar(value=False),
            "drums": tk.BooleanVar(value=True),
            "bass": tk.BooleanVar(value=True),
            "other": tk.BooleanVar(value=False),
        }

        for k, v in self.stems.items():
            tk.Checkbutton(self.right, text=k, variable=v).pack(anchor="w")

        self.out_dir = tk.StringVar(value=os.path.join(os.getcwd(), "output"))
        tk.Label(self.right, text="Output folder:").pack(pady=5)
        tk.Label(self.right, textvariable=self.out_dir, wraplength=200).pack()

        tk.Button(self.right, text="Choose Output Folder", command=self.choose_out).pack(pady=5)

        tk.Button(self.right, text="RUN", command=self.run).pack(pady=20)

        self.status = tk.Label(self.right, text="")
        self.status.pack()

    # ---------------- FILES ----------------

    def add_files(self):
        new = filedialog.askopenfilenames(
            filetypes=[("Audio", "*.mp3 *.wav *.flac *.m4a")]
        )
        for f in new:
            if f not in self.files:
                self.files.append(f)
                self.listbox.insert(tk.END, os.path.basename(f))

    def remove_files(self):
        sel = list(self.listbox.curselection())
        for i in reversed(sel):
            self.listbox.delete(i)
            del self.files[i]

    def choose_out(self):
        folder = filedialog.askdirectory()
        if folder:
            self.out_dir.set(folder)

    # ---------------- RUN ----------------

    def run(self):
        if not self.files:
            messagebox.showerror("Error", "No files selected")
            return

        self.status.config(text="Processing...")
        threading.Thread(target=self.process, daemon=True).start()

    # ---------------- CORE LOGIC ----------------

    def process(self):
        try:
            for file in self.files:
                name = os.path.splitext(os.path.basename(file))[0]

                self.status.config(text=f"Separating: {name}")

                # temp folder for demucs output
                temp_out = os.path.join(self.out_dir.get(), "_temp_demucs")

                separate.main([
                    "-n", "htdemucs",
                    "-o", temp_out,
                    file
                ])

                model_folder = os.path.join(temp_out, "htdemucs", name)

                stems = {
                    "vocals": "vocals.wav",
                    "drums": "drums.wav",
                    "bass": "bass.wav",
                    "other": "other.wav"
                }

                mix = None

                for stem, filename in stems.items():
                    if self.stems[stem].get():
                        path = os.path.join(model_folder, filename)
                        if os.path.exists(path):
                            audio = AudioSegment.from_wav(path)
                            mix = audio if mix is None else mix.overlay(audio)

                if mix is None:
                    self.status.config(text="No stems selected")
                    continue

                out_file = os.path.join(self.out_dir.get(), f"{name}_MIXED.wav")
                mix.export(out_file, format="wav")

                # cleanup
                shutil.rmtree(temp_out, ignore_errors=True)

            self.status.config(text="Done!")
            messagebox.showinfo("Done", "All files processed")

        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status.config(text="Error")


if __name__ == "__main__":
    root = tk.Tk()
    app = DemucsGUI(root)
    root.mainloop()