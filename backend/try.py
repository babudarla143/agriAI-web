from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import torch

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained("valhalla/t5-base-qg-hl")
model = AutoModelForSeq2SeqLM.from_pretrained("valhalla/t5-base-qg-hl")

def generate_question(context, answer):
    input_text = f"generate question: {context} answer: {answer}"
    input_ids = tokenizer.encode(input_text, return_tensors="pt")
    outputs = model.generate(input_ids)
    question = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return question

# Example data
crop = "Rice"
stage = "Maturity"
location = "Andhra Pradesh"
weather = {
    "temperature": 33.5,
    "humidity": 70,
    "rainfall": 4.0,
    "condition": "cloudy"
}

context = (
    f"The crop is {crop}. "
    f"It is currently at the {stage} stage. "
    f"The location is {location}. "
    f"The temperature is {weather['temperature']}°C, "
    f"humidity is {weather['humidity']}%, "
    f"rainfall is {weather['rainfall']} mm, "
    f"and the condition is {weather['condition']}."
)

# Let's say we want to generate a question about the crop
print("Generated question:", generate_question(context, crop))
