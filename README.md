# DP World Coding Challenge

## Running Executable

Double click on the DPWorldChallenge.exe to run the executable file I already built for Windows machines. Included in the folder is the example.xml file with the data from the initial email that can be imported in the GUI. If you would like to run the program from source or build your own executable file, see below.

## Installation

### Requirements

- Python 3.7+
- PyQt6

### Running from Source

```bash
pip install PyQt6
python main.py
```

### Building an Executable

The method I used to create the executable:

```bash
python -m pip install PyInstaller
python -m PyInstaller --onefile --windowed --name="DPWorldChallenge" main.py
```

The executable created in this way will be found under dist/