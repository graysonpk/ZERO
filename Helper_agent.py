# create an agent that can be used to spilt up tasks and try to communicate with other sub agents
import subprocess
import ollama
import json
# tools:
# -termal
def run_terminal_command(command):
    try:
        # Run the command and capture both output and errors
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True, 
            check=True
        )
        
        # Return the clean terminal response
        return result.stdout
        
    except subprocess.CalledProcessError as e:
        # Return the error message if the command fails
        return f"Error executing command: {e.stderr}"


# -open/read/write/edit/run files
# - communicate with other agents?

AGENT_PROMPT = """

    you are a helper agent, you are use to complete a subtask. you must listen to these prompt every time and never stray.
    tools: 
        run_termial_command(command)
        create_file(file_path)
        writeToFile(file_path,text)

"""


def askAgent(text):
    # set up short term memory
 
    #load memory
    with open("helperAgent_shortTerm.json", "r") as file:
        memory_loaded = json.load(file)
        
    response = ollama.generate(
        model='llama3.2', 
        prompt= text + "memory:" +memory_loaded
    )
    memory =  "prompt: " + text + "  ||| agent reponse: " + response['response'] 
    with open("helperAgent_shortTerm.json", "w") as file:
            json.dump(memory ,file, indent=4)
    return response['response']


output = askAgent('')
print(output)
print(run_terminal_command(output))


# while true
# KEEP ASKING AI with memory and termail output 
#once task is done, then if Ai outputs "-/" or somtuing then the loop breaks
