# Movie Watchlist

Flask application for browsing movie/TV metadata and maintaining a local watchlist.

## Local configuration

Install dependencies with `python -m pip install -r requirements.txt`. Copy
`.env.example` to `.env` only if `.env` does not already exist, then fill in values
privately. The example contains empty values only.

- `TMDB_API_KEY`: your TMDB key, required for movie/TV metadata features.
- `OMDB_API_KEY`: your OMDb key, read only from the environment. If omitted,
  optional IMDb-rating enrichment is skipped; no OMDb request is sent. Configured
  OMDb requests use HTTPS.
- `FLASK_SECRET_KEY`: a private random signing secret of at least 32 bytes.
  Startup refuses a missing, blank, or shorter value. Generate one locally with
  `python -c 'import secrets; print(secrets.token_hex(32))'` and save it only in
  your private configuration.

Run `python app.py` and open `http://127.0.0.1:5001`. Debugging defaults to off.
For explicit local debugging only, use
`flask --app app run --host 127.0.0.1 --port 5001 --debug`.

## Security scope

This remediation changes configuration only. The shared watchlist still lacks
authentication/ownership protection, and stored-field HTML rendering and
cross-origin write protection need a separate security change. Keep this a local
development application; it is not ready for public deployment.

The former OMDb fallback and Flask development secret remain in Git history.
Rotate/revoke any active exposed credentials separately and update private
configuration. No credential rotation or history rewrite is performed here.

## Configuration regression tests

Run `python -m unittest discover -s tests -v`. These checks mock database access
and HTTP calls; they do not create a watchlist database or contact movie services.
