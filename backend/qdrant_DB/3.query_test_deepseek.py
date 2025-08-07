import torch
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer
from langchain.chains import LLMChain
from langchain_core.prompts import PromptTemplate
from langchain_community.llms import HuggingFacePipeline
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline, BitsAndBytesConfig
import gc

# === 0. Clear GPU cache early ===
gc.collect()
torch.cuda.empty_cache()

# === 1. Load Encoder Model ===
encoder = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

# === 2. Setup Qdrant Client ===
qdrant_client = QdrantClient("http://localhost:6333")

# === 3. Load DeepSeek LLM in 4bit Quantized Mode ===
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16
)

model_id = "deepseek-ai/deepseek-llm-7b-chat"
tokenizer = AutoTokenizer.from_pretrained(model_id, use_fast=True)
model = AutoModelForCausalLM.from_pretrained(
    model_id,
    quantization_config=bnb_config,
    device_map="auto",
    torch_dtype=torch.float16
)

pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=200)
llm = HuggingFacePipeline(pipeline=pipe)

# === 4. Prompt Template for fallback LLM ===
prompt = PromptTemplate(
    input_variables=["question"],
    template="You are an agriculture assistant. Answer this question in simple terms:\n\nQuestion: {question}"
)
llm_chain = LLMChain(llm=llm, prompt=prompt)

# === 5. Qdrant Search Function ===
def search_qdrant_all_collections(query, top_k=5, threshold=0.5):
    torch.cuda.empty_cache()

    vector = encoder.encode(query).tolist()
    matched_results = []

    try:
        collections = qdrant_client.get_collections().collections
    except Exception as e:
        print(" Failed to fetch collections:", e)
        return None

    for col in collections:
        try:
            results = qdrant_client.search(
                collection_name=col.name,
                query_vector=vector,
                limit=top_k
            )
            if results and results[0].score >= threshold:
                matched_results.append({
                    "collection": col.name,
                    "score": results[0].score,
                    "text": results[0].payload.get("text", "No text found")
                })
        except Exception as e:
            print(f" Skipping collection {col.name}: {e}")
            continue

    if matched_results:
        best = sorted(matched_results, key=lambda x: x["score"], reverse=True)[0]
        return f"""
 Found in collection: **{best['collection']}**
 Score: {best['score']:.3f}
 Answer: {best['text']}
"""
    else:
        return None

# === 6. Main Loop ===
if __name__ == "__main__":
    while True:
        query = input("\n Ask your agriculture question: ").strip()
        if not query:
            continue

        print("\n Searching all Qdrant collections...")
        result = search_qdrant_all_collections(query)

        if result:
            print(result)
        else:
            print(" No matching answer found in Qdrant DB.")
            print(" Asking DeepSeek LLM...")
            torch.cuda.empty_cache()
            llm_answer = llm_chain.run(query)
            print(f"\n========== Answer from LLM =========\n{llm_answer.strip()}")
