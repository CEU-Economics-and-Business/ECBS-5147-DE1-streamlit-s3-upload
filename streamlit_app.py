import os
import time
from datetime import datetime

import boto3
import streamlit as st
from botocore.exceptions import BotoCoreError, ClientError

# Estimated price per request in USD (S3 in eu-west-1: $0.005 per 1,000 PUT and LIST requests)
PRICES = {"list_buckets": 0.005 / 1000, "list_objects_v2": 0.005 / 1000, "put_object": 0.005 / 1000}

# What the app did behind the scenes while drawing the page
under_the_hood = []


def add_under_the_hood(timestamp, service, event, comment):
    under_the_hood.append({"Time": timestamp, "Service": service, "Event": event, "Comment": comment})


def display_under_the_hood():
    with st.expander("Under the hood"):
        st.dataframe(under_the_hood, hide_index=True)


st.set_page_config(page_title="Upload to S3", page_icon="📤")
st.title("📤 Upload a file to S3")

# Stop with an error if an environment variable is missing
required = ["APP_USERNAME", "APP_PASSWORD", "AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_DEFAULT_REGION"]
missing = [name for name in required if not os.environ.get(name)]
if missing:
    st.error(f"Missing environment variables: {', '.join(missing)}")
    st.stop()

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
try:
    s3 = boto3.client("s3")
    start = time.perf_counter()
    response = s3.list_buckets()
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES["list_buckets"]
    add_under_the_hood(
        datetime.now(), "s3", "list_buckets",
        f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the buckets: {e}")
    st.stop()

# Pick a bucket
bucket = st.selectbox("Bucket", [b["Name"] for b in response["Buckets"]])

# Upload a file into it
uploaded_file = st.file_uploader("File")
if uploaded_file is not None and st.button("Upload", type="primary"):
    try:
        start = time.perf_counter()
        response = s3.put_object(Bucket=bucket, Key=uploaded_file.name, Body=uploaded_file)
        latency_ms = (time.perf_counter() - start) * 1000
        est_cost = PRICES["put_object"]
        add_under_the_hood(
            datetime.now(), "s3", "put_object",
            f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
        )
        st.success(f"Uploaded {uploaded_file.name} to {bucket}")
    except (ClientError, BotoCoreError) as e:
        st.error(f"Could not upload the file: {e}")

# List the files in the bucket
st.subheader(f"Files in {bucket}")
try:
    start = time.perf_counter()
    response = s3.list_objects_v2(Bucket=bucket)
    latency_ms = (time.perf_counter() - start) * 1000
    est_cost = PRICES["list_objects_v2"]
    add_under_the_hood(
        datetime.now(), "s3", "list_objects_v2",
        f"request ID {response['ResponseMetadata']['RequestId']}, {latency_ms:.0f} ms, ~${est_cost:.6f}",
    )
except (ClientError, BotoCoreError) as e:
    st.error(f"Could not list the files: {e}")
    st.stop()

files = response.get("Contents", [])
if files:
    st.dataframe(
        [{"File": f["Key"], "Size (bytes)": f["Size"], "Last modified": f["LastModified"]} for f in files],
        hide_index=True,
        column_config={"Last modified": st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")},
    )
else:
    st.info("This bucket is empty.")

display_under_the_hood()
