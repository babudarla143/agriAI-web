# Install pySimpleNLG
# pip install simplenlg

from simplenlg.lexicon import Lexicon
from simplenlg.framework import NLGFactory
from simplenlg.realiser.english import Realiser

# Setup SimpleNLG
lexicon = Lexicon.getDefaultLexicon()
nlg_factory = NLGFactory(lexicon)
realiser = Realiser(lexicon)

# Inputs
crop = "paddy"
stage = "tillering"
location = "Andhra Pradesh"
weather = "cloudy"
temperature = "18°C"
wind_speed = "15 km/h"
pest = "rice stem borer"  # <-- Added missing variable

# Question templates
def create_question_1():
    s = nlg_factory.createClause("you", "apply", "treatment")
    s.addComplement(nlg_factory.createPrepositionPhrase("in", f"the {stage} stage of {crop}"))
    s.addComplement(nlg_factory.createPrepositionPhrase("in", location))
    s.addComplement(nlg_factory.createPrepositionPhrase("to control", pest))
    return f"What {realiser.realiseSentence(s)[0].lower() + realiser.realiseSentence(s)[1:]}"

def create_question_2():
    s = nlg_factory.createClause("a farmer", "prevent", f"{pest} attack")
    s.addComplement(nlg_factory.createPrepositionPhrase("during", f"the {stage} stage of {crop}"))
    s.addComplement(nlg_factory.createPrepositionPhrase("in", location))
    return f"How can {realiser.realiseSentence(s)[0].lower() + realiser.realiseSentence(s)[1:]}"

def create_question_3():
    s = nlg_factory.createClause("you", "monitor", "signs of pest infestation")
    s.addComplement(nlg_factory.createPrepositionPhrase("in", f"{crop} fields"))
    s.addComplement(nlg_factory.createPrepositionPhrase("during", f"the {stage} stage"))
    return f"How do {realiser.realiseSentence(s)[0].lower() + realiser.realiseSentence(s)[1:]}"

def create_question_4():
    s = nlg_factory.createClause("farmers", "protect", f"{crop} crops")
    s.addComplement(nlg_factory.createPrepositionPhrase("from", pest))
    s.addComplement(nlg_factory.createPrepositionPhrase("during", f"the {stage} stage"))
    return f"How can {realiser.realiseSentence(s)[0].lower() + realiser.realiseSentence(s)[1:]}"

def create_question_5():
    s = nlg_factory.createClause("the best pesticide", "be", f"used for {crop}")
    s.addComplement(nlg_factory.createPrepositionPhrase("to prevent", pest))
    return f"What is {realiser.realiseSentence(s)[0].lower() + realiser.realiseSentence(s)[1:]}"

# Generate questions
questions = [
    create_question_1(),
    create_question_2(),
    create_question_3(),
    create_question_4(),
    create_question_5(),
]


for i, q in enumerate(questions, 1):
    print(f"{i}. {q}")
