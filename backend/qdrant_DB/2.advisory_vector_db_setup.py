import pandas as pd
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance
from tqdm import tqdm
import uuid

# ==== 1. Load CSV ====
df = pd.read_csv("paddy_advisory.csv")
df = df.dropna(subset=["adv_content"])

# ==== 2. Chunk content ====
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)

chunks = []
metadata = []

for _, row in df.iterrows():
    split_texts = text_splitter.split_text(row["adv_content"])
    for chunk in split_texts:
        chunks.append(chunk)
        metadata.append({
            "crop": row["crop"],
            "crop_stage": row["crop_stage"],
            "adv_type": row["adv_type"],
            "adv_code": row["adv_code"]
        })

# ==== 3. Embedding model ====
model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")  

vectors = model.encode(chunks).tolist()

# ==== 4. Prepare Points ====
points = [
    PointStruct(
        id=str(uuid.uuid4()),
        vector=vec,
        payload={**meta, "text": text}
    )
    for vec, meta, text in zip(vectors, metadata, chunks)
]

# ==== 5. Connect to Qdrant ====
client = QdrantClient("http://localhost:6333")
collection_name = "paddy_advisories"

# ==== 6. Create collection if not exists ====
if not client.collection_exists(collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=len(vectors[0]), distance=Distance.COSINE)
    )

# ==== 7. Upload in batches ====
BATCH_SIZE = 1000
for i in tqdm(range(0, len(points), BATCH_SIZE)):
    batch = points[i:i + BATCH_SIZE]
    client.upsert(collection_name=collection_name, points=batch)

print(" Advisory data uploaded into Qdrant vector DB!")
