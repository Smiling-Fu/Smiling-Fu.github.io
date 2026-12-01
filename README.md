# Smiling-Fu.github.io

Personal academic website for **Zihao Fu (付子豪)**, Ph.D. Student at the Department of Automation, Tsinghua University.

## Directory Structure

```text
Smiling-Fu.github.io/
├── index.html                 # Generated static homepage (deployed by GitHub Pages)
├── css/style.css              # Academic layout & responsive styles
├── js/main.js                 # Mobile menu toggle & copy-to-clipboard helpers
├── data/
│   ├── profile.json           # Personal info, bio, research interests, contact, links
│   ├── publications.json      # Paper entries (authors, venue, abstract, links, figure, BibTeX)
│   └── projects.json          # Research project cards
├── templates/
│   └── index.template.html    # HTML template rendered by scripts/build.py
├── scripts/
│   └── build.py               # Zero-dependency Python 3 build script
├── assets/
│   ├── avatar/                # Optional portrait image
│   └── figures/               # Optional paper teaser figures
└── .nojekyll                  # Disable Jekyll on GitHub Pages
```

## Maintenance Guide

1. **Add a new publication**: Edit `data/publications.json` and append/prepend a JSON object (including `title`, `authors`, `venue`, `date`, `summary`, `highlights`, `abstract`, `links`, `bibtex`, and optional `figure` path under `assets/figures/`).
2. **Add or update a research project**: Edit `data/projects.json`.
3. **Update personal info, bio, or links**: Edit `data/profile.json` (for example, set `"avatar": "assets/avatar/photo.jpg"` or `"cvUrl": "assets/cv.pdf"`).
4. **Rebuild `index.html` and preview locally**:
   ```powershell
   python scripts/build.py
   python -m http.server 8080
   ```
5. **Publish updates**:
   ```powershell
   git add .
   git commit -m "Update site content"
   git push
   ```
