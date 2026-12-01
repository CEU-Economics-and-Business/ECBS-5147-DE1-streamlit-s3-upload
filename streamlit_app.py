import os

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

st.set_page_config(page_title="Upload to S3", page_icon="📤")
st.title("📤 Upload a file to S3")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables.
# The login box collapses once the credentials are correct.
logged_in = (
    st.session_state.get("username") == os.environ["APP_USERNAME"]
    and st.session_state.get("password") == os.environ["APP_PASSWORD"]
)
with st.expander("Logged in" if logged_in else "Log in", expanded=not logged_in):
    st.text_input("Username", key="username")
    st.text_input("Password", type="password", key="password")
if not logged_in:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    bucket_names = [bucket["Name"] for bucket in s3.list_buckets()["Buckets"]]
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

# Pick a bucket
bucket = st.selectbox("Bucket", bucket_names)

# Upload a file into it
uploaded_file = st.file_uploader("File")
if uploaded_file is not None and st.button("Upload", type="primary"):
    try:
        s3.upload_fileobj(uploaded_file, bucket, uploaded_file.name)
        st.success(f"Uploaded {uploaded_file.name} to {bucket}")
    except (ClientError, BotoCoreError) as e:
        st.error(f"Could not upload the file: {e}")

# List the files in the bucket
st.subheader(f"Files in {bucket}")
try:
    files = s3.list_objects_v2(Bucket=bucket).get("Contents", [])
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the files: {e}")
    st.stop()

if files:
    st.dataframe(
        [{"File": f["Key"], "Size (bytes)": f["Size"], "Last modified": f["LastModified"]} for f in files],
        hide_index=True,
        column_config={"Last modified": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")},
    )
else:
    st.info("This bucket is empty.")
