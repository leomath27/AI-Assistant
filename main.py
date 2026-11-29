import os
import threading
from datetime import datetime
import speech_recognition as sr
import pyttsx3 
import webbrowser
import wikipedia
import wolframalpha

from commands import HELP_TEXT, describe_duration, is_activated, parse, strip_activation

engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[0].id)

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(chrome_path))

# The Wolfram|Alpha key comes from the environment, never from source control:
#   export WOLFRAM_APP_ID=...   (Windows: setx WOLFRAM_APP_ID ...)
appId = os.environ.get('WOLFRAM_APP_ID')
wolframClient = wolframalpha.Client(appId) if appId else None

def speak(text, rate=120):
    engine.setProperty('rate', rate)
    engine.say(text)
    engine.runAndWait()

def parseCommand():
    listener = sr.Recognizer()
    print('Listening for a command')
    with sr.Microphone() as source:
        listener.pause_threshold = 2
        input_speech = listener.listen(source)

    try: 
        print('Recognizing speech...')
        query = listener.recognize_google(input_speech, language='en_gb')
        print(f'The input speech was: {query}')
    except Exception as exception:
        print('I did not quite catch that')
        speak('I did not quite catch that')
        print(exception)
        return 'None'
    
    return query

def search_wikipedia(query=''):
    searchResults = wikipedia.search(query)
    if not searchResults:
        print('No Wikipedia result')
        return 'No result received'
    try: 
        wikiPage = wikipedia.page(searchResults[0])
    except wikipedia.DisambiguationError as error:
        wikiPage = wikipedia.page(error.options[0])
    print(wikiPage.title)
    wikiSummary = str(wikiPage.summary)
    return wikiSummary

def listOrDict(var):
    if isinstance(var, list):
        return var[0]['plaintext']
    else:
        return var['plaintext']

def search_wolframAlpha(query=''):
    if wolframClient is None:
        return 'Wolfram Alpha is not configured. Set the WOLFRAM_APP_ID environment variable.'
    response = wolframClient.query(query)
    if response['@success'] == 'false':
        return 'Could not compute'
    
    result = ''
    pod0 = response['pod'][0]
    pod1 = response['pod'][1]

    if ('result' in pod1['@title'].lower()) or (pod1.get('@primary', 'false') == 'true') or ('definition' in pod1['@title'].lower()):
        result = listOrDict(pod1['subpod'])
        return result.split('(')[0]
    else: 
        question = listOrDict(pod0['subpod'])
        return question.split('(')[0]

def start_timer(seconds):
    threading.Timer(seconds, lambda: speak(f'Timer finished: {describe_duration(seconds)}.')).start()


if __name__ == '__main__':
    speak('All systems nominal.')

    while True:
        spoken = parseCommand().lower().split()
        if not is_activated(spoken):
            continue
        cmd = parse(strip_activation(spoken))

        if cmd.name == 'say':
            speak('Greetings, all.' if cmd.arg == 'greetings' else cmd.arg)

        elif cmd.name == 'open':
            speak('Opening...')
            webbrowser.get('chrome').open_new(cmd.arg)

        elif cmd.name == 'wikipedia':
            speak('Querying the universal databank.')
            speak(search_wikipedia(cmd.arg))

        elif cmd.name == 'compute':
            speak('Computing')
            try:
                speak(search_wolframAlpha(cmd.arg))
            except Exception:
                speak('Unable to compute.')

        elif cmd.name == 'log':
            speak('Ready to record your note')
            newNote = parseCommand().lower()
            now = datetime.now().strftime('%Y-%m-%d-%H-%M-%S')
            try:
                with open(f'note_{now}.txt', 'w') as newFile:
                    newFile.write(newNote)
                speak('Note written')
            except Exception as e:
                speak('Failed to write note.')
                print(e)

        elif cmd.name == 'time':
            speak(datetime.now().strftime('It is %I:%M %p.'))

        elif cmd.name == 'date':
            speak(datetime.now().strftime('Today is %A, %B %d.'))

        elif cmd.name == 'timer':
            start_timer(cmd.seconds)
            speak(f'Timer set for {describe_duration(cmd.seconds)}.')

        elif cmd.name == 'help':
            speak(HELP_TEXT)

        elif cmd.name == 'exit':
            speak('Goodbye')
            break

        else:
            speak('I did not understand that command. Say help for the list.')
