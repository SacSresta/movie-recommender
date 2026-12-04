# Movie Recommender

A Streamlit movie recommender that ranks films using a precomputed content-similarity matrix and retrieves poster images from The Movie Database (TMDB).

## How it works

- `movies_dict.pkl` contains the movie records used by the app.
- `similarity.pkl` contains the precomputed similarity scores used to rank recommendations.
- The app returns the five highest-scoring movies, excluding the selected title.
- TMDB is used only for poster images. Recommendations work without a TMDB token.

This project uses content-based similarity. It does not implement a multi-armed bandit or learn from user feedback.

## Setup

Use Python 3.10 or newer.

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The repository includes `movies_dict.pkl` and `similarity.zip`. The app expects `similarity.pkl` in the repository root. Extract that file from the archive into the root before starting the app; the extracted file is ignored by Git because it is a generated model artifact.

```bash
unzip -j similarity.zip similarity.pkl -d .
```

If the archive does not contain a root entry named `similarity.pkl`, inspect its contents and place the matching similarity matrix at that path. The metadata and similarity matrix must come from the same movie ordering.

## TMDB poster token (optional)

The app no longer embeds a TMDB credential. Set a TMDB API Read Access Token as an environment variable if you want posters.

Linux/macOS:

```bash
export TMDB_API_READ_ACCESS_TOKEN="your_tmdb_read_access_token"
```

Windows PowerShell:

```powershell
$env:TMDB_API_READ_ACCESS_TOKEN = "your_tmdb_read_access_token"
```

Then run:

```bash
streamlit run app.py
```

For hosted deployments, add `TMDB_API_READ_ACCESS_TOKEN` through the host's secret/environment-variable settings. Never commit the real token. Poster lookup uses request timeouts and degrades gracefully if the token or poster is unavailable.

## Data and security notes

The app loads local pickle files. Only use artifacts you trust: Python pickle files can execute code when loaded. The notebook and included TMDB CSV files are provided for exploration; this app reads the precomputed pickle artifacts and does not retrain the recommender on startup.
