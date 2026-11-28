# AI-Based-Kazakh-Music-Dombyra-Analysis
Audio signal analysis of a self-recorded Kazakh dombyra performance using waveform visualization, spectrograms and audio features.

The project uses a self-recorded performance of "Ata Tolgauy" by Nurgisa Tlendiyev as its audio example.

## Features

- **Waveform Visualization:** displays the audio signal over time.
- **Active Segment Detection:** identifies active portions of the recording.
- **Activity Threshold:** allows users to adjust the threshold used for detecting active audio segments.
- **Minimum Segment Duration:** allows users to specify the minimum duration of a detected segment.
- **Spectrogram Analysis:** visualizes the distribution of audio energy across time and frequency.
- **RMS Energy:** measures changes in the signal's energy over time.
- **Spectral Centroid:** provides an indication of the spectral brightness of the audio signal.

## Project Structure

```text
dombyra_sounds/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── recording/
│   └── [audio recording]
│
└── results/
    ├── Ata Tolgauy - Nurgisa Tlendiev_waveform.png
    ├── Ata Tolgauy - Nurgisa Tlendiev_spectrogram.png
    ├── Ata Tolgauy - Nurgisa Tlendiev_features.png
    └── application_interface.png
```

The `.venv` virtual environment is not included in the repository. Each user should create their own environment by following the installation instructions below.

## Requirements

- Windows
- Python 3.11
- pip

Python 3.11 is the version used in the original development setup.

## Installation and Setup (Windows)

Follow these steps to download and run the application on your computer.

### Step 1. Download the Repository

1. Open the GitHub repository.
2. Click the green **Code** button.
3. Select **Download ZIP**.
4. Extract the downloaded ZIP archive.
5. Open the extracted `dombyra_sounds` folder in Visual Studio Code.

Alternatively, clone the repository using Git:

```powershell
git clone https://github.com/aizhxn/ai-based-kazakh-music-analysis.git
cd ai-based-kazakh-music-analysis
```

### Step 2. Open the Project in Visual Studio Code

1. Open Visual Studio Code.
2. Select **File → Open Folder**.
3. Choose the `dombyra_sounds` project folder.
4. Open **Terminal → New Terminal**.

Make sure the terminal is located in the project directory, where `app.py` and `requirements.txt` are stored.

### Step 3. Create a Virtual Environment

Run:

```powershell
py -3.11 -m venv .venv
```

This creates a local virtual environment in the `.venv` folder.

### Step 4. Activate the Virtual Environment

In PowerShell, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope Process
```

Then activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If activation is successful, `(.venv)` will appear at the beginning of the terminal prompt.

### Step 5. Install the Required Libraries

Upgrade pip:

```powershell
python -m pip install --upgrade pip
```

Install the project dependencies:

```powershell
python -m pip install -r requirements.txt
```

### Step 6. Add the Audio Recording

Place the audio file required by the application in the `recording` folder.

If the application expects a specific filename or file path, make sure the file matches the path configured in `app.py`.

The example recording used during development is a dombra performance of "Ata Tolgauy" by Nurgisa Tlendiyev.

### Step 7. Run the Application

Make sure the virtual environment is activated and run:

```powershell
python app.py
```

The application should start.

## Results and Visualizations

### Waveform and Active Segments

![Waveform and Active Segments](results/Ata Tolgauy - Nurgisa Tlendiev_waveform.png)

### Spectrogram

![Spectrogram](results/Ata Tolgauy - Nurgisa Tlendiev_spectrogram.png)

### Audio Feature Analysis

![RMS Energy and Spectral Centroid](results/Ata Tolgauy - Nurgisa Tlendiev_features.png)

### Application Interface

![Application Interface](results/application_interface.png)

## Audio Recording

| Attribute | Description |
|---|---|
| Instrument | Dombra |
| Musical piece | Ata Tolgauy |
| Composer | Nurgisa Tlendiyev |
| Recording | Self-recorded performance |

## Project Background

This project explores the application of audio signal processing techniques to traditional Kazakh music.

By analyzing a dombra performance, the application demonstrates how waveform visualization, spectrograms, and audio features can be used to examine the acoustic structure of a musical recording.

The project combines practical programming, audio data processing, feature extraction, and interactive visualization.

## Author

**Aizhan K.**

Bachelor's Degree in Information and Communication Technologies  
Specialization: Network Security  
International Information Technology University, Kazakhstan

GitHub: https://github.com/aizhxn
