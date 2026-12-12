from pathlib import Path
import base64
import re
import streamlit as st
from engine import load_items, select_round, record_answer, score, LEVELS, NOTES, ROUND_SIZE

st.set_page_config(page_title='Rechtschreibinsel', page_icon='🏝️', layout='centered')

@st.cache_data
def get_items():
    return load_items()

ITEMS = get_items()
SVG = Path(__file__).with_name('insel.svg').read_text(encoding='utf-8')

def island(points):
    svg = re.sub(r'<g data-step="(\d+)"', lambda m: m.group(0) + (' style="display:none"' if int(m[1]) > points else ''), SVG)
    encoded = base64.b64encode(svg.encode()).decode()
    st.markdown(f'<img src="data:image/svg+xml;base64,{encoded}" alt="Deine Insel: {points} von {ROUND_SIZE} Bauteilen" style="width:100%;max-height:26vh;object-fit:contain;border-radius:20px;display:block;">', unsafe_allow_html=True)

st.markdown('''<style>
.block-container{max-width:760px;padding-top:1rem;padding-bottom:1rem}
[data-testid="stVerticalBlock"]{gap:.5rem}
[data-testid="stHorizontalBlock"]:has(.st-key-next_control){flex-wrap:nowrap!important}
[data-testid="stHorizontalBlock"]:has(.st-key-next_control)>[data-testid="stColumn"]{min-width:0!important}
@media(max-width:640px){.block-container{padding:.7rem}.stButton button{min-height:2.75rem}[data-testid="stHorizontalBlock"]:has(.st-key-next_control)>[data-testid="stColumn"]:last-child{flex:0 0 90px!important;width:90px!important}}
.stButton button{min-height:3.15rem;font-size:1.15rem;border-radius:12px;font-weight:650}
.stButton button p{font-size:1.15rem} .stProgress>div>div>div>div{background-color:#368878}
[data-testid="stCaptionContainer"]{font-size:.9rem}
</style>''', unsafe_allow_html=True)

s = st.session_state
for key, val in {'stage':'home', 'round':[], 'answers':[], 'idx':0, 'seen':set(), 'pending':[], 'serial':0, 'level':1}.items():
    if key not in s: s[key]=val

def begin(level):
    s.round, s.seen = select_round(ITEMS, level, s.seen, pending=s.pending)
    s.answers, s.idx, s.stage, s.level = [], 0, 'play', level
    s.serial += 1

def choose(option):
    if s.stage != 'play' or len(s.answers) != s.idx: return
    q = s.round[s.idx]
    s.answers.append({**q, 'chosen':option})
    s.pending = record_answer(s.pending, q, option)

def advance():
    if s.stage != 'play' or len(s.answers) != s.idx+1: return
    s.idx += 1
    if s.idx == ROUND_SIZE: s.stage = 'done'

st.title('Rechtschreibinsel')
if s.stage == 'home':
    st.write('Wähle die richtige Schreibweise und baue dir deine eigene Insel. Jede richtige Antwort bringt ein neues Bauteil!')
    island(18)
    st.subheader('Wie möchtest du spielen?')
    for level, desc in [(1,'Entdecker · kurze und häufige Wörter'),(2,'Abenteurer · knifflige Wörter und Rechtschreibregeln'),(3,'Wortprofi · lange Wörter und Satzlücken'),(4,'Wortprofi Plus · besonders knifflige Wörter (bis 7. Klasse)'),(0,'Bunte Mischung · aus allen Stufen')]:
        st.button(desc, key=f'level_{level}', on_click=begin, args=(level,), use_container_width=True, type='primary' if level==1 else 'secondary')
    st.caption(f'{ROUND_SIZE} Aufgaben pro Runde · {len(ITEMS)} Aufgaben · Schweizer Rechtschreibung · ohne Zeitdruck')
elif s.stage == 'play':
    q = s.round[s.idx]
    answered = len(s.answers) > s.idx
    points = score(s.answers)
    st.markdown(f'**Aufgabe {s.idx+1} von {ROUND_SIZE}**  ·  {points} Bauteile gesammelt')
    st.progress(len(s.answers)/ROUND_SIZE)
    island(points)
    st.subheader('Welches Wort ist richtig?')
    if q['sentence']:
        st.markdown(f'### {q["sentence"].replace("___", "________") }')
    left, right = st.columns([3, 1], gap='small', vertical_alignment='center')
    with left:
        for i, option in enumerate(q['options']):
            st.button(option, key=f'answer_{s.serial}_{s.idx}_{i}', on_click=choose, args=(option,), disabled=answered, use_container_width=True)
    with right:
        with st.container(key='next_control'):
            st.button('Fertig →' if s.idx==ROUND_SIZE-1 else 'Weiter →', on_click=advance, key=f'next_{s.serial}_{s.idx}', type='primary', disabled=not answered, use_container_width=True)
    if answered:
        a = s.answers[-1]
        if a['chosen'] == a['correct']:
            st.success(f'Richtig! {a["correct"]} – ein neues Bauteil für deine Insel.')
        else:
            st.info(f'Fast! Richtig ist **{a["correct"]}**. Jetzt kennst du das Wort ein bisschen besser.')
        if q['sentence']:
            st.write(q['sentence'].replace('___', q['correct']))
        with st.expander('Merktipp'):
            st.write(NOTES[q['category']])
    st.caption('Du kannst dir so viel Zeit lassen, wie du möchtest.')
else:
    points = score(s.answers)
    st.subheader('Deine Insel ist fertig für heute!')
    island(points)
    st.markdown(f'### {points} von {ROUND_SIZE} richtig – {points} Bauteile!')
    st.write(f'Alle {ROUND_SIZE} geschafft! ' + ('Du hast die ganze Insel freigeschaltet.' if points==ROUND_SIZE else 'Du hast dein Bestes gegeben. In der nächsten Runde kannst du wieder eine Insel bauen.'))
    if points == ROUND_SIZE: st.balloons()
    wrong = [a for a in s.answers if a['chosen'] != a['correct']]
    if wrong:
        with st.expander(f'Diese {len(wrong)} Wörter übst du in der nächsten Runde noch einmal', expanded=True):
            for a in wrong:
                st.markdown(f'**{a["correct"]}** (gewählt: {a["chosen"]})')
                if a['sentence']: st.caption(a['sentence'].replace('___',a['correct']))
    st.button(f'Neue {ROUND_SIZE} Aufgaben', on_click=begin, args=(s.level,), key='again', type='primary', use_container_width=True)
    st.button('Andere Schwierigkeitsstufe', on_click=lambda: s.update(stage='home'), key='home', use_container_width=True)
