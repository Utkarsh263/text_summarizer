
from fastapi import FastAPI
from pydantic import BaseModel
from transformers import T5ForConditionalGeneration, T5Tokenizer
import torch
import re
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

app = FastAPI()

# ✅ Serve static files (JS, CSS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ✅ Device setup
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# ✅ Load model at startup
@app.on_event("startup")
def load_model():
    global tokenizer, model
    tokenizer = T5Tokenizer.from_pretrained("./saved_summary_model")
    model = T5ForConditionalGeneration.from_pretrained("./saved_summary_model")
    model.to(device)
    print("✅ Model loaded")

# ✅ Input schema
class DialogueInput(BaseModel):
    dialogue: str

# ✅ Clean function
def clean_data(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"\r\n", " ", text)
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"<.*?>", " ", text)
    return text.strip().lower()

# ✅ Summarization
def summarize_dialogue(dialogue: str) -> str:
    dialogue = clean_data(dialogue)
    input_text = "summarize: " + dialogue

    inputs = tokenizer(
        input_text,
        return_tensors="pt",
        max_length=512,
        truncation=True,
        padding="max_length"
    ).to(device)

    with torch.no_grad():
        outputs = model.generate(
            inputs["input_ids"],
            attention_mask=inputs["attention_mask"],
            max_length=150,
            num_beams=4,
            early_stopping=True
        )

    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# ✅ API route
@app.post("/summarize/")
async def summarize(data: DialogueInput):
    return {"summary": summarize_dialogue(data.dialogue)}

# ✅ Serve UI (NO TEMPLATE ENGINE)
@app.get("/")
async def home():
    return FileResponse("templates/index.html")