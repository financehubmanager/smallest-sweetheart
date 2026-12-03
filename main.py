import json, os, re

FIND = re.findall
ENV = os.environ.get
# Mounts are named in MAKEFUN_*_DIR (process driver: host dirs, not /input).
IND = ENV('MAKEFUN_INPUT_DIR') or '/input'
OUTD = ENV('MAKEFUN_OUTPUT_DIR') or '/output'
MOOD = {'happy': 'yay', 'sad': 'sorry', 'tired': 'rest', 'anxious': 'breathe',
        'angry': 'vent', 'excited': 'thrilling', 'lonely': 'company', 'bored': 'game'}


def words(text):
    return FIND(r'\w+', text)


def names(text):
    return [w for w in words(text) if w != 'I' and w[0].isupper()]


case = sorted(f for f in os.listdir(IND) if f.endswith('.in'))[0]
data = json.load(open(IND + '/' + case))
name, mood, history, message = data['name'], data['mood'], data['history'], data['message']
msg_words = set(w.lower() for w in words(message) if len(w) >= 3)

# Names of user lines the message brings up, in order of first appearance.
recalled, seen = [], set()
for line in history:
    if line[:6] == 'user: ':
        text = line[6:]
        if any(w.lower() in msg_words for w in words(text)):
            for item in names(text):
                if item not in seen:
                    seen.add(item)
                    recalled.append(item)

reply = name + ', ' + MOOD[mood] + '!'
if recalled:
    reply += ' I remember ' + ', '.join(recalled) + '.'
else:
    reply += " I'm here for you."

# Rule 8: never repeat the companion's previous reply word for word.
previous = [line[11:] for line in history if line[:11] == 'companion: ']
if previous and [w.lower() for w in words(reply)] == [w.lower() for w in words(previous[-1])]:
    reply += ' again'

remember = [' '.join(names(message))] if names(message) else []
os.makedirs(OUTD, exist_ok=True)
open(OUTD + '/' + case[:-3] + '.out', 'w').write(
    json.dumps({'reply': reply, 'remember': remember}) + '\n')
