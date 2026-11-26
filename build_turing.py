"""Builds app/content/turing-1950.json from paper.pdf (text) + questions below.
Run: python -I build_turing.py  (needs pdftotext in PATH)
"""
import json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "01 - Turing 1950 - Computing Machinery and Intelligence" / "paper.pdf"
OUT = Path(__file__).resolve().parent / "content" / "turing-1950.json"

FIXES = [
    ("apart front the", "apart from the"),
    ("dangerous, If", "dangerous. If"),
    ("'imitation game.\"", "\"imitation game.\""),
    ("hearing -their", "hearing their"),
    ("A : Count", "A: Count"),
    ("possibility than an", "possibility that an"),
    ("in his bead", "in his head"),
    ("the)e operation", "the operation"),
]


def pdf_lines(page):
    txt = subprocess.run(["pdftotext", "-enc", "UTF-8", "-f", str(page), "-l", str(page), str(PDF), "-"],
                         capture_output=True, check=True).stdout.decode("utf-8")
    for a, b in FIXES:
        txt = txt.replace(a, b)
    txt = txt.replace("“", '"').replace("”", '"').replace("’", "'")
    return [l.strip() for l in txt.replace("\f", "").splitlines() if l.strip()]


def paras(lines):
    out = []
    for l in lines:
        if re.match(r"^\d+\. [A-Z]", l) and len(l) < 60:
            out.append({"h": l})
        else:
            out.append({"p": l})
    return out


p1, p2, p3 = pdf_lines(1), pdf_lines(2), pdf_lines(3)
p1 = [l for l in p1 if not l.startswith("A. M. Turing (1950)") and l != "COMPUTING MACHINERY AND INTELLIGENCE" and l != "By A. M. Turing"]
p2[-1] = p2[-1] + " " + p3[0]
p3 = p3[1:]

TF = "tfng"; YN = "ynng"

PAGES = [
    {
        "n": 1, "title": "The Imitation Game", "minutes": 20,
        "note": "From the start of the paper to \"...Can machines think?\"",
        "text": paras(p1),
        "groups": [
            {"title": "Questions 1–6", "kind": TF,
             "instructions": "Do the following statements agree with the information in the passage? Choose TRUE, FALSE or NOT GIVEN.",
             "questions": [
                 {"q": "Turing regards the everyday use of words as a safe basis for defining \"machine\" and \"think\".", "a": "FALSE",
                  "ev": ["but this attitude is dangerous", "But this is absurd"],
                  "ex": "Фраза «might be framed so as to reflect... the normal use» только вводит идею, а затем Тьюринг её отвергает: dangerous, absurd. Читай мысль до конца и ищи but, however, instead."},
                 {"q": "During the game, the interrogator is physically separated from both other players.", "a": "TRUE",
                  "ev": ["The interrogator stays in a room apart from the other two"],
                  "ex": "«stays in a room apart from the other two» = находится отдельно от обоих."},
                 {"q": "The role of interrogator must be taken by a man.", "a": "FALSE",
                  "ev": ["who may be of either sex"],
                  "ex": "«may be of either sex» = может быть любого пола. Это противоречит «must be a man»."},
                 {"q": "Turing had already tried out the game using a teleprinter.", "a": "NOT GIVEN",
                  "ev": ["The ideal arrangement is to have a teleprinter"],
                  "ex": "Телетайп назван «идеальным вариантом», но о проведённых опытах ничего не сказано."},
                 {"q": "The aims of player A and player B are in conflict.", "a": "TRUE",
                  "ev": ["try and cause C to make the wrong identification", "The object of the game for the third player (B) is to help the interrogator"],
                  "ex": "A хочет, чтобы C ошибся, а B хочет помочь C. Цели противоположны. Ответ складывается из двух мест абзаца; object здесь значит «цель»."},
                 {"q": "In the version with a man and a woman, the interrogator is usually correct.", "a": "NOT GIVEN",
                  "ev": ["Will the interrogator decide wrongly as often"],
                  "ex": "Тьюринг только спрашивает, будет ли C ошибаться так же часто. Как часто он ошибается на самом деле, не сказано."},
             ]},
            {"title": "Questions 7–10", "kind": "gap", "limit": 1,
             "instructions": "Complete the summary. Choose ONE WORD ONLY from the passage for each answer.",
             "questions": [
                 {"q": "To ensure that a player's ______ does not assist the interrogator, replies should be given in writing", "a": "voice", "alt": ["voices"],
                  "ev": ["In order that tones of voice may not help the interrogator"], "ex": "tones of voice → «voice»."},
                 {"q": "...and, preferably, be ______.", "a": "typewritten",
                  "ev": ["or better still, typewritten"], "ex": "better still = preferably."},
                 {"q": "Ideally, a ______ would link the two rooms.", "a": "teleprinter",
                  "ev": ["The ideal arrangement is to have a teleprinter communicating between the two rooms"], "ex": "ideal arrangement = ideally."},
                 {"q": "Another possibility is for an ______ to repeat what each side says.", "a": "intermediary",
                  "ev": ["repeated by an intermediary"], "ex": "Alternatively = another possibility. Артикль «an» подсказывает, что слово начинается с гласной."},
             ]},
            {"title": "Questions 11–12", "kind": "mcq",
             "instructions": "Choose the correct letter, A, B, C or D.",
             "questions": [
                 {"q": "Why does Turing mention a Gallup poll?", "a": "C",
                  "opts": ["to recommend a way of collecting data", "to report what the public believes about machines",
                           "to show that a certain approach leads to an unreasonable result", "to compare two kinds of statistical survey"],
                  "ev": ["But this is absurd"], "ex": "absurd = unreasonable result. Для D нужны два вида опросов, а упомянут один."},
                 {"q": "What does Turing say about statements such as \"I am the woman\"?", "a": "B",
                  "opts": ["They are against the rules of the game.", "They are ineffective because A can say similar things.",
                           "They are the best strategy available to B.", "They are likely to confuse B."],
                  "ev": ["but it will avail nothing as the man can make similar remarks"],
                  "ex": "avail nothing = ничего не даст. Лучшая стратегия для B — truthful answers, а такие фразы она лишь can add."},
             ]},
            {"title": "Question 13", "kind": "short", "limit": 1,
             "instructions": "Choose ONE WORD ONLY from the passage.",
             "questions": [
                 {"q": "What physical feature is the subject of the example question put to X?", "a": "hair",
                  "ev": ["the length of his or her hair"], "ex": "«the length of his or her hair»."},
             ]},
        ],
    },
    {
        "n": 2, "title": "Critique of the New Problem", "minutes": 20,
        "note": "Section 2, up to \"...troubled by this objection.\"",
        "text": paras(p2),
        "groups": [
            {"title": "Questions 1–6", "kind": YN,
             "instructions": "Do the following statements agree with the views of the writer? Choose YES, NO or NOT GIVEN.",
             "questions": [
                 {"q": "The new problem separates a person's physical abilities from their intellectual ones.", "a": "YES",
                  "ev": ["drawing a fairly sharp line between the physical and the intellectual capacities of a man"], "ex": "draw a sharp line between = чётко разделять."},
                 {"q": "It is certain that a material identical to human skin will be produced.", "a": "NO",
                  "ev": ["It is possible that at some time this might be done"],
                  "ex": "possible / might ≠ certain. Сравнивай степень уверенности."},
                 {"q": "There would be little value in giving a thinking machine a human-like body.", "a": "YES",
                  "ev": ["there was little point in trying to make a \"thinking machine\" more human"], "ex": "little point = little value."},
                 {"q": "Chess is a better test of a machine than poetry.", "a": "NOT GIVEN",
                  "ev": [], "ex": "Шахматы и сонет даны просто как примеры вопросов. Их никто не сравнивает."},
                 {"q": "A machine should lose marks for being unable to compete in beauty contests.", "a": "NO",
                  "ev": ["We do not wish to penalise the machine for its inability to shine in beauty competitions"], "ex": "do not wish to penalise = не наказывать."},
                 {"q": "Most interrogators would find the question and answer method difficult to use.", "a": "NOT GIVEN",
                  "ev": ["The question and answer method seems to be suitable"],
                  "ex": "Сказано, что метод подходит почти для любой области. Насколько им легко пользоваться, не сказано. Если не можешь подчеркнуть конкретные слова в тексте, ответ NOT GIVEN."},
             ]},
            {"title": "Questions 7–10", "kind": "gap", "limit": 1,
             "instructions": "Complete the summary. Choose ONE WORD ONLY from the passage for each answer.",
             "questions": [
                 {"q": "The conditions of the game stop the interrogator from seeing or touching the competitors, or hearing their ______.", "a": "voices",
                  "ev": ["or hearing their voices"], "ex": "«hearing their voices»."},
                 {"q": "The question and answer method can cover nearly all ______ of human activity.", "a": "fields",
                  "ev": ["almost any one of the fields of human endeavour"], "ex": "endeavour = activity. Нужно существительное во множественном числе. Подставь найденное слово в пропуск и проверь грамматику."},
                 {"q": "Competitors may boast, but the interrogator cannot insist on practical ______.", "a": "demonstrations",
                  "ev": ["the interrogator cannot demand practical demonstrations"], "ex": "brag = boast, demand = insist on."},
                 {"q": "A man pretending to be a machine would be exposed by his slow speed and his ______ when calculating.", "a": "inaccuracy",
                  "ev": ["by slowness and inaccuracy in arithmetic"], "ex": "be given away = be exposed."},
             ]},
            {"title": "Questions 11–12", "kind": "mcq",
             "instructions": "Choose the correct letter, A, B, C or D.",
             "questions": [
                 {"q": "Why does the writer mention artificial skin?", "a": "B",
                  "opts": ["to predict a future achievement of chemistry", "to show that physical likeness is not what matters in the game",
                           "to argue that machines should look more human", "to explain why machines cannot think"],
                  "ev": ["little point in trying to make a \"thinking machine\" more human"], "ex": "Пример с кожей показывает, что внешнее сходство с человеком не важно."},
                 {"q": "How does the writer respond to the idea that machines may think differently from people?", "a": "C",
                  "opts": ["He rejects it as a weak argument.", "He says it makes the game useless.",
                           "He accepts its force, but says it would not matter if a machine played the game well.", "He says it has already been disproved by experiment."],
                  "ev": ["This objection is a very strong one, but at least we can say"], "ex": "very strong one = accepts its force; but... we need not be troubled."},
             ]},
            {"title": "Question 13", "kind": "short", "limit": 1,
             "instructions": "Choose ONE WORD ONLY from the passage.",
             "questions": [
                 {"q": "What type of poem is requested in the specimen questions?", "a": "sonnet",
                  "ev": ["Please write me a sonnet"], "ex": "«write me a sonnet»."},
             ]},
        ],
    },
    {
        "n": 3, "title": "The Machines Concerned in the Game", "minutes": 20,
        "note": "From \"It might be urged...\" to the end of section 3.",
        "text": paras(p3),
        "groups": [
            {"title": "Questions 1–6", "kind": TF,
             "instructions": "Do the following statements agree with the information in the passage? Choose TRUE, FALSE or NOT GIVEN.",
             "questions": [
                 {"q": "Turing intends to examine the theory of the game in this paper.", "a": "FALSE",
                  "ev": ["there is no intention to investigate here the theory of the game"], "ex": "no intention to investigate here = не собирается здесь изучать."},
                 {"q": "Turing wants to include machines whose builders cannot fully explain how they work.", "a": "TRUE",
                  "ev": ["whose manner of operation cannot be satisfactorily described by its constructors"],
                  "ex": "«We also wish to allow the possibility... cannot be satisfactorily described by its constructors». Интересно, что это почти точное описание современных нейросетей."},
                 {"q": "Limiting the game to digital computers is as severe a restriction as it first appears.", "a": "FALSE",
                  "ev": ["This restriction appears at first sight to be a very drastic one. I shall attempt to show that it is not so in reality"],
                  "ex": "drastic = severe. Ограничение только кажется жёстким: «it is not so in reality»."},
                 {"q": "Turing expects that digital computers will perform badly in the game.", "a": "FALSE",
                  "ev": ["(contrary to my belief)"],
                  "ex": "«only be unsatisfactory if (contrary to my belief), it turns out that digital computers are unable...». Он уверен, что они справятся."},
                 {"q": "Several digital computers were already operating when Turing was writing.", "a": "TRUE",
                  "ev": ["There are already a number of digital computers in working order"], "ex": "in working order = operating; a number of = several."},
                 {"q": "Most of the computers available at that time had been built by teams of engineers.", "a": "NOT GIVEN",
                  "ev": [], "ex": "Команды инженеров упоминаются в другом контексте, при определении «машины». Кто строил существующие компьютеры, не сказано."},
             ]},
            {"title": "Questions 7–10", "kind": "gap", "limit": 3,
             "instructions": "Complete the sentences. Choose NO MORE THAN THREE WORDS from the passage for each answer.",
             "questions": [
                 {"q": "Requiring the engineers to be ______ would not solve the problem of definition.", "a": "of one sex", "alt": ["one sex"],
                  "ev": ["should be all of one sex"], "ex": "«should be all of one sex». Вариант «all of one sex» — это 4 слова, больше лимита, поэтому ответ «of one sex»."},
                 {"q": "Producing a whole person from a single skin cell would be a remarkable ______ of biological technique.", "a": "feat",
                  "ev": ["a feat of biological technique"], "ex": "feat = выдающееся достижение."},
                 {"q": "Current interest in thinking machines has been ______ by one particular type of machine.", "a": "aroused",
                  "ev": ["has been aroused by a particular kind of machine"], "ex": "arouse interest = вызвать интерес."},
                 {"q": "Turing's real question is whether there are ______ computers that would succeed in the game.", "a": "imaginable",
                  "ev": ["whether there are imaginable computers which would do well"], "ex": "imaginable = мыслимые, возможные в принципе."},
             ]},
            {"title": "Questions 11–12", "kind": "mcq",
             "instructions": "Choose the correct letter, A, B, C or D.",
             "questions": [
                 {"q": "Why does Turing mention rearing a person from a skin cell?", "a": "B",
                  "opts": ["to describe a recent scientific discovery", "to show that permitting every technique leads to an unwanted result",
                           "to argue that biology is more advanced than engineering", "to suggest that the engineers should all be of one sex"],
                  "ev": ["This prompts us to abandon the requirement that every kind of technique should be permitted"],
                  "ex": "Если разрешить любую технику, «машиной» окажется и выращенный человек. Поэтому Тьюринг отказывается от этого требования."},
                 {"q": "Why does Turing not simply test existing computers straight away?", "a": "C",
                  "opts": ["Not enough interrogators are available.", "The conditions of the game are too difficult to satisfy.",
                           "His question concerns what computers could possibly do, not what current ones can do.", "He believes the results would be unfavourable."],
                  "ev": ["but whether there are imaginable computers which would do well"],
                  "ex": "«not... whether the computers at present available would do well, but whether there are imaginable computers». B противоречит тексту: «It would be easy to satisfy the conditions»."},
             ]},
            {"title": "Question 13", "kind": "short", "limit": 1,
             "instructions": "Choose ONE WORD ONLY from the passage.",
             "questions": [
                 {"q": "Apart from \"digital\", what other word does Turing use to describe this kind of computer?", "a": "electronic",
                  "ev": ["usually called an \"electronic computer\""], "ex": "«usually called an \"electronic computer\" or \"digital computer\"»."},
             ]},
        ],
    },
]

# number questions and verify evidence
bad = 0
for pg in PAGES:
    full = " ".join(x.get("p", x.get("h", "")) for x in pg["text"])
    n = 0
    for g in pg["groups"]:
        for q in g["questions"]:
            n += 1
            q["id"] = n
            for e in q["ev"]:
                if e not in full:
                    bad += 1
                    print(f"page {pg['n']} q{n}: evidence not found: {e!r}", file=sys.stderr)
    pg["total"] = n

paper = {
    "id": "turing-1950",
    "title": "Computing Machinery and Intelligence",
    "authors": "A. M. Turing",
    "year": 1950,
    "venue": "Mind 59(236): 433–460",
    "about": "Тьюринг заменяет вопрос «может ли машина мыслить?» проверяемой игрой в имитацию и разбирает возражения. В конце статьи он предлагает учить машину как ребёнка, то есть описывает машинное обучение.",
    "pages": PAGES,
}
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(paper, ensure_ascii=False, indent=1), encoding="utf-8")
print("written", OUT, "pages", len(PAGES), "bad evidence", bad)
