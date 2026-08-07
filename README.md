# Platano Workout Power

Platano Workout Power is a local-first workout tracker for a Weider 2980X setup and Peloton routines. It runs as a Streamlit app on a computer at home and can be opened from an iPad on the same Wi-Fi.

## Current v0.1 scope

- Today's workout view with set checkoff
- SQLite persistence in `data/progress.db`
- Weight/reps history per exercise
- Simple progressive overload suggestions
- Exercise library with setup notes
- Body-weight tracking
- BMI and water tracking
- Weekly Weider/Peloton training plan
- In-app roadmap page
- Progress charts

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Then open the displayed URL from the computer, or open `http://YOUR-COMPUTER-IP:8501` from an iPad on the same Wi-Fi.

## Deploy on Streamlit Community Cloud

1. Push this repository to GitHub.
2. Go to `https://share.streamlit.io`.
3. Choose the repository, the `main` branch, and `app.py`.
4. Deploy the app.

The local SQLite database at `data/progress.db` is ignored by Git and is not uploaded. A new database will be created automatically in Streamlit Cloud.

## Roadmap

- v0.2: weekly plan completion tracking and custom workout builder
- v0.3: PR detection, progression rules, and deload suggestions
- v0.4: Peloton ride logging and import exploration
- v0.5: nutrition, grocery list, and coaching prompts
