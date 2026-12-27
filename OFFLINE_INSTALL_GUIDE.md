# Offline installation guide (Windows 10 + VS Code)

## Important: the five uploaded files are source archives, not ready-to-install wheels

The `wheelhouse` folder currently contains the five `.tar.gz` source archives you supplied:
- streamlit 1.69.0
- pandas 3.1.2
- numpy 2.5.5
- simpy 4.1.2
- plotly 7.3.0

These files alone are **not a complete offline installer**. They do not include all transitive dependencies, and some source packages may need build tools or build dependencies. Therefore, simply running `pip install --no-index` with only these five archives may fail.

## Recommended way to prepare a complete offline package set

Use a computer with internet that has the **same Python version and architecture** as the offline Windows 10 computer.

1. Open this project folder in VS Code.
2. Open Terminal and run:

```powershell
py --version
py -c "import platform; print(platform.architecture())"
```

3. Download compatible prebuilt wheels for the project and all dependencies:

```powershell
py -m pip download --only-binary=:all: -r requirements.txt -d wheelhouse
```

If this command reports that a package has no compatible wheel, do not rely on the source archive as a guaranteed offline replacement. Match the Python version/architecture or choose a compatible package version first.

4. Copy the **entire project folder** to a USB drive and move it to the offline computer.

## Install on the offline Windows computer

Open the project folder in VS Code Terminal:

```powershell
py -m venv .venv
.venv\Scripts\activate
python -m pip install --no-index --find-links=wheelhouse -r requirements.txt
```

Then run:

```powershell
python -m streamlit run app.py
```

Open `http://localhost:8501` if the browser does not open automatically.

## Note

The five source archives supplied by the user have been kept in `wheelhouse` for reference. The complete dependency wheel set still needs to be downloaded using the command above on an internet-connected computer. Do not assume the project is fully offline-installable until that command has completed successfully and the resulting wheelhouse has been transferred.
