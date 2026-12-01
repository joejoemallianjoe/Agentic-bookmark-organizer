# Agentic Bookmark Organizer
This is a simple agentic bookmark organizer using local LLMs with ollama and Python
Simple agentic bookmark organizer using local LLMs with ollama and Python

## The problem

I often find a lot of interesting articles, TV shows, tutorial resources, etc. that I know I might want to visit later, but I don't like to clutter my tabs, so I usually bookmark it and close the tab as quickly as possible. However, finding the correct place for the bookmark takes time, and I'm usually too lazy to do it. A few months later, when I remember some obscure resource I bookmarked, I search through my bookmarks, but I can't find it because I don't tremember which browser and/or which folder it was in.

## The goal

The goal of this project is to get an MVP agentic bookmark organizer that can take in bookmark data, process it, and then present a new taxonomy for approval.

## How it works

A local LLM is hooked up to Python using the ollama library. When the Python program is run, there will be an initial greeting message. Here, you can ask it to organize your bookmarks. It will then prompt you to enter your bookmarks file (must be in the Netscape HTML format), process it, brainstorm a new taxonomy, organize your bookmarks, and then present its proposed plan to you. You can then either respond with `/approve` or /`reject` to approve or reject the plan in the terminal line. 
![Architectural Diagram](docs/Architectural%20Flowchart%20v3.png)

## Tech Stack

- **Language:** Python
- **Libraries:** json, bs4, Pydantic, ollama
- **Local LLM:** Qwen3.5:4b

## Setup

## Prerequisites
Make sure you have the following:
- An [SMS-verified](https://www.kaggle.com/discussions/general/331276) [Kaggle account](https://www.kaggle.com/account/login?phase=startRegisterTab&returnUrl=%2F) for free GPU access
- [A fresh Kaggle notebook](https://www.kaggle.com/docs/notebooks)

## Installation

### 1. **Prepare the Kaggle Environment**
- Sign in to [Kaggle](https://kaggle.com) and create a **New Notebook**
- Delete any cells inside your Kaggle notebook
- Switch to GPU T4 X2 accelerator: Go to **Settings** --> **Accelerator** --> **GPU T4 x2**. Note that you need SMS-verification to access Kaggle GPUs. You will get 30 free GPU hours per week as a free user.

### 2. **Clone the repository and install dependencies & local LLM**
In a new code cell, run:

```bash
!git clone https://github.com/joejoemallianjoe/Agentic-bookmark-organizer
%cd /kaggle/working/Agentic-bookmark-organizer
!pip install -r requirements.txt
!sudo apt-get install zstd
!curl -fsSL https://ollama.com/install.sh | sh
```

### 3. **Start the ollama server and install the local LLM**
In another code cell, run:

```python
import subprocess, time

subprocess.Popen(["ollama", "serve"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL)

time.sleep(5)

!ollama pull qwen3.5:4b
```

## Running the Project
### 1. **Running the application**
Once everything is installed, run the application in a new code cell with:

```bash
!python src/main.py
```

### 2. **Uploading your bookmark file to Kaggle**
When the application asks you to upload a file and paste its file path, follow these instructions.
* If your right sidebar is not already open, go to **View** --> **Show sidebar**
![Uploading file 1](images/uploading1.png)
* In the right sidebar, press **Upload** --> **New Dataset**![Uploading 2](images/uploading2.png)
* Press **Browse Files** and find your bookmark file and upload it
* You'll be prompted to enter a dataset title. Enter whatever you'd like, then press **Create**
* Once it's created, you'll see your new dataset under **DATASETS**. If you don't see your file inside of the data set you made, press the triangle expander button next to it. You should now see the file you uploaded.
![Uploading 3](images/uploading3.png)
* Hover over your file and press the **copy file path** button.![Uploading 4](images/uploading4.png)
* You have now successfully uploaded a file and obtained its file path.

### 3. **Accessing the export file**
Once the local LLM has successfully generated an export file, follow these steps to download the export Netscape HTML file.
* Press the triangle expander button next to **/kaggle/working** if it isn't expanded already
![Expanding kaggle working button](images/accessing1.png)
* Look for a file named **organized_bookmarks.html**. If you don't see it, you may need to hit the refresh button a few times:
![Refreshing the directory](images/accessing2.png)
* Once it appears, hover over it and click the three dots --> **Download**:
![Downloading the organized bookmarks file](images/accessing3.png)
* You've now successfully downloaded the organized bookmarks!

## Roadmap

- [ ] Pull real-time bookmarks without user needing to upload bookmark file
- [ ] Add cross-browser compatibility with internal browser format --> intermediate Netscape HTML format --> project-specific yaml
- [ ] Automatically replace bookmarks once approved without needing to generate export file
- [ ] Experiment with shorter/more concise file formats and prompts to save tokens
- [ ] Add "Uncertain" category to ask user follow-up questions
- [ ] Incorporate user responses from rejected plans to guide local LLM when drafting a new plan
