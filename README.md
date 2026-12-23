# IPL Analytics Platform

This is the combined Python app. Open **Learning Lab** to explore the IPL datasets or **Implementation** to use the trained models. The sidebar also opens **Match Prediction** and **Score Prediction** directly.

The project includes 11 match classifiers, four score regressors, the original preprocessing files, and the Learning Lab API. The saved match features cover 1,169 records through 16 April 2026. These are historical model estimates. The app does not fetch live scores.

## Put this project online

1. Extract the outer ZIP once. Keep the three inner `.csv.gz` files compressed. In the folder that contains this README you should see `home.py`, `requirements.txt`, `ipl_prediction_project` and `pythonmlproject`.
2. Open [GitHub's new repository page](https://github.com/new). Choose a name such as `ipl-analytics-platform`, select **Private**, leave the README option off and click **Create repository**.
3. Choose **uploading an existing file** in the empty repository. In Windows File Explorer, open the extracted folder, press **Ctrl+A**, then drag the selected contents into GitHub. Include both folders. Keep the file and folder names unchanged. Enter a commit message and commit to the default branch. If the repository already has files, use **Add file → Upload files**.
4. Verify that `home.py` and `requirements.txt` appear at the top level on GitHub. Check that `pythonmlproject/models` contains the trained files. The hidden `.streamlit/config.toml` file carries the original dark theme. If your upload skipped it, add it separately using **Add file → Create new file** with that path, and copy its contents from your extracted folder.
5. Sign in to [Streamlit Community Cloud](https://share.streamlit.io/) and connect GitHub. If the private repository is missing, review the requested permissions in **Settings → Linked accounts → Source control**. Connect private repositories if you agree.
6. Choose **Create app → Yup, I have an app**. Select your repository and its default branch, usually `main`. Enter `home.py` for the main file. Under **Advanced settings**, select **Python 3.12** and save. Click **Deploy**.
7. Test both modules before sharing. On **Match Prediction**, select two teams, venue, toss and season, then click **Predict Match Winner**. On **Score Prediction**, try 80 runs and two wickets after 10 overs. In **Learning Lab**, click **Load Active Dataset** with `ipl_matches.csv` selected.
8. Keep the GitHub repository private. For a résumé link, first make sure the dataset may be shown publicly. The lab exposes data previews and can export processed CSVs. In the app, choose **Share → Make this app public**. Open the generated `.streamlit.app` URL in a signed-out incognito window and repeat one prediction. Use that URL for **Live Demo**.

Streamlit may put an inactive app to sleep. Open the link before an interview so it has time to wake up. If a build fails, check the logs in **Manage app**, the selected Python version and the main file path. The first visit to the lab or player pages unpacks data and may take longer. Large datasets and repeated model training can exceed free hosting resources.

## Run in VS Code on Windows

Open the extracted folder in VS Code. In the terminal, with Python 3.12 installed, run these commands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run home.py
```

Open the local URL printed in the terminal. Keep the terminal open while using the local app. Stop with **Ctrl+C**. No separate FastAPI command or training step is needed. If another app uses port 8001, close that app or set `$env:IPL_API_PORT = "8010"` in PowerShell before starting Streamlit.

## Notes on the deployment copy

- The original home screen, sidebar and trained model files are included. The launcher uses portable paths. It starts FastAPI on the same host when Learning Lab opens and waits for the API to be ready.
- The large CSVs are compressed without changing their content. The duplicate raw training CSV, nested Git history, bytecode and machine-specific launchers are excluded. The training loader can use the restored `pythonmlproject/IPL.csv` after you open Player Analytics. Retraining is optional and overwrites saved models. Use a separate local copy for training.
- Model versions match the original scikit-learn and XGBoost files. TensorFlow is omitted because neither module imports it. Never load model files from untrusted sources.
- Player and team pages load only the columns they use. Processed CSV exports belong to the current lab session. Download your export before leaving. Cloud restarts can clear session data.
- Cross-validation and learning curves run on demand. Failed model calls report errors instead of substituting a prediction. The two illustrative tuning charts are labelled. Do not quote their example values as measured accuracy.
- Team 1 represents the side batting first in the training data. Set the toss inputs accordingly. The input season changes a model feature while the lookup counts use the full history. Historical scenarios are not forecasts made with only information available on that date. The supplied season encoding combines 2020/21 with 2021, and player Elo uses Player of the Match awards as a proxy.
