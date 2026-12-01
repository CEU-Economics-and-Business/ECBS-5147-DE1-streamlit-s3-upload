import os

import boto3
import streamlit as st

st.title("Upload a file to S3")

# Log in with the username and password from the environment variables
username = st.text_input("Username")
password = st.text_input("Password", type="password")
if username != os.environ["APP_USERNAME"] or password != os.environ["APP_PASSWORD"]:
    st.stop()

# boto3 reads AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY and AWS_DEFAULT_REGION from the environment
s3 = boto3.client("s3")

# Pick a bucket
bucket_names = [bucket["Name"] for bucket in s3.list_buckets()["Buckets"]]
bucket = st.selectbox("Bucket", bucket_names)

# Upload a file into it
uploaded_file = st.file_uploader("File")
if uploaded_file is not None and st.button("Upload"):
    s3.upload_fileobj(uploaded_file, bucket, uploaded_file.name)
    st.success(f"Uploaded {uploaded_file.name} to {bucket}")

# List the files in the bucket
st.subheader(f"Files in {bucket}")
response = s3.list_objects_v2(Bucket=bucket)
for obj in response.get("Contents", []):
    st.write(obj["Key"])
