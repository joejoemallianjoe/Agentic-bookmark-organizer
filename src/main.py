from ollama import chat
import json
import yaml
import random
from collections import deque
import bookmarks_parser
from transformers import AutoTokenizer
from pydantic import BaseModel, Field
from typing import Literal
from bkmk import Bookmarks
from rich.tree import Tree
from rich import print
from rich.console import Console
import copy
import io
import pprint
from pathlib import Path

# Define the Pydantic final taxonomy model
# Use a forward reference list["Folder"] instead of list[Folder]
# b/c Folder is not yet defined at creation

# Use Field for default values to ensure new empty list created
# Because type is a "soft keyword", we gotta do this weird weird
# workaround with type_ and making an alias
class Folder(BaseModel):
  name: str
  type_: Literal["folder"] = Field(default="folder", alias="type")
  children: list["Folder"] = Field(default_factory=list)

# The bookmarks_parser library outputs top-level folders in a list,
# but the bkmk library expects a single root folder (dict) when converting
# JSON to Netscape HTML. Thus, we enforce the bkmk library format
# to make creating the export file easier.
class RootFolder(Folder):
  name: Literal[""]

class Classification(BaseModel):
  classification: list[str]

# Exceptions

class InvalidFileTypeError(ValueError):
    """Raised when file does not have .html or .htm extension."""

class BookmarkDecodeError(ValueError):
    """Raised when there is a failure decoding Netscape HTML file."""

# Define our tools
# When we define the tools, it's ideal to use type-hinting and docstrings
# for the function header so the agent knows what a function does just
# by reading it off

def organize() -> str:
    """
    Prompts user for bookmark file (Netscape HTML format), creates
    a taxonomy based on what bookmarks are about, gets user approval,
    re-organizes bookmarks using new taxonomy, and then creates an
    export file.
    """

    print("[TOOL]: Upload a Netscape HTML file. Once it finishes uploading, enter the file path here: ")
    file_path = input().strip()

    try:
        bookmark_data = parse_and_validate_bookmarks(file_path)
    except InvalidFileTypeError:
        return "User uploaded a file of the wrong file type; Upload a .html or .htm file."
    except BookmarkDecodeError:
        return "User uploaded malformed/invalid Netscape HTML."
    except FileNotFoundError as e:
        return f"User uploaded file {e.filename} that could not be found: {e}"
    except OSError as e:
        return f"Error while opening file: {e.strerror}"

    try:
        final_taxonomy = generate_final_taxonomy(bookmark_data)
    except json.JSONDecodeError:
        # Log it in the messages as well so there is a log from the original source
        # of what happened so that in the future if I plan to I can add an error-correction feature
        error_message = ("Error decoding final JSON taxonomy. Likely due to truncation from token overflow "
                         f"due to {model} generating too many tokens in final synthesis stage.\n"
                         "Possible Fix: Generate more concise plan in final synthesis stage.")

        messages.append({
           "role": "tool",
           "tool_name": "organize",
           "content": error_message
        })

        return error_message

    rich_representation = create_rich_representation(final_taxonomy)

    print("[TOOL]: Successfully generated final taxonomy.")
    console = Console(record=True, file=io.StringIO())
    console.print(rich_representation)

    tree_string = console.export_text()

    messages.append({
        "role": "tool",
        "tool_name": "organize",
        "content": "Successfully generated final taxonomy.\n" + tree_string
    })
    print("[TOOL]: Type /approve to approve the taxonomy, /reject to reject, and " +
          "/quit to cancel.")

    option = choice(["/approve", "/reject", "/quit"])

    if option == "/approve":
        print("Classifying bookmarks...")
        classified = classify_bookmarks(bookmark_data, final_taxonomy)
        print("Classified bookmarks successfully!")

        print("[TOOL]: Please enter your desired format from the following " + 
              "list: netscape-html, chrome-json, or /quit to quit.")
        export_option = choice(["netscape-html", "chrome-json", "/quit"])

        if export_option == "/quit":
            return "User quit taxonomy generation"

        print("Exporting bookmarks...")
        
        if export_option == "netscape-html":
            output_path = export_netscape_html(classified)
        elif export_option == "chrome-json":
            output_path = export_chrome_json(classified)
        
        print(f"Exported bookmarks successfully to {output_path}!")
        return f"Successfully classified and exported bookmarks to {output_path}."
    elif option == "/reject":
        return "User rejected proposed taxonomy."
    elif option == "/quit":
        return "User quit taxonomy generation."

# If you change the model, change both the model string AND
# the string inside the tokenizer
model = "qwen3.5:4b"
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3.5-4B")
keep_alive = "10m"

# Token budgets
tokens_per_batch = 3000
context_window_size = 8192
planning_response_budget = 2000
final_synthesis_budget = 12000 # Give a generous budget b/c it has hit
                              # this limit in the past when it was 2k

with open("system prompt.txt", "r") as file:
   system_prompt = file.read()

with open("greeting message.txt", "r") as file:
    greeting_message = f"[{model}]: " + file.read()

with open("chunk prompt.txt", "r") as file:
  chunk_prompt = file.read()

with open("final planning prompt.txt", "r") as file:
  final_taxonomy_prompt = file.read()

with open("stateless loop prompt.txt", "r") as file:
  stateless_loop_prompt = file.read()

messages = [
    {
        "role": "system",
        "content": system_prompt
    },
    {
        "role": "assistant",
        "content": greeting_message
    }
]

# Define a tools dictionary that's later used to check if the tool an LLM
# is calling actually exists because we cannot blindly trust that an LLM will
# call something that exists

available_functions = {
    "organize": organize
}

# At the same time, define a list of tools to pass in for each message for ollama
tools = [organize]

# General functions

def choice(options: list) -> str:
    while True:
        option = input("[User]: ").lower()

        if option not in options:
            print("Please enter any of the following commands: " + ", ".join(options))
        else:
            break

    return option

def flatten_bookmarks(bookmark_data, include_type=True, include_folders=True,
                      include_bookmark_names=True):
    stack = deque()
    flattened_list = []

    # Append the top-level folders from bookmarks_parser.parse
    for node in reversed(bookmark_data):
        stack.append((node, ""))

    while stack:
        node, parent_directory = stack.pop()

        current_directory = f'{parent_directory}/{node["title"]}'
        object_dict = {"directory": current_directory}

        # Due to weird browser-specific quirks, not all folders have "type": "folder",
        # so having the key "children" is a sufficient proxy
        if node.get("children") is not None:
            if include_type:
                object_dict["type"] = "folder"

            for child in reversed(node["children"]):
                stack.append((child, current_directory))

            if not include_folders:
                continue
        elif node.get("type") == "bookmark":
            if include_type:
                object_dict["type"] = "bookmark"

            if include_bookmark_names:
                object_dict["name"] = node["title"]

            object_dict["url"] = node["url"]

        flattened_list.append(object_dict)

    return flattened_list

def classify_bookmarks(bookmark_data, py_final_taxonomy):
  def locate_folder(dir_data: dict, name: str) -> dict:
    if dir_data.get("children") is None:
        return None

    for file_object in dir_data["children"]:
      if (file_object.get("children") is not None and
          file_object.get("name") == name):
         return file_object

    return None

  def find_directory(final_taxonomy_obj, directory_strings: list):
    if not directory_strings:
      return None

    target_dir = final_taxonomy_obj

    for folder in directory_strings:
      target_dir = locate_folder(target_dir, folder)

      if target_dir is None:
        raise ValueError("Invalid list of folder strings")

    return target_dir

  bookmarks = flatten_bookmarks(bookmark_data, include_folders=False,
                                include_bookmark_names=True)

  # Make a copy of the taxonomy b/c it's passed by reference
  # and we don't want to accidentally modify the original

  py_final_taxonomy = copy.deepcopy(py_final_taxonomy)
  taxonomy_str = yaml.dump(py_final_taxonomy, sort_keys=False)

  for i, bookmark in enumerate(bookmarks):
    print(f"Classifying bookmark {i}/{len(bookmarks)}")
    bookmark_yaml = yaml.dump(bookmark)
    prompt = bookmark_yaml + "\n\n" + stateless_loop_prompt + "\n\n" + taxonomy_str

    response = chat(
        model=model,
        messages=messages[0:1] + [{
            "role": "user",
            "content": prompt
        }],
        tools=None,
        format=Classification.model_json_schema(),
        think=False,
        keep_alive=keep_alive
    )

    classification = json.loads(response.message.content)["classification"]

    try:
      target_dir = find_directory(py_final_taxonomy, classification)
    except ValueError:
      target_dir = None

    # If we can't find a valid directory, fall back to "Other bookmarks"
    # so the bookmark doesn't get left out but doesn't stall the loop

    if target_dir is None:
      target_dir = locate_folder(py_final_taxonomy, "Other bookmarks")

    del bookmark["directory"]
    target_dir["children"].append(bookmark)

    print(f"Classified bookmark {i}/{len(bookmarks)}")

  return py_final_taxonomy

def export_chrome_json(classified_taxonomy, output_path="organized_bookmarks.json"):
    data = copy.deepcopy(classified_taxonomy)

    chrome_json_bookmarks = Bookmarks.new()
    chrome_json_bookmarks.fill_special()

    special_folders = {
        child.name: child
        for child in chrome_json_bookmarks.root.children
    }

    bookmarks = Bookmarks.read(
        io.StringIO(json.dumps(data)),
        "bkmk-json"
    )

    root_folders = {
        child.name: child
        for child in bookmarks.root.children
    }

    special_folders["Other Bookmarks"].children = root_folders["Other bookmarks"].children
    del root_folders["Other bookmarks"]
    special_folders["Bookmarks Toolbar"].children.extend(root_folders.values())
    
    # Call these methods AFTER moving to avoid needing a second call because
    # these methods are heavily dependent on the position of the nodes, which
    # changes after moving folders
    
    chrome_json_bookmarks.fill_ids()
    chrome_json_bookmarks.fill_timestamps()
    
    with open(output_path, "w", encoding="utf-8") as f:
        chrome_json_bookmarks.write(f, "chrome-json")

    return output_path

def export_netscape_html(classified_taxonomy, output_path="organized_bookmarks.html"):
    data = copy.deepcopy(classified_taxonomy)

    bookmarks = Bookmarks.new()
    bookmarks.root = Bookmarks.read(
        io.StringIO(json.dumps(data)),
        "bkmk-json"
    ).root

    with open(output_path, "w", encoding="utf-8") as f:
        bookmarks.write(f, "netscape-html")

    return output_path

def create_rich_representation(data):
  tree = Tree("Root")
  to_visit = [(data, tree)]

  while to_visit:
    node_data, rich_object = to_visit[0]
      
    children = [(child, rich_object.add(child["name"]))
                for child in node_data["children"]]
    to_visit.extend(children)
    to_visit.pop(0)

  return tree

def call_tools(tool_calls):
    for call in tool_calls:
        func = available_functions.get(call.function.name)

        messages.append({
            "role": "assistant",
            "content": f"Called {call.function.name} tool. Args:\n" +
                       "\n".join(f"{key}={value}" for key, value in call.function.arguments.items())
        })

        if func is not None:
            result = func(**call.function.arguments)
        else:
            result = f"No tool with the name '{call.function.name}' was found."

        messages.append({
            "role": "tool",
            "tool_name": call.function.name,
            "content": str(result)
        })

def parse_and_validate_bookmarks(file_path):    
    with open(file_path, "r") as file:
        file_extension = Path(file_path).suffix.lower()

        if file_extension not in {".html", ".htm"}:
            raise InvalidFileTypeError(f"Expected an HTML file, got: {file_path}")
        
        first_line = file.readline().strip()

        if first_line != "<!DOCTYPE NETSCAPE-Bookmark-file-1>":
            raise BookmarkDecodeError("Could not find Netscape HTML header. " +
                                      "Check if file is valid Netscape HTML.")
    try:
        return bookmarks_parser.parse(file_path)
    # Why catch Exception? bookmarks_parser doesn't have a dedicated exception for a malformed
    # file, which means it could throw any number of unpredictable exceptions. We'll isolate this
    # broad except Exception code specifically to processing data only.
    except Exception as e:
        raise BookmarkDecodeError("Error while decoding Netscape HTML. " +
                                  "Check if file is valid Netscape HTML.") from e

def generate_final_taxonomy(validated_bookmark_python, tokens_per_batch=tokens_per_batch):
    def compute_token_count(obj):
        yaml_vers = yaml.dump(obj, sort_keys=False)
        return len(tokenizer.encode(yaml_vers))

    # The original idea: Take raw Netscape bookmark data, strip out irrelevant metadata,
    # and then convert to a clean YAML format to feed into the LLM so its context window
    # doesn't get flooded.
    # The problem: Doing this still leaves 15k-20k tokens left for my actual bookmarks
    # file with 100+ bookmarks (far past 4k token window).

    # Thus, we need a chunking approach. Chunk the bookmarks up and create a taxonomy
    # for each chunk separately. Finally, synthesize all chunk taxonomies together.

    flattened_list = flatten_bookmarks(validated_bookmark_python, include_type=False,
                                       include_bookmark_names=False)

    print("Chunked bookmark data")
    
    chunks = []
    i = 1

    while len(flattened_list) > 0:
        batch = []
        current_total_tokens = 0

        while len(flattened_list) > 0:
            index = random.randrange(len(flattened_list))
            sample_token_count = compute_token_count(flattened_list[index])

            # Edge case if a bookmark object is somehow bigger than the total batch budget
            if sample_token_count > tokens_per_batch:
                print("Warning: Bookmark folder/object exceeded max token budget per batch. " +
                      "Skipped bookmark folder/object.")
                flattened_list.pop(index)

                continue
            elif current_total_tokens + sample_token_count > tokens_per_batch:
                break
            else:
                batch.append(flattened_list[index])
                flattened_list.pop(index)
                current_total_tokens += sample_token_count

        print(f"Processing chunk {i}...")
        prompt = yaml.dump(batch, sort_keys=False) + "\n\n" + chunk_prompt

        # Disable tools so it doesn't get into an infinite tool-calling loop
        chunk_taxonomy = chat(
            model=model,
            messages=messages[0:1] + [{
                "role": "user",
                "content": prompt
            }],
            tools=None,
            options={
                "num_ctx": context_window_size,
                "num_predict": planning_response_budget
            },
            think=False,
            keep_alive=keep_alive
        )

        chunks.append(chunk_taxonomy.message.content)
        print(f"Processed chunk {i}")

        i += 1

    # Compute number of tokens to dynamically adjust context window size
    # at the end. This is needed to prevent truncation bugs and especially
    # b/c the number of bookmarks is variable and thinking is enabled.
    
    synthesis_data = "\n======\n".join(chunks)
    data_token_count = len(tokenizer.encode(synthesis_data))
    prompt_token_count = len(tokenizer.encode(final_taxonomy_prompt))
    final_context_size = data_token_count + prompt_token_count + final_synthesis_budget

    print("Synthesizing final taxonomy")
    final_taxonomy = chat(
        model=model,
        messages=messages[0:1] + [{
            "role": "user",
            "content": synthesis_data + "\n---------\n" + final_taxonomy_prompt
        }],
        tools=None,
        options={
            "num_ctx": final_context_size
        },
        format=RootFolder.model_json_schema(by_alias=True),
        think=True,
        keep_alive=keep_alive
    )

    # Sometimes the local LLM might ultimately run into an infinite
    # self-correction loop and then run out of tokens because thinking is
    # enabled. This is to log what happened in case that does happen
    # and then to pass the error up.

    try:
      py_final_taxonomy = json.loads(final_taxonomy.message.content)
      py_final_taxonomy["children"].append({
          "name": "Other bookmarks",
          "type": "folder",
          "children": []
      })

      return py_final_taxonomy
    except json.JSONDecodeError as e:
      print("Ran into error trying to synthesize final taxonomy.")
      print("Creating log files.")
      with open("output.txt", "w", encoding="utf-8") as f:
        f.write(final_taxonomy.message.content)

      with open("error_info.txt", "w", encoding="utf-8") as f:
        f.write(f"Error: {e.msg} at line {e.lineno}, column {e.colno}\n")

        start = max(0, e.pos - 20)
        end = min(len(final_taxonomy.message.content), e.pos + 20)

        f.write(f"Prompt tokens: {final_taxonomy.prompt_eval_count}\n")
        f.write(f"Generated tokens: {final_taxonomy.eval_count}\n")
        f.write(f"Total prompt + generated tokens: ")
        f.write(f"{final_taxonomy.prompt_eval_count + final_taxonomy.eval_count}\n")
        f.write(f"Context: ...{final_taxonomy.message.content[start:end]}...\n")
        f.write(" " * (e.pos - start + 12) + "^" + "\n\n")
        f.write(f"Final context size: {final_context_size}\n")
        f.write(final_taxonomy.message.thinking + "\n")
        f.write(final_taxonomy.done_reason)

        raise # Pass the error up

def message(message: str = None, tools=tools, think:bool = False, messages=messages,
            options=None, format=None, keep_alive=keep_alive) -> str:
    if message is not None:
        messages.append({
            "role": "user",
            "content": message
        })

    while True:
        params = {
            "model": model,
            "messages": messages,
            "tools": tools,
            "think": think,
            "format": format,
            "keep_alive": keep_alive
        }

        if options:
            params["options"] = options

        response = chat(**params)

        if not response.message.tool_calls:
            return response

        call_tools(response.message.tool_calls)

def load_llm():
    print(f"Warming up {model}...")
    chat(
        model=model,
        messages=[{
            "role": "user",
            "content": ""
        }],
        keep_alive=keep_alive,
        think=False
    )
    print(f"Warmed up {model}!")

def cli_loop():
    print("Chat started! Type /quit to exit.")
    print(greeting_message)

    while True:
        user_input = input("[User]: ").strip()

        if user_input.lower() == "/quit":
            print("Goodbye!")
            break

        if not user_input:
            continue

        response = message(user_input)
        print(f"[{model}]: {response.message.content}\n")

def main():
    load_llm()
    cli_loop()

main()