from question_generato import pipeline

# Load question generation pipeline
qg = pipeline("question-generation")

# Input context
context = """
Farmers should apply treatment during the tillering stage of paddy in Andhra Pradesh 
to control rice stem borer. Weather is cloudy with temperature around 18°C and wind speed 15 km/h.
"""

# Generate questions
questions = qg(context)

# Print generated questions
for i, q in enumerate(questions, 1):
    print(f"{i}. {q}")
