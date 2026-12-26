import ollama

# The model name format uses 'hf.co/' followed by the Hugging Face author and repo
# (Note: If the repo has multiple quantization files, you can append a tag like ':Q4_K_M')
model_name = "hf.co/shib79/gemma-4-12b-constraintkit-GGUF"

print(f"Initializing and loading model: {model_name}...")

# This will automatically fetch, register, and open/run the model
response = ollama.chat(
    model=model_name,
    messages=[
        {"role": "user", "content": "Hello! Introduce yourself."}
    ]
)

print("\nResponse from model:")
print(response['message']['content'])