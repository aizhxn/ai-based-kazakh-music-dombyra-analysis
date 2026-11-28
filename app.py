
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

import numpy as np
import librosa
import librosa.display
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import (
    FigureCanvasTkAgg,
    NavigationToolbar2Tk,
)

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
RESULTS.mkdir(exist_ok=True)

SR = 22050
HOP = 512
FRAME = 2048


class DombraApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Dombra Sounds: Audio Analysis")
        self.root.geometry("1100x800")
        self.root.configure(bg="#F8E8EF")

        # Pink theme
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            ".",
            background="#F8E8EF",
            foreground="#493943",
            font=("Segoe UI", 10)
        )

        style.configure(
            "TFrame",
            background="#F8E8EF"
        )

        style.configure(
            "TLabel",
            background="#F8E8EF",
            foreground="#493943"
        )

        style.configure(
            "TButton",
            background="#D98AA6",
            foreground="#FFFFFF",
            padding=(12, 7),
            borderwidth=0
        )

        style.map(
            "TButton",
            background=[
                ("active", "#C87594"),
                ("pressed", "#B85C7A")
            ],
            foreground=[("active", "#FFFFFF")]
        )

        style.configure(
            "TNotebook",
            background="#F8E8EF",
            borderwidth=0
        )

        style.configure(
            "TNotebook.Tab",
            background="#F1D6E1",
            foreground="#493943",
            padding=(12, 7)
        )

        style.map(
            "TNotebook.Tab",
            background=[
                ("selected", "#FFFFFF"),
                ("active", "#EAC1D1")
            ],
            foreground=[("selected", "#493943")]
        )

        style.configure(
            "TLabelframe",
            background="#F8E8EF",
            foreground="#493943"
        )

        style.configure(
            "TLabelframe.Label",
            background="#F8E8EF",
            foreground="#493943"
        )

        self.audio = None
        self.filename = None
        self.rms = None
        self.times = None
        self.segments = []


        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")

        ttk.Label(
            top,
            text="Dombra Sounds: AI-Based Analysis of Kazakh Musical Audio",
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")

        buttons = ttk.Frame(top)
        buttons.pack(anchor="w", pady=8)

        ttk.Button(
            buttons, text="Open recording", command=self.open_audio
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            buttons, text="Analyze", command=self.analyze
        ).pack(side="left", padx=6)

        ttk.Button(
            buttons, text="Save plots", command=self.save_plots
        ).pack(side="left", padx=6)

        self.file_label = ttk.Label(top, text="Audio file not selected")
        self.file_label.pack(anchor="w")

        controls = ttk.LabelFrame(
            root, text="Settings", padding=10
        )
        controls.pack(fill="x", padx=10, pady=5)

        ttk.Label(controls, text="Activity threshold:").pack(side="left")

        self.threshold = tk.DoubleVar(value=0.18)

        ttk.Scale(
            controls,
            from_=0.05,
            to=0.60,
            variable=self.threshold,
            orient="horizontal",
            length=200,
        ).pack(side="left", padx=8)

        ttk.Label(
            controls,
            text="Minimum segment duration (sec.):",
        ).pack(side="left", padx=(12, 5))

        self.min_duration = tk.StringVar(value="0.08")
        ttk.Entry(
            controls, textvariable=self.min_duration, width=7
        ).pack(side="left")

        self.status = tk.StringVar(value="Choose an audio file.")
        ttk.Label(root, textvariable=self.status).pack(
            anchor="w", padx=12, pady=4
        )

        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        self.fig_wave = Figure(figsize=(9, 4), dpi=100)
        self.fig_spec = Figure(figsize=(9, 4), dpi=100)
        self.fig_features = Figure(figsize=(9, 4), dpi=100)

        self.canvases = {}

        for title, fig in [
            ("Waveform and Active Segments", self.fig_wave),
            ("Spectrogram", self.fig_spec),
            ("Features", self.fig_features),
        ]:
            frame = ttk.Frame(self.tabs)
            self.tabs.add(frame, text=title)

            canvas = FigureCanvasTkAgg(fig, master=frame)
            canvas.get_tk_widget().pack(fill="both", expand=True)

            toolbar = NavigationToolbar2Tk(
                canvas, frame, pack_toolbar=False
            )
            toolbar.update()
            toolbar.pack(fill="x")

            self.canvases[fig] = canvas

        self.show_empty()

    def show_empty(self):
        for fig in self.canvases:
            fig.clear()
            ax = fig.add_subplot(111)
            ax.text(
                0.5, 0.5, 'Upload the recording and click "Analyze"',
                ha="center", va="center",
                transform=ax.transAxes,
            )
            ax.set_axis_off()
            self.canvases[fig].draw()

    def open_audio(self):
        path = filedialog.askopenfilename(
            title="Choose a recording",
            initialdir=str(BASE / "recordings"),
            filetypes=[
                ("Audio files", "*.wav *.mp3 *.flac *.ogg *.m4a"),
                ("All files", "*.*"),
            ],
        )

        if not path:
            return

        try:
            audio, sr = librosa.load(path, sr=SR, mono=True)

            if len(audio) == 0:
                raise ValueError("File does not contain audio data.")

            self.audio = audio
            self.filename = Path(path)

            duration = len(audio) / sr
            self.file_label.config(
                text=f"{self.filename.name} | "
                     f"Duration: {duration:.2f} sec. | "
                     f"Sample Rate: {sr} Hz"
            )

            self.status.set('File loaded. Click "Analyze".')
            self.plot_waveform()

        except Exception as error:
            messagebox.showerror(
                "Error loading file",
                f"Failed to read file:\n{error}\n\n"
                "Try a WAV file or check your library installation."
            )

    def find_active_segments(self, rms, times):
        if len(rms) == 0 or np.max(rms) < 1e-8:
            return []

        threshold = np.max(rms) * self.threshold.get()
        active = rms >= threshold

        #Connecting short intervals between adjacent active windows
        max_gap = max(1, round(0.04 * SR / HOP))
        i = 0

        while i < len(active):
            if active[i]:
                i += 1
                continue

            start = i
            while i < len(active) and not active[i]:
                i += 1

            end = i

            if (
                start > 0
                and end < len(active)
                and end - start <= max_gap
            ):
                active[start:end] = True

        min_duration = float(self.min_duration.get())
        segments = []
        i = 0

        while i < len(active):
            if not active[i]:
                i += 1
                continue

            start = i
            while i < len(active) and active[i]:
                i += 1
            end = i

            start_time = float(times[start])
            end_time = float(times[min(end - 1, len(times) - 1)])

            if end_time - start_time >= min_duration:
                segments.append((start_time, end_time))

        return segments

    def plot_waveform(self):
        fig = self.fig_wave
        fig.clear()
        ax = fig.add_subplot(111)

        times = np.arange(len(self.audio)) / SR
        step = max(1, len(times) // 120000)

        ax.plot(
            times[::step],
            self.audio[::step],
            linewidth=0.5,
        )

        for start, end in self.segments:
            ax.axvspan(start, end, alpha=0.25)

        ax.set_title("Waveform and Detected Active Segments")
        ax.set_xlabel("Time (seconds)")
        ax.set_ylabel("Amplitude")
        ax.grid(True, alpha=0.25)

        self.canvases[fig].draw()

    def analyze(self):
        if self.audio is None:
            messagebox.showinfo(
                "No recording", "Please load a recording first."
            )
            return

        try:
            self.status.set("Analysis in progress...")
            self.root.update_idletasks()

            self.rms = librosa.feature.rms(
                y=self.audio,
                frame_length=FRAME,
                hop_length=HOP,
            )[0]

            self.times = librosa.frames_to_time(
                np.arange(len(self.rms)),
                sr=SR,
                hop_length=HOP,
            )

            self.segments = self.find_active_segments(
                self.rms, self.times
            )

            self.plot_waveform()
            self.plot_spectrogram()
            self.plot_features()

            self.status.set(
                f"Analysis completed. Active segments: "
                f"{len(self.segments)}. "
                "These are segments of elevated energy, not recognized notes."
            )

        except Exception as error:
            messagebox.showerror("Analysis Error", str(error))
            self.status.set("Failed to complete analysis.")

    def plot_spectrogram(self):
        fig = self.fig_spec
        fig.clear()
        ax = fig.add_subplot(111)

        D = librosa.stft(
            self.audio, n_fft=FRAME, hop_length=HOP
        )
        db = librosa.amplitude_to_db(np.abs(D), ref=np.max)

        image = librosa.display.specshow(
            db,
            sr=SR,
            hop_length=HOP,
            x_axis="time",
            y_axis="log",
            ax=ax,
        )

        ax.set_ylim(40, 10000)
        ax.set_title("Spectrogram of Dombra Recording")
        ax.set_xlabel("Time")
        ax.set_ylabel("Frequency (Hz)")

        fig.colorbar(image, ax=ax, label="Level (dB)")
        self.canvases[fig].draw()

    def plot_features(self):
        fig = self.fig_features
        fig.clear()

        ax1 = fig.add_subplot(211)
        ax1.plot(self.times, self.rms, linewidth=0.8)

        limit = np.max(self.rms) * self.threshold.get()
        ax1.axhline(
            limit, linestyle="--", label="Activity Threshold"
        )
        ax1.set_title("RMS Energy of the Signal")
        ax1.set_xlabel("Time (seconds)")
        ax1.set_ylabel("RMS")
        ax1.grid(True, alpha=0.25)
        ax1.legend()

        ax2 = fig.add_subplot(212)

        centroid = librosa.feature.spectral_centroid(
            y=self.audio,
            sr=SR,
            n_fft=FRAME,
            hop_length=HOP,
        )[0]

        centroid_times = librosa.frames_to_time(
            np.arange(len(centroid)),
            sr=SR,
            hop_length=HOP,
        )

        ax2.plot(centroid_times, centroid, linewidth=0.8)
        ax2.set_title("Spectral Centroid - Measure of Brightness")
        ax2.set_xlabel("Time (seconds)")
        ax2.set_ylabel("Frequency (Hz)")
        ax2.grid(True, alpha=0.25)

        fig.tight_layout()
        self.canvases[fig].draw()

    def save_plots(self):
        if self.audio is None:
            messagebox.showinfo(
                "No recording", "Please load a recording first."
            )
            return

        if not self.segments and self.rms is None:
            messagebox.showinfo(
                "No analysis", "Please click 'Analyze' before saving plots."
            )
            return

        name = self.filename.stem

        figures = [
            (self.fig_wave, f"{name}_waveform.png"),
            (self.fig_spec, f"{name}_spectrogram.png"),
            (self.fig_features, f"{name}_features.png"),
        ]

        try:
            for fig, filename in figures:
                fig.savefig(
                    RESULTS / filename,
                    dpi=180,
                    bbox_inches="tight",
                )

            messagebox.showinfo(
                "Done",
                f"Plots saved to folder:\n{RESULTS}",
            )

        except Exception as error:
            messagebox.showerror(
                "Save Error", str(error)
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = DombraApp(root)
    root.mainloop()
