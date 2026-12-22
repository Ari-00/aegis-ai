# Deployment

For the full hosted stack see [Cloud setup](CLOUD.md).

## Public demo on GitHub Pages

Only the files in [docs](docs/) are served by Pages. The demo reads a snapshot generated from the same [comparison rules](backend/app/analysis.py) and [fictional corpus](backend/app/corpus.py) as the local app. It has no API calls, accounts, file uploads or live model inference.

1. Create a public GitHub repository and push the source to its main branch.
2. If you fork this project, update the repository links in docs/index.html and the demo link in README.md.
3. In repository Settings, open Pages. Under Build and deployment, choose **Deploy from a branch**.
4. Choose **main** and **/docs**, then save. Wait for the Pages deployment to finish in Actions.
5. Open **Visit site**. Choose Northstar and Backup recovery. Check for a 24-hour difference. Switch to Meridian and check for a consistent result.

After changing the rules or synthetic data, run the following from the repository root in the Python environment described in the [README](README.md).

```sh
python -m scripts.export_demo
git diff -- docs/data.js
```

Review the generated file for public suitability. Commit and push the updated snapshot with the source changes. CI checks that the snapshot matches the exporter. Keep personal data, credentials, models and uploads out of the repository.

[GitHub Pages publishing settings](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)

## Full local application

1. Install Docker with Compose and start Docker.
2. Clone the repository, then open a terminal at its root.
3. Run `docker compose config --quiet` followed by `docker compose up --build`.
4. Check [API health](http://127.0.0.1:8000/health), then open [the UI](http://127.0.0.1:3000/).
5. Use the included demo workspace and fictional files. Stop with Ctrl+C and run `docker compose down`.

This approach uses local hardware and has no cloud hosting bill. The default Compose file binds to loopback. Keep the full app local. Uploaded files and the SQLite database are stored unencrypted. See [SECURITY.md](SECURITY.md).
