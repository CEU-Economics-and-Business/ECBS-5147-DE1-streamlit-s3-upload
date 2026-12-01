# ECBS-5147-DE1-streamlit-s3-upload

Pick an S3 bucket, upload a file to it, and see the files in it.

## Configure

Create a `.env` file (it's in `.gitignore`, never commit it):

```
APP_USERNAME="admin"
APP_PASSWORD="choose-a-password"
AWS_ACCESS_KEY_ID="..."
AWS_SECRET_ACCESS_KEY="..."
AWS_DEFAULT_REGION="eu-west-1"
```

## Run locally

```
uv run --env-file .env streamlit run streamlit_app.py
```

## Deploy to Streamlit Community Cloud

Create the app from this repository on [share.streamlit.io](https://share.streamlit.io) (Python
3.13 under *Advanced settings*), and paste the content of your `.env` under *Secrets*. Streamlit
turns these into environment variables.
