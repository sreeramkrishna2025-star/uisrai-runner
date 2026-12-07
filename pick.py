# HF repo se Q4 GGUF file chuno aur download karo. Argumet: repo pattern  (jaise: bartowski/X-GGUF Q4_K_M). Public file, koi secret nahi.
import sys, os
from huggingface_hub import list_repo_files, hf_hub_download
repo, pat = sys.argv[1], sys.argv[2]
fs = [f for f in list_repo_files(repo) if f.lower().endswith(".gguf") and pat.lower() in f.lower() and "-of-" not in f]
if not fs: sys.exit("file nahi mili: " + repo + " " + pat)
f = sorted(fs, key=len)[0]; print("file:", f)
p = hf_hub_download(repo, f, local_dir="models"); print(p, os.path.getsize(p) // 2**20, "MB")
open("model_path.txt", "w").write(p)
