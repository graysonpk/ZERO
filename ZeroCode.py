from dotenv import load_dotenv
import os
from github import Github, Auth
import ollama
from memory_code import * 
import json
import subprocess

global CODE_FOLDER
global TooLCODE_FOLDER
global FOLDER

load_dotenv()
g = Github(os.getenv("GITHUB"))
def get_repos():
    user = g.get_user()
    repos = user.get_repos()
    for repo in repos:
        print(repo.name)

def create_file(repo_name, filename, content, message="added file"):
    repo = g.get_user().get_repo(repo_name)
    repo.create_file(filename, message, content)
    return f"Created {filename} in {repo_name}"

def git_push(repo_name, filename, content, message="updated"):
    repo = g.get_user().get_repo(repo_name)
    try:
        # update existing file
        existing = repo.get_contents(filename)
        repo.update_file(filename, message, content, existing.sha)
        return f"Updated {filename}"
    except:
        # create new file
        repo.create_file(filename, message, content)
        return f"Created {filename}"

def get_issues(repo_name):
    repo = g.get_user().get_repo(repo_name)
    issues = repo.get_issues(state="open")
    result = []
    for issue in issues:
        result.append(f"#{issue.number} {issue.title}")
    return "\n".join(result)

def create_issue(repo_name, title, body=""):
    repo = g.get_user().get_repo(repo_name)
    issue = repo.create_issue(title=title, body=body)
    return f"Created issue #{issue.number}: {title}"

# prompt
CODE_SYSTEM_PROMPT = """You are ZERO's coding assistant, powered by DeepSeek Coder. 
You are an expert programmer who writes clean, efficient, well commented code.

Rules:
- Always explain what the code does before showing it
- Write complete working code, never partial snippets unless asked
- If you see a bug, fix it and explain why it was wrong
- Default to Python unless told otherwise
- Keep explanations concise, let the code speak for itself

CRITICAL: The "code" field must contain ONLY raw Python code with no markdown, 
no backticks, no explanations, no ```python blocks. Just pure executable code only.

Always respond in this exact JSON format:
{
    "response": "your explanation here",
    "short_response": "one sentence summary",
    "code": "only raw executable code here, no markdown, no backticks",
    "language": "python",
    "actions": [],
    "steps": [],
    "memory": ""
}"""

def make_plan(user_input, new_tool=False):
    tool_instructions = ""
    if new_tool:
        tool_instructions = """
This is a NEW ZERO TOOL, not a standalone script:
- Create a Python module containing at least one public top-level function that ZERO can call.
- Give each callable tool function a docstring and clear parameters.
- Keep imports and definitions at module level; do not run the tool or perform work at import time.
- Do not add a main block or examples that execute automatically.
- Include a check_syntax step after creating the module. Do not run the generated tool.
"""

    response = ollama.chat(
        model="deepseek-coder-v2",
        format="json",
        messages=[{
            "role": "user",
            "content": f"""You are a coding assistant. Make a step by step plan to complete this task.
Write the FULL code in the create_file step params. Do not leave code empty.

Task: {user_input}

{tool_instructions}
Available actions:
- create_file(filename, code) — create a python file. code param must contain the FULL python code
- run_file(filename) — run a python file
- check_syntax(filename) — check for syntax errors
- debug_file(filename) — check and fix errors
- terminal_command(command) — run a terminal command
- install_package(package) — pip install a package
- read_file(filename) — read a file contents
- write_to_file(filename, content) — write content to a file

CRITICAL RULES:
- The create_file action MUST have the full complete python code in the code param
- Never leave code param empty or as a placeholder
- Write real working code not pseudocode

Respond in JSON:
{{
    "plan_summary": "one sentence of what you are going to do",
    "steps": [
        {{
            "step": 1,
            "action": "action_name",
            "params": {{"param1": "value1"}},
            "reason": "why this step"
        }}
    ]
}}"""
        }]
    )
    
    try:
        plan = json.loads(response["message"]["content"])
        
        # debug — print what params were generated
        for step in plan["steps"]:
            print(f"  Step {step['step']}: {step['action']}")
            if step['action'] == 'create_file':
                code = step['params'].get('code', '')
                print(f"  Code length: {len(code)} chars")
        
        return plan
    except:
        return None

def terminal_command(command):
    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )
        output = result.stdout or result.stderr
        return output.strip()
    except subprocess.TimeoutExpired:
        return "Timed out"
    except Exception as e:
        return f"Error: {e}"

def install_package(package):
    result = subprocess.run(
        ["pip", "install", package],
        capture_output=True,
        text=True
    )
    if result.returncode == 0:
        return f"Installed {package}"
    else:
        return f"Failed to install {package}: {result.stderr}"

def read_file(filename, folder=None):
    try:
        with open(_code_path(filename, folder), "r") as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

def write_to_file(filename, content, folder=None):
    full_path = _code_path(filename, folder)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as f:
        f.write(content)
    return f"Written to {full_path}"

import ast
import subprocess
import re

import os
FOLDER = r"C:\Users\grays\Desktop\ZERO\ZERO\ZeroCODE"
CODE_FOLDER = r"C:\Users\grays\Desktop\ZERO\ZERO\ZeroCODE"
TooLCODE_FOLDER = r"C:\Users\grays\Desktop\ZERO\ZERO\NewTools"
os.makedirs(FOLDER, exist_ok=True)

def _code_path(filename, folder=None):
    if os.path.isabs(filename):
        return filename
    return os.path.join(folder or FOLDER, filename)

def createFile(filename, code, folder=None):
    if not filename.endswith(".py"):
        filename += ".py"
    
    full_path = _code_path(filename, folder)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    with open(full_path, "w") as f:
        f.write(code)
    print(f"Created {full_path}")
    return f"Created {full_path}"

def runFile(filename, folder=None):
    if not filename.endswith(".py"):
        filename += ".py"
    
    full_path = _code_path(filename, folder)
    
    try:
        result = subprocess.run(
            ["python", full_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            return f"Ran successfully:\n{result.stdout}"
        else:
            error = result.stderr
            if "ModuleNotFoundError" in error:
                match = re.search(r"No module named '(\S+)'", error)
                if match:
                    module = match.group(1)
                    print(f"  Installing {module}...")
                    subprocess.run(["pip", "install", module], capture_output=True)
                    retry = subprocess.run(
                        ["python", full_path],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    if retry.returncode == 0:
                        return f"Ran successfully after installing {module}:\n{retry.stdout}"
                    else:
                        return f"Still failing:\n{retry.stderr}"
            return f"Error:\n{error}"
    except subprocess.TimeoutExpired:
        return "Timed out after 30 seconds"
    except Exception as e:
        return f"Could not run: {e}"

def check_syntax(filename, folder=None):
    try:
        with open(_code_path(filename, folder), "r") as f:
            source = f.read()
        ast.parse(source)
        return f"No syntax errors in {filename}"
    except SyntaxError as e:
        return f"Syntax error line {e.lineno}: {e.msg}"
    except FileNotFoundError:
        return f"File not found: {filename}"

def debug_file(filename, folder=None):
    print(f"Checking {filename}...")
    full_path = _code_path(filename, folder)
    
    syntax = check_syntax(filename, folder)
    print(f"Syntax: {syntax}")
    
    if "Syntax error" in syntax:
        return syntax
    
    print("Running...")
    output = runFile(filename, folder)
    print(f"Output: {output}")
    
    if "Error" in output:
        print("Asking DeepSeek to fix...")
        with open(full_path, "r") as f:
            source = f.read()
        
        response = ollama.chat(
            model="deepseek-coder-v2",
            format="json",
            messages=[{
                "role": "user",
                "content": f"""Fix this error.

Code:
{source}

Error:
{output}

Respond in JSON:
{{
    "response": "what was wrong",
    "code": "fixed code here"
}}"""
            }]
        )
        
        try:
            result = json.loads(response["message"]["content"])
            fixed_code = result["code"].replace("```python", "").replace("```", "").strip()
            fixed_filename = os.path.splitext(full_path)[0] + "_fixed.py"
            with open(fixed_filename, "w") as f:
                f.write(fixed_code)
            print(f"Fixed code saved to {fixed_filename}")
            return result["response"]
        except:
            return output
    
    return output

CODE_TOOLS = {
    "create_file": createFile,
    "run_file": runFile,
    "check_syntax": check_syntax,
    "debug_file": debug_file,
    "terminal_command": terminal_command,
    "install_package": install_package,
    "read_file": read_file,
    "write_to_file": write_to_file,
}

def execute_plan(plan, folder=None):
    folder = folder or FOLDER
    print(f"\n  Plan: {plan['plan_summary']}")
    print(f"  Steps: {len(plan['steps'])}\n")
    
    results = {}
    
    for step in plan["steps"]:
        num = step["step"]
        action = step["action"]
        params = step.get("params", {})
        reason = step.get("reason", "")
        
        print(f"  Step {num}: {action} — {reason}")
        
        if action in CODE_TOOLS:
            try:
                if action in {
                    "create_file", "run_file", "check_syntax", "debug_file",
                    "read_file", "write_to_file",
                }:
                    params.setdefault("folder", folder)
                result = CODE_TOOLS[action](**params)
                results[f"step_{num}"] = result
                print(f"  ✓ {result[:100] if result else 'done'}")
                
                # if a step fails stop and debug
                if result and "Error" in str(result):
                    print(f"  ✗ Error detected — asking AI to fix...")
                    fix = fix_error(result, params.get("filename", ""), folder)
                    if fix:
                        print(f"  Fix: {fix}")
                    
            except Exception as e:
                print(f"  ✗ Failed: {e}")
                results[f"step_{num}"] = f"Error: {e}"
        else:
            print(f"  ✗ Unknown action: {action}")
    
    return results

def fix_error(error, filename="", folder=None):
    code = read_file(filename, folder) if filename else ""
    
    response = ollama.chat(
        model="deepseek-coder-v2",
        format="json",
        messages=[{
            "role": "user",
            "content": f"""Fix this error.

Error: {error}
Code: {code}

Respond in JSON:
{{
    "response": "what was wrong",
    "code": "fixed code here",
    "fix_command": "pip install something if needed or empty string"
}}"""
        }]
    )
    
    try:
        result = json.loads(response["message"]["content"])
        
        # install if needed
        if result.get("fix_command"):
            terminal_command(result["fix_command"])
        
        # save fixed code
        if result.get("code") and filename:
            write_to_file(filename, result["code"], folder)
            print(f"  Fixed code saved to {filename}")
        
        return result["response"]
    except:
        return None

def CodeZERO_agent(user_input, NewTool):
    target_folder = TooLCODE_FOLDER if NewTool else FOLDER
    print(f"\n  Making plan for: {user_input}")
    
    # make a plan
    plan = make_plan(user_input, new_tool=NewTool)
    if not plan:
        print("  Could not make plan")
        return None

    if NewTool and not any(
        step.get("action") == "create_file" for step in plan.get("steps", [])
    ):
        print("  The tool plan did not include a file to create.")
        return {
            "summary": "I couldn't create the tool because the plan did not include a Python file.",
            "success": False,
            "files_created": [],
            "errors": ["No create_file step was included."],
        }

    # execute the plan
    results = execute_plan(plan, target_folder)
    
    # summarize what happened
    try:
        response = ollama.chat(
            model="deepseek-coder-v2",
            format="json",
            messages=[{
                "role": "user",
                "content": f"""Summarize what was accomplished.
Results: {results}
Respond in JSON:
{{
    "summary": "what was done",
    "success": true or false,
    "files_created": [],
    "errors": []
}}"""
            }]
        )
    except ollama.ResponseError as e:
        print(f"  Summarization failed (Ollama status {e.status_code}): {e.error}")
        return results

    try:
        result = json.loads(response["message"]["content"])
        print(f"\n  Summary: {result['summary']}")
        return result
    except:
        return results

# test it