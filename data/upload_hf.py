from huggingface_hub import login, upload_folder

# (optional) Login with your Hugging Face credentials
login()

# Push your dataset files
upload_folder(folder_path="data/single", repo_id="sparksk/chronosense-semantic", repo_type="dataset")
