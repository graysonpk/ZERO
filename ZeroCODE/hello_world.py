import random

languages = ['en', 'es', 'fr']

greetings = {
    'en': 'Hello',
    'es': 'Hola',
    'fr': 'Bonjour'
}

random_language = random.choice(languages)
print(greetings[random_language])
