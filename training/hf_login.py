# This code is to log in Hugging Face as Llama model requires it
from huggingface_hub import login

def hf_login():
    try:
        with open("../TOKEN.txt", 'r') as f:
            token = f.read().strip()
        login(token=token)
        print("Login successful!")
        return True
    except:
        print("Failed to login to Hugging Face")
        return False

if __name__ == "__main__":
    hf_login()