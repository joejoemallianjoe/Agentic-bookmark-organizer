# Agentic Bookmark Organizer
This is a simple agentic bookmark organizer using local LLMs with ollama and Python
Simple agentic bookmark organizer using local LLMs with ollama and Python

## The problem

I often find a lot of interesting articles, TV shows, tutorial resources, etc. that I know I might want to visit later, but I don't like to clutter my tabs, so I usually bookmark it and close the tab as quickly as possible. However, finding the correct place for the bookmark takes time, and I'm usually too lazy to do it. A few months later, when I remember some obscure resource I bookmarked, I search through my bookmarks, but I can't find it because I don't tremember which browser and/or which folder it was in.

## The goal

The goal of this project is to get an MVP agentic bookmark organizer that can take:
- Take bookmark data
- Process it
- Create a new taxonomy for approval
- Once approved, classify all my bookmarks and generate an export file for me.

## How it works

A local LLM is hooked up to Python using the ollama library. When the Python program is run, there will be an initial greeting message. You can say "organize my bookmarks" or type "/organize" in chat, and the local LLM will call the /organize tool. The /organize tool will ask you to upload your bookmark file and then enter the path to your bookmark file (must be in the Netscape HTML format). Next, the local LLM will process it, brainstorm a new taxonomy, and then present it to youo for approval. You can respond with `/approve` to approve it, `/reject` to reject it, or `/quit` to quit. If you type `/approve`, the local LLM statelessly goes through all of the bookmarks in your file and re-organizes them according to the approved taxonomy. Finally, it will export it to a Netscape HTML file and list the file path for you.

![Architectural Diagram](docs/architectural%20flowchart%20v4.png)

## Tech Stack

- **Language:** Python
- **Libraries:** ollama, json, PyYAML, bookmarks_parser, transformers, pydantic, bkmk, rich
- **Local LLM:** Qwen3.5:4b

## Setup

## Prerequisites
Make sure you have the following:
- An [SMS-verified](https://www.kaggle.com/discussions/general/331276) [Kaggle account](https://www.kaggle.com/account/login?phase=startRegisterTab&returnUrl=%2F) for free GPU access
- [A fresh Kaggle notebook](https://www.kaggle.com/docs/notebooks)
- A Netscape HTML file of bookmarks: [Chrome](https://support.google.com/chrome/answer/96816?hl=en) [Microsoft Edge](https://www.microsoft.com/en-us/edge/learning-center/back-up-passwords-favorites?form=MA13I2)

## Installation

### 1. **Prepare the Kaggle Environment**
- Sign in to [Kaggle](https://kaggle.com) and create a **New Notebook**
- Delete any starter code Kaggle puts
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
%run src/main.py
```

Note that if you are running this code cell for the first time, the initial warmup stage will take a bit of time due to initialization overhead from loading the model into RAM/VRAM and allocating the KV cache.

### 2. **Uploading your bookmark file to Kaggle**
When the application asks you to upload a file and paste its file path, follow these instructions.
* If your right sidebar is not already open, go to **View** --> **Show sidebar**
![Uploading file 1](images/uploading1.png)
* In the right sidebar, press **Upload** --> **New Dataset**![Uploading 2](images/uploading2.png)
* Press **Browse Files** and find your bookmark file and upload it. Note that it should be in the **Netscape HTML** format.
* You'll be prompted to enter a dataset title. Enter whatever you'd like, then press **Create**
* Once it's created, you'll see your new dataset under **DATASETS**. If you don't see your file inside of the data set you made, press the triangle expander button next to it. You should now see the file you uploaded.
![Uploading 3](images/uploading3.png)
* Hover over your file and press the **copy file path** button.![Uploading 4](images/uploading4.png)
* You have now successfully uploaded a file and obtained its file path. Note that the synthesis stage will take some time.

### 3. **Accessing the export file**
Once the local LLM has successfully generated an export file, follow these steps to download the export Netscape HTML file.
* Press the triangle expander button next to **/kaggle/working** if it isn't expanded already
![Expanding kaggle working button](images/accessing1.png)
* Navigate to **Agentic-bookmark-organizer**. Click the triangle expander button
* Look for a file named **organized_bookmarks.html**. If you don't see it, you may need to hit the refresh button next to **Agentic-bookmark-organizer** a few times
* Once it appears, hover over it and click the three dots --> **Download**:
* You've now successfully downloaded the organized bookmarks!

## Example Usage

**Start the application:**
```bash
%run src/main.py
```

**Input: /organize**
```text
Warming up qwen3.5:4b...
Warmed up qwen3.5:4b!
Chat started! Type /quit to exit.
: Hello! I am your personal bookmark organizer assistant. Type /organize to input a bookmark file, and I will 
generate a proposed taxonomy and classification for you. Alternatively, ask me to organize your files and I will 
call it for you!
[User]:  /organize
[TOOL]: Prompting user for file
Upload a Netscape HTML file. Once it finishes uploading, enter the file path here: 
```

**Upload a Netscape HTML file:**
1. **View** --> **Show sidebar**
![Uploading file 1](images/uploading1.png)
2. **Upload** --> **New Dataset**
![Uploading 2](images/uploading2.png)
3. **Browse files**, then upload your Netscape HTML file
4. **Enter a dataset title**
![alt text](images/exusage1.png)
5. **Create** --> **Close**
6. Click the triangle expander button
![alt text](images/exusage2.png)
7. Copy file path of uploaded bookmark file
![alt text](images/exusage3.png)

**Paste file path into CLI:**
I inputted `/kaggle/input/datasets/ajonejoemallian/my-bookmark-data-yay/favorites_11_13_26 (1).html`
and `/approve`.
```
Upload a Netscape HTML file. Once it finishes uploading, enter the file path here: 
 /kaggle/input/datasets/ajonejoemallian/my-bookmark-data-yay/favorites_11_13_26 (1).html
Chunked bookmark data
Processing chunk 1...
Processed chunk 1
Synthesizing final taxonomy
[TOOL]: Successfully generated final taxonomy.
Root
├── Education
│   ├── Stanford Encyclopedia of Philosophy
│   ├── Google Scholar
│   ├── Khan Academy
│   └── Wolfram Alpha
├── Google Services
│   ├── Google
│   └── Gmail
├── Chess
│   ├── Chessable
│   ├── Chess.com
│   └── Lichess
├── Programming
│   ├── GitHub
│   ├── Pydantic Docs
│   ├── Hugging Face
│   ├── Stack Overflow
│   ├── Ollama
│   ├── Python 3 Documentation
│   └── MDN Web Docs
├── Reference
│   └── Wikipedia
├── Entertainment
│   ├── Reddit
│   ├── ESPN
│   └── YouTube
├── Shopping and Lifestyle
│   ├── Amazon
│   ├── Allrecipes
│   └── NYT Cooking
└── Other bookmarks
[TOOL]: Type /approve to approve the taxonomy, /reject to reject, and /quit to cancel.
[User]:  /approve
Classifying bookmarks...
Classifying bookmark 0/23
Classified bookmark 0/23
Classifying bookmark 1/23
Classified bookmark 1/23
Classifying bookmark 2/23
Classified bookmark 2/23
Classifying bookmark 3/23
Classified bookmark 3/23
Classifying bookmark 4/23
Classified bookmark 4/23
Classifying bookmark 5/23
Classified bookmark 5/23
Classifying bookmark 6/23
Classified bookmark 6/23
Classifying bookmark 7/23
Classified bookmark 7/23
Classifying bookmark 8/23
Classified bookmark 8/23
Classifying bookmark 9/23
Classified bookmark 9/23
Classifying bookmark 10/23
Classified bookmark 10/23
Classifying bookmark 11/23
Classified bookmark 11/23
Classifying bookmark 12/23
Classified bookmark 12/23
Classifying bookmark 13/23
Classified bookmark 13/23
Classifying bookmark 14/23
Classified bookmark 14/23
Classifying bookmark 15/23
Classified bookmark 15/23
Classifying bookmark 16/23
Classified bookmark 16/23
Classifying bookmark 17/23
Classified bookmark 17/23
Classifying bookmark 18/23
Classified bookmark 18/23
Classifying bookmark 19/23
Classified bookmark 19/23
Classifying bookmark 20/23
Classified bookmark 20/23
Classifying bookmark 21/23
Classified bookmark 21/23
Classifying bookmark 22/23
Classified bookmark 22/23
Classified bookmarks successfully!
Exporting bookmarks...
Exported bookmarks successfully to organized_bookmarks.html!
: I have successfully generated a new taxonomy for your bookmarks! Here's a summary of how they've been organized:

**Root Categories:**
*   **Education**: Stanford Encyclopedia of Philosophy, Google Scholar, Khan Academy, Wolfram Alpha
*   **Google Services**: Google, Gmail
*   **Chess**: Chessable, Chess.com, Lichess
*   **Programming**: GitHub, Pydantic Docs, Hugging Face, Stack Overflow, Ollama, Python 3 Documentation, MDN Web 
Docs
*   **Reference**: Wikipedia
*   **Entertainment**: Reddit, ESPN, YouTube
*   **Shopping and Lifestyle**: Amazon, Allrecipes, NYT Cooking
*   **Other bookmarks**: (Any remaining items)

Your bookmark file has been re-organized using this new taxonomy. The files have also been saved as:
*   `organized_bookmarks.html`
```

**Downloading the Netscape HTML file**
1. Open up /kaggle/working --> Agentic-bookmark-organizer by clicking the triangle expander buttons
![alt text](images/exusage4_exporting1.png)
2. Find **organized_bookmarks.html** under Agentic-bookmark-organizer
- If it's not there, click the **refresh** button next to **Agentic-bookmark-organizer** a few times and wait:
![alt text](images/exusage5_exporting2.png)
3. Hover over **organized_bookmarks.html**, click three dots --> **Download**
![alt text](images/exusage6_exporting3.png)

**Output:**
organized_bookmarks.html
```html
<!DOCTYPE NETSCAPE-Bookmark-file-1>
<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
<TITLE></TITLE>
<H1></H1>
<DL><p>
    <DT><H3>Education</H3>
    <DL><p>
        <DT><H3>Stanford Encyclopedia of Philosophy</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Google Scholar</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Khan Academy</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Wolfram Alpha</H3>
        <DL><p>
        </DL><p>
    </DL><p>
    <DT><H3>Google Services</H3>
    <DL><p>
        <DT><H3>Google</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Gmail</H3>
        <DL><p>
            <DT><A HREF="https://mail.google.com/">Gmail</A>
        </DL><p>
    </DL><p>
    <DT><H3>Chess</H3>
    <DL><p>
        <DT><H3>Chessable</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Chess.com</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Lichess</H3>
        <DL><p>
            <DT><A HREF="https://lichess.org/">Lichess</A>
        </DL><p>
        <DT><A HREF="https://www.chessable.com/">Chessable</A>
    </DL><p>
    <DT><H3>Programming</H3>
    <DL><p>
        <DT><H3>GitHub</H3>
        <DL><p>
            <DT><A HREF="https://github.com/">GitHub</A>
        </DL><p>
        <DT><H3>Pydantic Docs</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Hugging Face</H3>
        <DL><p>
            <DT><A HREF="https://huggingface.co/">Hugging Face</A>
        </DL><p>
        <DT><H3>Stack Overflow</H3>
        <DL><p>
        </DL><p>
        <DT><H3>Ollama</H3>
        <DL><p>
            <DT><A HREF="https://ollama.com/">Ollama</A>
        </DL><p>
        <DT><H3>Python 3 Documentation</H3>
        <DL><p>
            <DT><A HREF="https://docs.python.org/3/">Python 3 Documentation</A>
        </DL><p>
        <DT><H3>MDN Web Docs</H3>
        <DL><p>
        </DL><p>
    </DL><p>
    <DT><H3>Reference</H3>
    <DL><p>
        <DT><H3>Wikipedia</H3>
        <DL><p>
        </DL><p>
        <DT><A HREF="https://scholar.google.com/">Google Scholar</A>
        <DT><A HREF="https://www.wolframalpha.com/">Wolfram Alpha</A>
    </DL><p>
    <DT><H3>Entertainment</H3>
    <DL><p>
        <DT><H3>Reddit</H3>
        <DL><p>
            <DT><A HREF="https://www.reddit.com/">Reddit</A>
        </DL><p>
        <DT><H3>ESPN</H3>
        <DL><p>
        </DL><p>
        <DT><H3>YouTube</H3>
        <DL><p>
            <DT><A HREF="https://www.youtube.com/">YouTube</A>
        </DL><p>
    </DL><p>
    <DT><H3>Shopping and Lifestyle</H3>
    <DL><p>
        <DT><H3>Amazon</H3>
        <DL><p>
            <DT><A HREF="https://www.amazon.com/">Amazon</A>
        </DL><p>
        <DT><H3>Allrecipes</H3>
        <DL><p>
            <DT><A HREF="https://www.allrecipes.com/">Allrecipes</A>
        </DL><p>
        <DT><H3>NYT Cooking</H3>
        <DL><p>
            <DT><A HREF="https://www.nytimes.com/cooking">NYT Cooking</A>
        </DL><p>
    </DL><p>
    <DT><H3>Other bookmarks</H3>
    <DL><p>
        <DT><A HREF="https://www.google.com/">Google</A>
        <DT><A HREF="https://www.khanacademy.org/">Khan Academy</A>
        <DT><A HREF="https://plato.stanford.edu/">Stanford Encyclopedia of Philosophy</A>
        <DT><A HREF="https://www.chess.com/">Chess.com</A>
        <DT><A HREF="https://stackoverflow.com/">Stack Overflow</A>
        <DT><A HREF="https://developer.mozilla.org/">MDN Web Docs</A>
        <DT><A HREF="https://docs.pydantic.dev/">Pydantic Docs</A>
        <DT><A HREF="https://www.espn.com/">ESPN</A>
        <DT><A HREF="https://en.wikipedia.org/">Wikipedia</A>
    </DL><p>
</DL><p>
```

## Demo

You can watch the video [here](https://youtu.be/YhqHG0FZ5cs).

## Roadmap

- [ ] Add cross-browser export compatability
- [ ] Add cross-browser import compatability 
- [ ] Automatically replace bookmarks once approved without needing to generate export file
- [ ] Experiment with shorter/more concise file formats and prompts to save tokens
- [ ] Add follow-up questions for bookmarks placed in an “Other bookmarks” category to clarify classification
- [ ] Incorporate user responses from rejected plans to guide local LLM when drafting a new plan
