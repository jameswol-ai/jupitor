# JUPITOR
## Celestial Gravity & Galilean Moons Laboratory

JUPITOR is a Streamlit-based planetary exploration and mission-visualization workspace.

### Application modules
- **Overview:** mission-control landing page and Solar System summary.
- **Solar System:** planetary orbit visualization and reference data.
- **Jupiter:** Jovian science profile and system overview.
- **Galilean Moons:** Io, Europa, Ganymede and Callisto explorer.
- **Orbital Laboratory:** interactive circular two-body orbit approximation.
- **6G Relay Network:** conceptual deep-space relay topology and illustrative link-budget calculator.
- **Mission Data:** reference tables, model assumptions and CSV export.

### Run locally
Python 3.10 or newer is recommended.

```bash
git clone https://github.com/jameswol-ai/jupitor.git
cd jupitor
python -m venv .venv
source .venv/bin/activate
# Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local URL printed by Streamlit, usually http://localhost:8501.

### Deployment
Deploy `streamlit_app.py` to Streamlit Community Cloud or another Streamlit-compatible host. Set the app entry point to `streamlit_app.py`.

The repository's existing `vercel.json` and Flask API are separate deployment components; they do not, by themselves, host a Streamlit server. The live website and Streamlit deployment therefore need an explicit hosting arrangement if they are to share one public URL.

### Scientific scope and limitations
- Planet positions are simplified circular-orbit phase estimates based on mean orbital radii and periods.
- Galilean moon positions are illustrative.
- Orbital calculations use an ideal two-body circular-orbit approximation.
- The 6G relay topology and link-budget inputs are conceptual engineering studies.
- No chart or value in this application is operational spacecraft telemetry or suitable for flight navigation.

### Project structure
```
streamlit_app.py     # Main Streamlit application
requirements.txt     # Python dependencies
README.md            # Project documentation
api/                 # Existing Flask API component
pwa/                 # Existing PWA shell
vercel.json          # Existing Vercel routing configuration
```

### License
See [LICENSE](LICENSE).
