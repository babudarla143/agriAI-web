from transformers import pipeline

# Load FLAN-T5 model for text-to-text generation
rephraser = pipeline("text2text-generation", model="google/flan-t5-base")

# Full dialogue
dialogue_text = """
Samrudhi: Namaskar, Welcome to Krushi Samrudhi Helpline.
Hariya: Samrudhi, Namaskar. I have a question about soil testing.
Samrudhi: Sure Brother, I'd be happy to help.
Hariya: So, when should I collect soil samples for testing?
Samrudhi: It's best to collect soil samples 15–20 days before sowing any crop.
Hariya: Okay, but how do I divide the field into uniform areas?
Samrudhi: You can divide the field based on crop history, soil type, or slope.
Hariya: And how many sub-samples should I collect from each area?
Samrudhi: From each area, collect 8–10 sub-samples in a zig-zag pattern using a spade or auger.
Hariya: What depth should I collect the samples from?
Samrudhi: Collect samples from a depth of 15–20 cm.
Hariya: And how much of the composite sample should I take?
Samrudhi: Take about 500 grams of the composite sample.
Hariya: How should I dry the sample?
Samrudhi: Dry the sample in shade (not in direct sun).
Hariya: And what should I do with large lumps or stones in the sample?
Samrudhi: Crush large lumps and remove stones or debris.
Hariya: And how should I label the sample?
Samrudhi: Label the sample with your name, field location, and previous crop.
Hariya: And where should I send the sample for testing?
Samrudhi: Send the sample to the nearest soil testing laboratory.
Hariya: Thank you, Samrudhi. This information will help me apply the right amount of fertilizers and increase my crop yield.
Samrudhi: You're welcome, Brother. Remember, a proper soil test is essential for understanding soil fertility and planning balanced fertilizer application.
"""

# Generate a natural human-like search query
human_query = rephraser(
    f"Summarize the following farmer-helpline conversation into a natural single search question: {dialogue_text}",
    max_length=100
)[0]['generated_text']

print("Generated Human-like Search Query:")
print(human_query)
